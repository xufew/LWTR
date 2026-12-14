"""Checks independent of tie implementation, share keys and ordering."""
import sys,unittest
from pathlib import Path
from fractions import Fraction as F
from itertools import permutations,product
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import population as p
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sensitivity as s
import plan

class TestPopulation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=p.inputs()
    def test_ties(self):
        x=[3,3,1,1,1,0]
        orders=[q for q in permutations(range(6)) if [x[i] for i in q]==x]
        for k in range(7):
            exact=[F(sum(i in q[:k] for q in orders),len(orders)) for i in range(6)]
            self.assertEqual(exact,p.probabilities(x,k))
    def test_envelope(self):
        d=[F(5,19),-F(1,7),F(1,2),-F(5,19)]
        for mask in product((0,1),repeat=4):
            vals=[sum(x*b for x,b in zip(d,z)) for z in product((0,1),repeat=4)
                  if all(not fixed or b for fixed,b in zip(mask,z))]
            self.assertEqual([min(vals),max(vals)],p.diff_range(d,mask))
    def test_source_identity(self):
        by=[{t['id']:t for t in p.ledger(self.rows,e,'full') if t['site']=='unknown'} for e in p.EDITORS]
        shared=by[0].keys()&by[1].keys()
        self.assertEqual(len(shared),1)
        uid,=shared
        self.assertEqual([b[uid]['c'] for b in by],[-F(1,177),F(2,177)])
        self.assertEqual([b[uid]['grade'] for b in by],['pass','pass'])
        self.assertEqual(sum(t['origin']=='unread' for b in by for t in b.values()),3)
    def test_raw_slots_and_extrema(self):
        for ed in p.EDITORS:
            block=p.ledger(self.rows,ed,'full')
            q=p.stats(block)
            a=s.raw(self.rows,ed,'grade')
            self.assertEqual([round(a[v]*100/177,8) for v in ('lower','upper')],q['bounds_pp'])
            v=sum((t['c']for t in block if t['grade']=='pass'),F())
            u=[t['c'] for t in block if t['grade']=='unknown' and t['c']]
            deltas=[v+sum(x*b for x,b in zip(u,m)) for m in product((0,1),repeat=len(u))]
            self.assertEqual([round(float(x)*100,8)for x in (min(deltas),max(deltas))],q['bounds_pp'])
            self.assertEqual(s.scope(block,False)['min_reopen'],q['min_reopen'])
    def test_same_positions_and_denominators(self):
        for ed in p.EDITORS:
            n={'Qwen':23,'GLM':24}[ed]
            pair=p.ledger(self.rows,ed,'pair')
            source=p.ledger(self.rows,ed,'source')
            contribution=p.ledger(self.rows,ed,'contribution')
            archived={r['id']:r for r in p.csvrows(p.C/'results/labels.csv') if r['editor']==ed}
            for a,b,c in zip(pair,source,contribution,strict=True):
                self.assertEqual((a['id'],a['id']),(b['id'],c['id']))
                self.assertEqual(a['c']*n,c['c']*177)
                self.assertEqual(b['c']*13,F(archived[b['id']]['c']))
    def test_census_reproduced(self):
        x=p.csvrows(p.ROOT/'results/targets.csv')
        rows={(r['target'],r['policy']):r for r in x if r['percent']=='20'}
        self.assertEqual(len(rows),24)
        for policy,gain in [('random',37.35),('weight',69.23),('abstain',42.38)]:
            self.assertEqual(round(float(rows['source',policy]['gain']),2),gain)
        for r in x:
            self.assertLessEqual(float(r['gain']),float(r['if_all']))
            if r['percent']=='100':self.assertEqual(float(r['excess']),0)
        for t in p.TARGETS:
            self.assertLessEqual(float(rows[t,'weight']['gain']),float(rows[t,'oracle']['gain']))
            self.assertLessEqual(float(rows[t,'weight']['high']),float(rows[t,'weight']['unseen_high']))
    def test_grade_free(self):
        curves={(r['target'],r['editor']):r for r in p.csvrows(p.ROOT/'results/by_editor.csv')
                if r['percent']=='20' and r['policy']=='weight'}
        for r in plan.rfc():
            z=curves[r['panel'],r['editor']]
            self.assertEqual(r['checks'],float(z['checks']))
            self.assertEqual(r['extra_over_random_pp'],[float(z[k]) for k in ('unseen_low','unseen_high')])
    def test_planner_edges(self):
        m=[dict(event='example',arm=a,replicate=1,id='same',needs_review=True)for a in ('LOCAL','DOCUMENT')]
        self.assertEqual(plan.plan(m)['starting_width_pp'],0)
        with self.assertRaises(ValueError):plan.plan(m[:1])
        with self.assertRaises(ValueError):plan.plan(m+m)
        with self.assertRaises(ValueError):plan.plan(m[:1]+[dict(m[1],needs_review=False)])
        d=[dict(m[0],id=None,needs_review=False),m[1]]
        self.assertEqual(plan.plan(d)['starting_width_pp'],100)
        self.assertEqual(plan.plan(d,0)['checks'],0)
        self.assertEqual(plan.plan([dict(x,needs_review=False) for x in m])['review_pool'],0)
    def test_paper_values(self):
        for t,want in zip(p.TARGETS,(31.89,.41,.05,.69)):
            got=[r for r in p.csvrows(p.ROOT/'results/targets.csv')if r['target']==t and r['percent']=='20' and r['policy']=='weight']
            self.assertEqual(len(got),1)
            self.assertEqual(round(float(got[0]['excess']),2),want)
if __name__=='__main__':unittest.main()
