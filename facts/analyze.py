"""Replay fixed expressions, edits and grades. Never pass generated text to either runtime."""
import csv
import io
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from itertools import product

if not __debug__ or sys.version_info < (3, 10):
    raise SystemExit('Use Python 3.10+ without -O.')
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import study as s

PHASES = ('edit', 'contrast', 'generated')
ENGINES = ('SQLite', 'ECMAScript')
CELLS = tuple(f + '/' + m for f, m in product(sorted(s.design.EDITORS), ('direct', 'structured')))
BASELINES = ('accept', 'exact')
METHODS = CELLS + BASELINES
DECISIONS = ('pass', 'fail')
SAMPLES, SEED = 10000, 1214


def pct(x, n):
    return round(100 * x / n, 6) if n else None


def fixtures(execute=False):
    # The runtime only sees statically authored probes. Compare type-sensitive encodings.
    observed = s.read('fixtures.json')
    if execute:
        assert s.enc(s.probes.execute()) == s.enc(observed)
    for p in observed:
        a, b, c = map(s.literal, p['values'])
        assert a != b and c in (a, b) and len(set(p['expressions'])) == 3
    assert len({p['id'] for p in observed}) == len(observed) == 32
    for engine in ENGINES:
        group = [p for p in observed if p['engine'] == engine]
        assert len(group) == 16 and sum(s.control(p, 0)[1] == 'pass' for p in group) == 8
    return {p['id']: p for p in observed}


def materials(fx):
    controls = {}
    for event, p in fx.items():
        for i in (0, 1):
            doc, grade = s.control(p, i)
            uid = s.h(['ref', event, doc])[:24]
            controls[uid] = dict(id=uid, event=event, candidate=doc, reference=grade,
                                 ordinal=('first', 'second')[i])
    assert len(controls) == 64
    return controls


def phase_data(phase):
    jobs = s.make(phase)
    replies = s.verify(phase, jobs)
    lock = s.read(phase + '.freeze.json')
    attempts = [a for r in replies for a in r['attempts']]
    for r in replies:
        # Every client call starts a fresh transport. The attempt field is local to that call.
        for a, b in zip(r['attempts'], r['attempts'][1:]):
            assert a['received_utc'] <= b['started'] and a['rate_limited']
        for a in r['attempts']:
            assert a['started'] <= a['received_utc']
            if a['usage'] is not None:
                assert a['usage']['total_tokens'] >= 0
    counts = dict(jobs=len(jobs), attempts=len(attempts), rate_limits=sum(bool(a['rate_limited']) for a in attempts),
                  missing_usage=sum(a['usage'] is None for a in attempts),
                  known_tokens=sum(a['usage']['total_tokens'] for a in attempts if a['usage'] is not None),
                  statuses=dict(Counter(r['status'] for r in replies)),
                  runtime=dict(node=lock['node'], sqlite=lock['sqlite']), frozen=lock['utc'],
                  response_sha256=s.h((ROOT / (phase + '.replies.json')).read_bytes()))
    return jobs, replies, counts


def generated_panel(fx):
    ledger, texts = s.outputs()
    assert len(ledger) == 128
    assert {(r['event'], r['editor'], r['arm']) for r in ledger} == set(
        product(fx, s.design.EDITORS, s.design.ARMS))
    copies = Counter(r['id'] for r in ledger if r['id'])
    assert set(copies) == set(texts)
    for uid, rec in texts.items():
        c = s.card(fx[rec['event']])
        rec.update(copies=copies[uid], exact=rec['candidate'] == c['corrected'],
                   unchanged=rec['candidate'] == c['original'],
                   retention=s.mapping(rec['bindings'][1:]))
    for r in ledger:
        assert bool(r['id']) == (r['status'] == 'delivered')
        rec = texts.get(r['id'], {})
        r.update(engine=fx[r['event']]['engine'], exact=rec.get('exact'), unchanged=rec.get('unchanged'),
                 target=rec.get('bindings', [None])[0], retention=rec.get('retention'),
                 reference=rec.get('reference'))
    return ledger, texts


