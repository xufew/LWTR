"""Run from an isolated interpreter. Exhaustively enumerate small sensitivity problems."""
import json
import sys
import unittest
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from robustness import _equal_events, archived, robust


def subsets(keys, max_size):
    for k in range(max_size + 1):
        yield from combinations(keys, k)


def endpoints(rows, reopened=(), deleted=()):
    # Enumerate completions rather than selecting the most adverse coefficient.
    certain, open_coeffs = F(0), []
    for event, uid, c, grade in rows:
        if event in deleted:
            continue
        if (event, uid) in reopened or grade == 'unknown':
            open_coeffs.append(c)
        elif grade == 'pass':
            certain += c
    values = [certain + sum(selected) for selected in subsets(open_coeffs, len(open_coeffs))]
    return min(values), max(values)


def lost(sign, pair):
    return (sign == 0 or (sign == 1 and pair[0] <= 0) or
            (sign == -1 and pair[1] >= 0))


def as_pp(pair):
    return [round(float(x * 100), 8) for x in pair]


class StabilityTests(unittest.TestCase):
    def check_all_subsets(self, rows):
        r = robust(rows)
        lo, hi = endpoints(rows)
        sign = int(lo > 0) - int(hi < 0)
        self.assertEqual(sign, r['sign'])
        self.assertEqual(r['bounds_pp'], as_pp((lo, hi)))
        known = [(e, uid) for e, uid, _, g in rows if g != 'unknown']
        events = sorted({x[0] for x in rows})
        reopenings = {s: endpoints(rows, reopened=s) for s in subsets(known, len(known))}
        deletions = {s: endpoints(rows, deleted=s) for s in subsets(events, len(events) - 1)}
        for prefix, options, witness, singles in (
            ('min_reopen', reopenings, tuple(tuple(x) for x in r['reopen_witness']),
             {tuple(x) for x in r['single_reopen']}),
            ('min_remove', deletions, r['remove_witness'], set(r['single_remove'])),
        ):
            valid = {frozenset(s) for s, v in options.items() if lost(sign, v)}
            self.assertEqual(r[prefix], min(map(len, valid), default=None))
            if witness is None:
                self.assertFalse(valid)
            else:
                self.assertEqual(len(witness), r[prefix])
                self.assertIn(frozenset(witness), valid)
            expected = {next(iter(s)) for s in valid if sign and len(s) == 1}
            self.assertEqual(singles, expected)
        for k in (1, 2, 3):
            pairs = [v for s, v in reopenings.items() if len(s) <= k]
            envelope = min(x for x, _ in pairs), max(y for _, y in pairs)
            self.assertEqual(as_pp(envelope), r['k_bounds_pp'][str(k)])
            for axis, selected in enumerate(r['k_witness'][str(k)]):
                self.assertLessEqual(len(selected), k)
                actual = endpoints(rows, reopened=list(map(tuple, selected)))[axis]
                self.assertEqual(actual, envelope[axis])

    def test_exhaustive(self):
        for layout in (
            [('a', 1), ('a', -1), ('b', 1), ('b', -1)],
            [('a', 2), ('a', -1), ('b', -3), ('c', 0)],
            [('a', 2), ('a', -2), ('b', 1), ('c', 1)],
            [('a', 1), ('b', 1), ('c', 1), ('d', -1)],
            [('a', 1), ('a', -1), ('a', 1), ('a', -1)],
        ):
            for labels in product(('pass', 'fail', 'unknown'), repeat=len(layout)):
                # The same text ID can occur under different sources.
                self.check_all_subsets([(event, str(i), F(c, 6), labels[i])
                                        for i, (event, c) in enumerate(layout)])
        self.check_all_subsets([('a', 'x', F(1, 2), 'pass'), ('b', 'x', F(-1, 2), 'fail')])

    def test_tie_and_direction(self):
        r = robust([('a', 'd', F(-1, 3), 'pass'), ('b', 'l', F(-2, 3), 'pass')])
        self.assertIsNone(r['min_remove'])
        self.assertEqual(r['min_reopen'], 2)
        self.assertEqual(r['sign'], -1)
        self.assertEqual(r['k_bounds_pp']['2'], [-100., 0.])
        self.assertEqual(r, json.loads(json.dumps(r)))
        tiny = robust([('a', 'x', F(1, 10**14), 'pass')])
        self.assertEqual(tiny['sign'], 1)  # A printed zero can be strictly positive.

    def test_invalid(self):
        row = ('a', 'd', F(1, 3), 'fail')
        for rows in ([], [row, row], [('a', 'x', F(1, 2), 'missing')]):
            with self.assertRaises(ValueError):
                robust(rows)
        with self.assertRaises(TypeError):
            robust([('a', 'x', .25, 'pass')])

    def test_cancellation(self):
        x = dict(event='a', id='x', arm='DOCUMENT', reference='pass')
        y = dict(x, arm='LOCAL')
        self.assertEqual(_equal_events([x, y]), [('a', 'x', F(0), 'pass')])
        with self.assertRaises(ValueError):
            _equal_events([x, dict(y, reference='fail')])
        with self.assertRaises(ValueError):
            _equal_events([x])

    def test_archived(self):
        data = archived()
        self.assertEqual(len(data), 14)
        strict = {(r['panel'], r['editor'], r['grades']): r for r in data if r['sign']}
        self.assertEqual(len(strict), 2)
        for panel, counts, event in [('six_source', (20, 11), 'PY-SITE-USER'),
                                     ('rfc47', (39, 21), 'RFC1542-E544')]:
            result = strict[panel, 'Qwen', 'reference']
            self.assertEqual(result['min_remove'], 1)
            self.assertEqual(result['min_reopen'], 1)
            self.assertEqual(result['single_remove'], [event])
            self.assertEqual((result['settled'], len(result['single_reopen'])), counts)


if __name__ == '__main__':
    unittest.main()
