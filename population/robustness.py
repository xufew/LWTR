"""Exact sensitivity of a strict direction to grade withdrawals and event deletions."""
import csv
import io
import json
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def pp(x):
    return round(float(x * 100), 8)


def _rank(gains):
    return sorted(((gain, key) for key, gain in gains.items() if gain > 0),
                  key=lambda pair: (-pair[0], pair[1]))


def _witness(margin, ordered, limit):
    """Return the shortest prefix erasing the strict direction, if any."""
    if margin <= 0:
        return []
    keys = []
    for gain, key in ordered[:limit]:
        keys.append(key)
        margin -= gain
        if margin <= 0:
            return keys
    return None


def robust(rows):
    """Take unique (event, text ID, signed global coefficient, grade) rows.

    Coefficients are on the probability scale and include the event weight.
    Reopening any grade means replacing it by unknown. Dropping an event
    removes its whole contribution before positive rescaling of the rest.
    """
    seen = set()
    events = defaultdict(lambda: [F(), F()])
    lower_loss, upper_gain = {}, {}
    for event, uid, coeff, grade in rows:
        key = (event, uid)
        if not event or not uid or key in seen:
            raise ValueError('Expected one record per event and text')
        if isinstance(coeff, float):
            raise TypeError('Use an exact coefficient, e.g. Fraction(1, 13)')
        if grade not in ('pass', 'fail', 'unknown'):
            raise ValueError('Unrecognized grade')
        seen.add(key)
        c = F(coeff)
        left, right = min(c, 0), max(c, 0)
        if grade != 'unknown':
            value = c if grade == 'pass' else F()
            lower_loss[key], upper_gain[key] = value - left, right - value
            left = right = value
        events[event][0] += left
        events[event][1] += right
    if not seen:
        raise ValueError('No events')
    lo = sum(x[0] for x in events.values())
    hi = sum(x[1] for x in events.values())
    down, up = _rank(lower_loss), _rank(upper_gain)
    margin = max(lo, -hi)
    sign = int(lo > 0) - int(hi < 0)
    text_rank = down if sign > 0 else up
    event_rank = _rank({e: left if sign > 0 else -right
                        for e, (left, right) in events.items()})
    reopened = _witness(margin, text_rank, len(text_rank))
    removed = _witness(margin, event_rank, len(events) - 1)
    if reopened is None:
        raise ArithmeticError('Reopening every settled grade must allow zero')
    envelope, witnesses = {}, {}
    for k in (1, 2, 3):
        envelope[str(k)] = [pp(lo - sum(v for v, _ in down[:k])),
                            pp(hi + sum(v for v, _ in up[:k]))]
        witnesses[str(k)] = [[list(key) for _, key in ordered[:k]] for ordered in (down, up)]
    return dict(events=len(events), texts=len(seen), settled=len(lower_loss),
                bounds_pp=[pp(lo), pp(hi)], sign=sign,
                min_reopen=len(reopened), min_remove=None if removed is None else len(removed),
                reopen_witness=[list(key) for key in reopened], remove_witness=removed,
                single_reopen=[list(key) for gain, key in text_rank if sign and gain >= margin],
                single_remove=[key for gain, key in event_rank
                               if sign and len(events) > 1 and gain >= margin],
                k_bounds_pp=envelope, k_witness=witnesses)


def _equal_events(block):
    """Aggregate signed multiplicities within event, including cancellations."""
    mult = Counter((x['event'], x['arm']) for x in block)
    event_set = {x['event'] for x in block}
    if not all(mult[e, 'LOCAL'] == mult[e, 'DOCUMENT'] > 0 for e in event_set):
        raise ValueError('Incomplete event')
    coeff, grade = defaultdict(F), {}
    for r in block:
        e, uid, arm = r['event'], r['id'], r['arm']
        if grade.setdefault((e, uid), r['reference']) != r['reference']:
            raise ValueError('Inconsistent grade')
        coeff[e, uid] += F({'DOCUMENT': 1, 'LOCAL': -1}[arm], len(event_set) * mult[e, arm])
    return [(e, uid, c, grade[e, uid]) for (e, uid), c in coeff.items()]


def _source(*paths):
    for base in (ROOT / 'inputs', ROOT.parent):
        for relative in paths:
            file = base / relative
            if file.is_file():
                return file.read_text(encoding='utf-8')
    raise FileNotFoundError(paths)


def archived():
    past = _source('audit_budget_v1/RECORDS.jsonl', 'benchmark/audit_budget_v1/RECORDS.jsonl')
    draw = _source('prospective_audit_v1/budget_input.jsonl', 'prospective/budget_input.jsonl')
    blocks = defaultdict(list)
    for line in past.splitlines() + draw.splitlines():
        row = json.loads(line)
        blocks[row['panel'], row['editor'], 'reference'].append(row)
    if len(blocks) != 6 or sum(map(len, blocks.values())) != 142:
        raise ValueError('Historical groups or original draw changed')
    def census(name):
        body = _source('rfc47_supplement_v1/' + name, 'census/' + name)
        return list(csv.DictReader(io.StringIO(body)))
    labels = {(x['editor'], x['event'], x['id']): x for x in census('results/labels.csv')}
    pairs = census('rfc47_pairs.csv')
    if len(labels) != 91 or len(pairs) != 94:
        raise ValueError('RFC census changed')
    for x in pairs:
        record = labels[x['editor'], x['event'], x['id']]
        for field in ('reference', 'timed', 'a', 'b'):
            blocks['rfc47', x['editor'], field].append(dict(x, reference=record[field]))
    out = []
    for (panel, editor, field), block in sorted(blocks.items()):
        rows = _equal_events(block)
        metrics = robust(rows)
        if panel == 'rfc47':
            for e, uid, coeff, _ in rows:
                if F(labels[editor, e, uid]['c']) != coeff * metrics['events']:
                    raise ValueError('Census coefficient drift')
        out.append(dict(panel=panel, editor=editor, grades=field, **metrics))
    return out


def render(records):
    buf = io.StringIO(newline='')
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(['panel', 'editor', 'grades', 'events', 'texts', 'settled',
                     'lower_pp', 'upper_pp', 'sign', 'min_reopen', 'min_remove',
                     'single_reopen', 'single_remove'] +
                    [s + str(k) + '_pp' for k in (1, 2, 3) for s in ('lower', 'upper')])
    for r in records:
        writer.writerow([r['panel'], r['editor'], r['grades'], r['events'], r['texts'], r['settled'],
                         *r['bounds_pp'], r['sign'], r['min_reopen'], r['min_remove'],
                         len(r['single_reopen']), len(r['single_remove'])] +
                        [v for k in ('1', '2', '3') for v in r['k_bounds_pp'][k]])
    return {'robust.csv': buf.getvalue().encode(),
            'robust.json': (json.dumps(records, sort_keys=True, indent=2) + '\n').encode()}


def main():
    results = archived()
    dest = ROOT / 'results'
    dest.mkdir(exist_ok=True)
    for name, payload in render(results).items():
        target = dest / name
        if not target.exists():
            target.write_bytes(payload)
        elif target.read_bytes() != payload:
            raise ValueError('Output drift in ' + name)
    print('Reopening and deletion checks:', len(results), 'rows')


if __name__ == '__main__':
    main()