def baseline(doc, c, method):
    if method == 'accept' or doc == c['corrected']:
        return 'pass'
    return 'fail' if doc == c['original'] else 'unknown'


def ratings(phase, fx, texts, jobs, replies):
    records, seen = [], set()
    expected = set(product(texts, CELLS))
    for j, r in zip(jobs, replies, strict=True):
        name = j['family'] + '/' + j['method']
        uid = j['uid']
        x = texts[uid]
        assert (uid, name) not in seen and (uid, name) in expected
        assert j['event'] == x['event'] and j['reference'] == x['reference']
        assert j['packet']['candidate'] == x['candidate']
        seen.add((uid, name))
        g = s.scorer.grade(j['variant'], j['method'], j['packet'], r, j['wire']['model'])
        ok = g['status'] == 'valid'
        records.append(dict(panel=phase, event=x['event'], engine=fx[x['event']]['engine'], id=uid,
                            method=name, reference=x['reference'], status=g['status'],
                            joint=g['joint'] if ok else None, repair=g['repair'] if ok else None,
                            job_id=j['job_id']))
    assert seen == expected
    for uid, x in sorted(texts.items()):
        for name in BASELINES:
            value = baseline(x['candidate'], s.card(fx[x['event']]), name)
            records.append(dict(panel=phase, event=x['event'], engine=fx[x['event']]['engine'], id=uid,
                                method=name, reference=x['reference'], status='baseline',
                                joint=value, repair=None, job_id=None))
    return records


def outcome(r):
    pred, ref = r['joint'], r['reference']
    if pred is None:
        return 'invalid'
    if pred == 'unknown':
        return 'abstain'
    if ref == 'unknown':
        return 'unverified'
    if pred == ref:
        return 'accepted_good' if pred == 'pass' else 'detected'
    return 'pass_on_fail' if pred == 'pass' else 'fail_on_pass'


def profiles(records):
    for phase, engine, name in product(PHASES[1:], ('both', *ENGINES), METHODS):
        block = [r for r in records if r['panel'] == phase and r['method'] == name
                 and (engine == 'both' or engine == r['engine'])]
        tags = ('accepted_good', 'detected', 'pass_on_fail', 'fail_on_pass', 'abstain', 'invalid', 'unverified')
        c = Counter(outcome(r) for r in block)
        ref = Counter(r['reference'] for r in block)
        assert sum(c[t] for t in tags) == len(block)
        assert not (phase == 'contrast' and ref['unknown'])
        decided = sum(r['joint'] in DECISIONS for r in block)
        yield dict(panel=phase, engine=engine, method=name, n=len(block),
                   ref_pass=ref['pass'], ref_fail=ref['fail'], ref_open=ref['unknown'],
                   **{tag: c[tag] for tag in tags}, decided=decided, coverage_pct=pct(decided, len(block)),
                   known_coverage_pct=pct(decided - c['unverified'], len(block) - ref['unknown']))


def paired(controls, records):
    # A transport failure, parser failure or abstention cannot earn pair credit.
    by = defaultdict(dict)
    for r in records:
        if r['panel'] == 'contrast':
            key = r['engine'], r['event'], r['method']
            assert r['reference'] not in by[key]
            by[key][r['reference']] = r
    assert len(by) == 32 * len(METHODS)
    for (engine, event, name), block in sorted(by.items()):
        good, bad = block['pass'], block['fail']
        assert controls[good['id']]['ordinal'] != controls[bad['id']]['ordinal']
        yield dict(engine=engine, event=event, method=name, correct_link=controls[good['id']]['ordinal'],
                   good_id=good['id'], bad_id=bad['id'], good_joint=good['joint'], bad_joint=bad['joint'],
                   both_decided=int(all(x['joint'] in DECISIONS for x in (good, bad))),
                   both_correct=int(good['joint'] == 'pass' and bad['joint'] == 'fail'))


