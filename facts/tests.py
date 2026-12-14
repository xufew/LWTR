"""Verify typed probes, score boundaries, and the complete sealed replay."""
import csv
import io
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze as a

s = a.s


class FrozenDesign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fx = a.fixtures()

    def test_authored_cases(self):
        for p in self.fx.values():
            c = s.card(p)
            self.assertEqual(s.bindings(p, c['corrected']), ['pass'] * 3)
            self.assertEqual(s.bindings(p, c['original']), ['fail', 'pass', 'pass'])
            self.assertEqual(a.baseline(c['corrected'], c, 'exact'), 'pass')
            self.assertEqual(a.baseline(c['original'], c, 'exact'), 'fail')
            (first, f), (second, g) = [s.control(p, i) for i in (0, 1)]
            self.assertEqual({f, g}, {'pass', 'fail'})
            self.assertEqual(first[0], second[0])
            self.assertEqual(first[1].replace('the first example', 'the second example'), second[1])
            self.assertEqual(f == 'pass', s.enc(p['values'][2]) == s.enc(p['values'][0]))
            for doc in (first, second):
                self.assertEqual(a.baseline(doc, c, 'exact'), 'unknown')
                # A semantic link is not a literal binding.
                self.assertEqual(s.bindings(p, doc), ['pass', 'pass', 'unknown'])

    def test_types_and_competing_keys(self):
        p = self.fx['SQLite-coalesce']
        c = s.card(p)['corrected']
        first = p['expressions'][0]
        self.assertEqual(p['values'][0], 0)
        for v in ('0', False, None, 4):
            # A Python truth-value comparison would wrongly equate False and 0.
            self.assertEqual(s.bindings(p, [s.bind(first, v)])[0], 'fail')
        for v in ('bad', '0.0', '[]', '{}', 'null null', ''):
            self.assertEqual(s.bindings(p, ['`' + first + '` => `' + v + '`'])[0], 'unknown')
        for other in (s.bind(first, 0), s.bind(first, 1), '`' + first + '`'):
            self.assertEqual(s.bindings(p, c + [other]), ['unknown', 'pass', 'pass'])
        self.assertEqual(s.bindings(p, c[:1]), ['pass', 'pass', 'unknown'])
        self.assertEqual(s.mapping(['pass', 'unknown', 'fail']), 'fail')
        self.assertEqual(s.mapping(['pass', 'unknown', 'pass']), 'unknown')
        # Deliberately demonstrate why a clean set of bindings cannot certify prose.
        self.assertEqual(s.bindings(p, c + ['All three results above are wrong.']), ['pass'] * 3)

    def test_control_visibility(self):
        jobs = s.make('contrast')
        self.assertEqual(len(jobs), 256)
        self.assertEqual(s.manifest('contrast', jobs), s.read('contrast.freeze.json')['manifest'])
        visible = {}
        for j in jobs:
            p = j['packet']
            self.assertEqual(set(p), {'original', 'published', 'marked_passage',
                                     'corrected_passages', 'obligation', 'candidate'})
            self.assertEqual(json.loads(j['messages'][1]['content']), p)
            self.assertEqual(visible.setdefault(j['uid'], p), p)
            self.assertNotIn(j['uid'], str(j['messages']))
            self.assertNotIn(j['event'], str(j['messages']))
        self.assertEqual(len(visible), 64)
        self.assertEqual(Counter(x['uid'] for x in jobs), {uid: 4 for uid in visible})

    def test_edit_permissions(self):
        jobs = s.make('edit')
        self.assertEqual(len(jobs), 128)
        self.assertEqual(s.manifest('edit', jobs), s.read('edit.freeze.json')['manifest'])
        self.assertEqual(len({(j['event'], j['editor'], j['arm']) for j in jobs}), 128)
        common = {}
        for j in jobs:
            packet = json.loads(j['messages'][1]['content'])
            self.assertEqual(packet.pop('permission'), j['arm'])
            self.assertEqual(common.setdefault(j['event'], packet), packet)
        self.assertEqual(len(common), 32)