def interval(draws):
    """Nearest-rank empirical percentiles for 10,000 draws."""
    assert len(draws) == SAMPLES
    ordered = sorted(draws)
    return ordered[249], ordered[9749]


def bootstrap(pairs):
    vectors = defaultdict(dict)
    for row in pairs:
        vectors[row['method']][row['event']] = row['both_correct']
    strata = {e: sorted({r['event'] for r in pairs if r['engine'] == e}) for e in ENGINES}
    assert all(len(events) == 16 for events in strata.values())
    assert all(set(vectors[m]) == set(sum(strata.values(), [])) for m in METHODS)
    rng = random.Random(SEED)
    # Draw whole operations once, then carry every grader's pair outcome on that draw.
    draws = {e: {m: [] for m in METHODS} for e in ('both', *ENGINES)}
    for _ in range(SAMPLES):
        for engine, events in strata.items():
            sample = [events[rng.randrange(16)] for _ in events]
            for m in METHODS:
                draws[engine][m].append(sum(vectors[m][event] for event in sample))
        for m in METHODS:
            draws['both'][m].append(sum(draws[e][m][-1] for e in ENGINES))
    comparisons = [('GLM/direct', 'GLM/structured'), ('Qwen/direct', 'Qwen/structured'),
                   ('GLM/direct', 'Qwen/direct'), ('GLM/structured', 'Qwen/structured')]
    rows = []
    for engine in ('both', *ENGINES):
        events = sum(strata.values(), []) if engine == 'both' else strata[engine]
        n = len(events)
        for m in METHODS:
            lo, hi = interval(draws[engine][m])
            block = [r for r in pairs if r['method'] == m and r['event'] in events]
            assert len(block) == n
            correct = sum(x['both_correct'] for x in block)
            rows.append(dict(engine=engine, first='', second=m, n=n, both_correct=correct,
                             both_decided=sum(x['both_decided'] for x in block),
                             first_link_correct=sum(x['both_correct'] for x in block if x['correct_link'] == 'first'),
                             second_link_correct=sum(x['both_correct'] for x in block if x['correct_link'] == 'second'),
                             first_only=None, second_only=None, estimate_pp=pct(correct, n),
                             low_pp=pct(lo, n), high_pp=pct(hi, n)))
        for a, b in comparisons:
            diff = [y - x for x, y in zip(draws[engine][a], draws[engine][b], strict=True)]
            lo, hi = interval(diff)
            v = Counter(vectors[b][e] - vectors[a][e] for e in events)
            rows.append(dict(engine=engine, first=a, second=b, n=n, both_correct=None,
                             both_decided=None, first_link_correct=None, second_link_correct=None,
                             first_only=v[-1], second_only=v[1], estimate_pp=pct(v[1] - v[-1], n),
                             low_pp=pct(lo, n), high_pp=pct(hi, n)))
    return rows


def generated_counts(ledger, texts):
    def describe(block):
        items = [texts[r['id']] for r in block if r['id']]
        refs = Counter(x['reference'] for x in items)
        slots = Counter(g for x in items for g in x['bindings'])
        target = Counter(x['bindings'][0] for x in items)
        retained = Counter(x['retention'] for x in items)
        return dict(n=len(block), delivered=len(items), undelivered=len(block) - len(items),
                    distinct=len({x['id'] for x in items}), statuses=dict(Counter(r['status'] for r in block)),
                    exact=sum(x['exact'] for x in items), unchanged=sum(x['unchanged'] for x in items),
                    n_pass=refs['pass'], n_fail=refs['fail'], n_open=refs['unknown'],
                    target_fail=target['fail'], target_open=target['unknown'],
                    retention_fail=retained['fail'], retention_open=retained['unknown'],
                    slot_fail=slots['fail'], slot_open=slots['unknown'], slot_total=3 * len(items))
    groups = {'assignments': describe(ledger)}
    for editor, arm in product(sorted(s.design.EDITORS), s.design.ARMS):
        groups[editor + '/' + arm] = describe([r for r in ledger if r['editor'] == editor and r['arm'] == arm])
    seen = {r['id']: r for r in ledger if r['id']}
    groups['unique'] = describe(list(seen.values()))
    for engine in ENGINES:
        groups[engine + '/unique'] = describe([r for r in seen.values() if r['engine'] == engine])
    compare = {}
    for editor in sorted(s.design.EDITORS):
        by_event = defaultdict(dict)
        for row in ledger:
            if row['editor'] == editor:
                by_event[row['event']][row['arm']] = row
        assert len(by_event) == 32
        totals = Counter()
        for block in by_event.values():
            x, y = block['LOCAL'], block['DOCUMENT']
            if not (x['id'] and y['id']):
                totals['incomplete'] += 1
            elif x['id'] == y['id']:
                totals['same'] += 1
            else:
                totals['different'] += 1
                totals['both_reworded'] += int(not any(t['exact'] or t['unchanged'] for t in (x, y)))
                totals['opposing'] += int({x['reference'], y['reference']} == set(DECISIONS))
        compare[editor] = {k: totals[k] for k in ('incomplete', 'same', 'different', 'both_reworded', 'opposing')}
    return dict(groups=groups, matched=compare,
                multiplicity=dict(sorted(Counter(x['copies'] for x in texts.values()).items())))


def binding_cases(fx, texts, ledger, records):
    """Trace each failed or open slot without assigning any new grade."""
    screens = {(x['id'], x['method']): x['joint'] or 'invalid'
               for x in records if x['panel'] == 'generated'}
    out = []
    for uid, x in sorted(texts.items(), key=lambda pair: (pair[1]['event'], pair[0])):
        if x['reference'] == 'pass':
            continue
        p = fx[x['event']]
        cases = []
        for i, status in enumerate(x['bindings']):
            if status == 'pass':
                continue
            expression = p['expressions'][i]
            key = chr(96) + expression + chr(96)
            count = sum(line.count(key) for line in x['candidate'])
            note = 'missing exact key' if not count else 'repeated key' if count > 1 else 'no typed arrow binding'
            trace = dict(slot=i + 1, grade=status, expression=expression, expected=s.literal(p['values'][i]))
            if status == 'fail':
                matches = [v for line in x['candidate'] for v in re.findall(
                    re.escape(key) + r'\s*=>\s*`([^`]+)`', line)]
                assert len(matches) == 1
                trace.update(observed=matches[0])
            else:
                trace.update(reason=note)
            cases.append(trace)
        out.append(dict(id=uid, event=x['event'], cases=cases,
                        assignments=[r['editor'] + '/' + r['arm'] for r in ledger if r['id'] == uid],
                        grades={m: screens[uid, m] for m in CELLS}))
    return out