class EditReplay(unittest.TestCase):
    def test_generated_roster(self):
        fx = a.fixtures()
        ledger, texts = a.generated_panel(fx)
        self.assertEqual(len(ledger), 128)
        self.assertEqual(len(texts), 45)
        self.assertEqual(sum(x['exact'] for x in ledger), 115)
        self.assertEqual(Counter(x['reference'] for x in texts.values()),
                         {'pass': 38, 'unknown': 6, 'fail': 1})
        jobs = s.make('generated')
        self.assertEqual(s.manifest('generated', jobs), s.read('generated.freeze.json')['manifest'])
        self.assertEqual(Counter(j['uid'] for j in jobs), {uid: 4 for uid in texts})
        for j in jobs:
            self.assertEqual(j['packet']['candidate'], texts[j['uid']]['candidate'])

    def test_retention_counterexample(self):
        fx = a.fixtures()
        ledger, texts = a.generated_panel(fx)
        failed, = [r for r in ledger if r['reference'] == 'fail']
        self.assertEqual((failed['event'], failed['editor'], failed['arm']),
                         ('SQLite-length', 'GLM', 'DOCUMENT'))
        item = texts[failed['id']]
        self.assertEqual(item['bindings'], ['pass', 'pass', 'fail'])
        fixed = fx[failed['event']]
        self.assertEqual(fixed['values'], [4, 2, 4])
        self.assertIn(s.bind(fixed['expressions'][2], 7), item['candidate'][1])
        self.assertIn(s.bind(fixed['expressions'][2], 4), s.card(fixed)['corrected'][1])


class SealedReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = a.build()

    def rows(self, name):
        with io.StringIO(self.bundle['results/' + name + '.csv'].decode()) as f:
            return list(csv.DictReader(f))

    def test_reproduction(self):
        self.assertEqual(len(self.bundle), 8)
        for name, raw in self.bundle.items():
            self.assertEqual((a.ROOT / name).read_bytes(), raw, name)

    def test_assignment_denominators(self):
        ledger = self.rows('assignments')
        texts = json.loads(self.bundle['results/texts.json'])['generated']
        info = json.loads(self.bundle['results/summary.json'])
        self.assertEqual(len(ledger), 128)
        self.assertEqual(Counter(r['id'] for r in ledger if r['id']),
                         {i: x['copies'] for i, x in texts.items()})
        self.assertEqual(info['transport']['generated']['jobs'], 4 * len(texts))
        self.assertEqual(info['transport']['contrast']['jobs'], 256)
        for x in info['generated']['groups'].values():
            self.assertEqual(x['n'], x['n_pass'] + x['n_fail'] + x['n_open'] + x['undelivered'])
            self.assertEqual(x['slot_total'], 3 * x['delivered'])
        for x in info['generated']['matched'].values():
            self.assertEqual(x['incomplete'] + x['same'] + x['different'], 32)

    def test_grader_counts(self):
        records = self.rows('predictions')
        for p in self.rows('profiles'):
            block = [x for x in records if x['panel'] == p['panel'] and x['method'] == p['method']
                     and (p['engine'] == 'both' or p['engine'] == x['engine'])]
            self.assertEqual(len(block), int(p['n']))
            self.assertEqual(sum(r['joint'] in a.DECISIONS for r in block), int(p['decided']))
            self.assertEqual(sum(r['joint'] == 'unknown' for r in block), int(p['abstain']))
            self.assertEqual(sum(r['joint'] == '' for r in block), int(p['invalid']))
            self.assertEqual(sum(r['joint'] == r['reference'] == 'fail' for r in block), int(p['detected']))
            self.assertEqual(sum(r['joint'] == 'pass' and r['reference'] == 'fail' for r in block),
                             int(p['pass_on_fail']))
            self.assertEqual(sum(r['joint'] == 'fail' and r['reference'] == 'pass' for r in block),
                             int(p['fail_on_pass']))

    def test_pair_rates_and_paired_deltas(self):
        pairs = self.rows('pairs')
        self.assertEqual(len(pairs), 32 * len(a.METHODS))
        for r in self.rows('bootstrap'):
            def correct(m):
                return {p['event'] for p in pairs if p['method'] == m
                        and p['good_joint'] == 'pass' and p['bad_joint'] == 'fail'
                        and (r['engine'] == 'both' or p['engine'] == r['engine'])}
            a_set, b_set = correct(r['first']), correct(r['second'])
            if r['first']:
                self.assertEqual(len(a_set - b_set), int(r['first_only']))
                self.assertEqual(len(b_set - a_set), int(r['second_only']))
            else:
                self.assertEqual(len(b_set), int(r['both_correct']))
            self.assertEqual(a.pct(len(b_set) - len(a_set), int(r['n'])), float(r['estimate_pp']))
            if r['second'] in a.BASELINES:
                self.assertEqual(float(r['low_pp']), 0)
                self.assertEqual(float(r['high_pp']), 0)


if __name__ == '__main__':
    unittest.main()