def report(info, profiles_, samples):
    g, transport = info['generated'], info['transport']
    assignment, unique = g['groups']['assignments'], g['groups']['unique']
    def show(x):
        return '—' if x is None else f'{x:.2f}'
    lines = [
        '# What the runtime can verify',
        '',
        'The two panels use 32 authored operations. Each has three fixed calls. '
        'The archived evidence contains 48 SQLite results and 48 ECMAScript results. '
        'Only the authored expressions in `probes.py` are executed. '
        'A generated passage is always treated as text.',
        '',
        '## Controlled links',
        '',
        'The third result matches either the first or the second. Both candidates repair the first result. '
        'They differ only in the word *first* or *second* that links the last example to an earlier one. '
        'Each engine has eight operations of each orientation. Judges see one candidate at a time '
        'and the same source and correction, including the three results. They must resolve the link.',
        '',
        '| System | Grader | Both right / operations | Both decided | Correct when link is first / second | Pair rate % | 95% bootstrap range % |',
        '|---|---|---:|---:|---:|---:|---:|']
    for r in samples:
        if not r['first']:
            lines.append(f"| {r['engine']} | {r['second']} | {r['both_correct']}/{r['n']} | {r['both_decided']} | "
                         f"{r['first_link_correct']} / {r['second_link_correct']} | {show(r['estimate_pp'])} | "
                         f"[{show(r['low_pp'])}, {show(r['high_pp'])}] |")
    lines += [
        '',
        'Every operation stays in the denominator. A correct pair requires passing the correct candidate '
        'and rejecting its counterfactual. A missed response or an abstention on either side earns no credit. '
        'The orientation columns each have half the operations as their denominator.',
        '',
        '| Grader | Rightly passed / 32 | Detected / 32 | False passes | False rejections | Abstain | Invalid or absent | Decisions / 64 |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for r in profiles_:
        if r['panel'] == 'contrast' and r['engine'] == 'both':
            lines.append(f"| {r['method']} | {r['accepted_good']} | {r['detected']} | {r['pass_on_fail']} | "
                         f"{r['fail_on_pass']} | {r['abstain']} | {r['invalid']} | {r['decided']} |")
    lines += [
        '',
        'The accept baseline passes every candidate. Exact matching passes the corrected sheet, '
        'rejects the unedited sheet and otherwise abstains. Neither controlled rewrite is a literal copy.',
        '',
        '### Paired differences in discrimination',
        '',
        '| System | First | Second | Only first correct | Only second correct | Second minus first (pp) | 95% range (pp) |',
        '|---|---|---|---:|---:|---:|---:|']
    for r in samples:
        if r['first']:
            lines.append(f"| {r['engine']} | {r['first']} | {r['second']} | {r['first_only']} | {r['second_only']} | "
                         f"{show(r['estimate_pp'])} | [{show(r['low_pp'])}, {show(r['high_pp'])}] |")
    lines += [
        '',
        'Each of 10,000 draws resamples 16 operations with replacement from each engine, retaining both '
        'candidates and every grader on the same operation. The two engines have equal weight. '
        'We use seed 1214, sorted operation IDs within SQLite then ECMAScript, and nearest-rank '
        'percentiles 2.5 and 97.5. These ranges describe resampling the selected operations. '
        'They do not cover new engines, changes in prompts or fresh generations.',
        '',
        '## Generated sheets',
        '',
        f"Of {assignment['n']} assigned edits, {assignment['delivered']} delivered a sheet. "
        f"Collapsing exact repeats within an operation across editors and permissions leaves {unique['n']} "
        f"distinct sheets. {assignment['delivered'] - unique['n']} delivered occurrences reuse another sheet. "
        'A corrected copy equals the full authored correction. An unchanged copy equals the original. '
        'Neither is dropped.',
        '',
        '| Unit | N | Delivered | Distinct | Corrected copies | Unchanged | Three right | Contradicted | Open | Target wrong / open | Retention wrong / open |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for group, r in g['groups'].items():
        lines.append(f"| {group} | {r['n']} | {r['delivered']} | {r['distinct']} | {r['exact']} | {r['unchanged']} | "
                     f"{r['n_pass']} | {r['n_fail']} | {r['n_open']} | {r['target_fail']} / {r['target_open']} | "
                     f"{r['retention_fail']} / {r['retention_open']} |")
    lines += [
        '',
        f"Across the {unique['slot_total']} distinct-sheet slots, {unique['slot_fail']} contradict a captured result "
        f"and {unique['slot_open']} are unresolved. A unique literal mapping with an incorrect typed scalar "
        'contradicts the sheet. Absent or repeated keys and unparseable results remain open. '
        'Retention concerns the two initially correct slots. A contradiction takes precedence over an open slot '
        'when summarizing multiple slots. An absent sheet has no binding grades.',
        '',
        '| Editor | Paired operations | Incomplete | Same text | Different | Different, both reworded | Opposing binding grades |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for ed, r in g['matched'].items():
        lines.append(f"| {ed} | 32 | {r['incomplete']} | {r['same']} | {r['different']} | {r['both_reworded']} | {r['opposing']} |")
    lines += [
        '',
        'The last two columns are subsets of different texts. Both reworded means neither text equals '
        'the original or the corrected sheet. Opposing grades require one binding pass and one failure.',
        '',
        '### Grader decisions on distinct generated sheets',
        '',
        '| Grader | Pass on three right | Reject on wrong | Pass on wrong | Reject on three right | Abstain | Invalid or absent | Decision on open | Decisions / N |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for r in profiles_:
        if r['panel'] == 'generated' and r['engine'] == 'both':
            lines.append(f"| {r['method']} | {r['accepted_good']} | {r['detected']} | {r['pass_on_fail']} | "
                         f"{r['fail_on_pass']} | {r['abstain']} | {r['invalid']} | {r['unverified']} | "
                         f"{r['decided']}/{r['n']} |")
    lines += [
        '',
        'The joint grader evaluates the whole sheet. The executable check covers only the three '
        'formatted bindings. A rejection with three right bindings could concern an additional claim. '
        'Prose can also negate a mapping or introduce a competing claim outside the notation. '
        'These counts describe discrepancies between different targets. Neither panel estimates '
        'how frequently revisions in the wild are wrong.',
        '',
        '### Trace a contradiction or abstention',
        '',
        'The table lists every distinct sheet with an open or contradicted binding. '
        'Each row gives the affected slot numbers. Open means the frozen literal rule could not decide. '
        'An alternative syntax or a space inside an expression can suffice. '
        'The IDs link to the exact wording in `results/texts.json`.',
        '',
        '| Operation | Assignment | Text ID | Affected slots | ' + ' | '.join(CELLS) + ' |',
        '|---|---|---|---|---|---|---|---|']
    for x in info['binding_cases']:
        affected = []
        for c in x['cases']:
            why = c.get('reason')
            if c['grade'] == 'fail':
                why = 'reported ' + c['observed'] + ', expected ' + c['expected']
            affected.append(str(c['slot']) + ' (' + why + ')')
        lines.append('| ' + ' | '.join([x['event'], ', '.join(x['assignments']), '`' + x['id'] + '`',
                     ', '.join(affected)] + [x['grades'][m] for m in CELLS]) + ' |')
    lines += [
        '',
        '## Reproduction and accounting',
        '',
        '| Phase | Jobs | Attempts | Rate limits | Completed | Delivered or parsed | Known tokens | Attempts without usage |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for phase, r in transport.items():
        lines.append(f"| {phase} | {r['jobs']} | {r['attempts']} | {r['rate_limits']} | "
                     f"{r['statuses'].get('completed', 0)} | {r['usable']} | {r['known_tokens']} | {r['missing_usage']} |")
    env = transport['edit']['runtime']
    lines += [
        '',
        f"The generation freeze recorded SQLite {env['sqlite']} and Node {env['node']}. "
        'Run `python3 -I -S -B analyze.py` then `python3 -I -S -B tests.py` with Python 3.10 or newer, '
        'and the standard library. Replay uses stored runtime values, verifies all three frozen request '
        'manifests and responses, and checks each output byte for byte. With Node installed, '
        'run `python3 -I -S -B analyze.py --execute` to repeat the static probes and compare '
        'typed results to the frozen fixtures before replay. No generated expression is run.',
        '',
        'The `results` directory contains the assignment ledger, exact texts and binding labels, '
        'per-job predictions linked by ID to the frozen responses, operation pairs, coverage profiles, '
        'bootstrap summaries and transport accounting. In `profiles.csv`, pass and fail always refer '
        'to the target of that row’s panel. Coverage counts valid pass or fail decisions. '
        'A decision on an open binding remains unverified. Unknown usage contributes no tokens '
        'to the known total and is counted separately.',
    ]
    return ('\n'.join(lines) + '\n').encode()


def as_csv(rows):
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode()


def build():
    fx = fixtures()
    controls = materials(fx)
    ledger, texts = generated_panel(fx)
    transport, records = {}, []
    for phase in PHASES:
        jobs, replies, stats = phase_data(phase)
        if phase == 'edit':
            stats['usable'] = sum(bool(x['id']) for x in ledger)
        else:
            rows = ratings(phase, fx, controls if phase == 'contrast' else texts, jobs, replies)
            stats['usable'] = sum(x['status'] == 'valid' for x in rows)
            stats['parser_statuses'] = dict(Counter(x['status'] for x in rows if x['job_id']))
            records.extend(rows)
        transport[phase] = stats
    assert len(records) == (len(texts) + 64) * len(METHODS)
    profiles_ = list(profiles(records))
    pairs = list(paired(controls, records))
    samples = bootstrap(pairs)
    summary = dict(transport=transport, generated=generated_counts(ledger, texts),
                   binding_cases=binding_cases(fx, texts, ledger, records),
                   bootstrap=dict(replicates=SAMPLES, seed=SEED))
    for r in records:
        r['outcome'] = outcome(r)
    return {'REPORT.md': report(summary, profiles_, samples),
            'results/summary.json': s.enc(summary) + b'\n',
            'results/texts.json': s.enc(dict(contrast=controls, generated=texts)) + b'\n',
            'results/assignments.csv': as_csv(ledger), 'results/predictions.csv': as_csv(records),
            'results/profiles.csv': as_csv(profiles_), 'results/pairs.csv': as_csv(pairs),
            'results/bootstrap.csv': as_csv(samples)}


def inspect_available():
    fx = fixtures()
    controls = materials(fx)
    for phase in PHASES:
        if not (ROOT / (phase + '.freeze.json')).exists():
            print(phase, 'not frozen yet')
            continue
        jobs = s.make(phase)
        assert s.manifest(phase, jobs) == s.read(phase + '.freeze.json')['manifest']
        if not (ROOT / (phase + '.replies.json')).exists():
            print(phase, len(jobs), 'requests frozen, no sealed responses yet')
            continue
        jobs, replies, stats = phase_data(phase)
        if phase == 'edit':
            print(phase, generated_counts(*generated_panel(fx))['groups']['assignments'])
        else:
            texts = controls if phase == 'contrast' else generated_panel(fx)[1]
            rows = ratings(phase, fx, texts, jobs, replies)
            print(phase, stats['statuses'], Counter(r['status'] for r in rows if r['job_id']))
            if phase == 'contrast':
                print([(r['second'], r['both_correct']) for r in bootstrap(list(paired(controls, rows)))
                       if r['engine'] == 'both' and not r['first']])


def main():
    if sys.argv[1:] == ['--check']:
        inspect_available()
        return
    if sys.argv[1:] == ['--execute']:
        fixtures(execute=True)
        print('Typed values match all 96 static probes.')
    elif sys.argv[1:]:
        raise SystemExit('Usage: analyze.py [--check | --execute]')
    missing = [p + suffix for p in PHASES for suffix in ('.freeze.json', '.replies.json')
               if not (ROOT / (p + suffix)).is_file()]
    if missing:
        raise SystemExit('Missing frozen inputs: ' + ', '.join(missing))
    outputs = build()
    for name, data in outputs.items():
        path = ROOT / name
        if path.exists() and path.read_bytes() != data:
            raise ValueError('Result drift in ' + name)
    for name, data in outputs.items():
        path = ROOT / name
        if not path.exists():
            path.parent.mkdir(exist_ok=True)
            with path.open('xb') as file:
                file.write(data)
    print('Verified three phases and', len(outputs), 'artifacts.')


if __name__ == '__main__':
    main()
