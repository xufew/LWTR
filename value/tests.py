"""Deterministic tests, including exhaustive small-pool comparisons."""
from pathlib import Path
from itertools import product
import unittest,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evaluate import *

class Check(unittest.TestCase):
    def test_fields(self):
        r=dict(id="test", project="A", wrong="0", truth="1", item="value?", path="a/b")
        c=card(r)
        self.assertEqual(check(r,c["original"]),"fail")
        self.assertEqual(check(r,c["corrected"]),"pass")
        self.assertEqual(check(r,c["corrected"][::-1]),"pass")
        self.assertEqual(check(r,c["corrected"][::-1],True),"unknown")
        for tail in [field("file","typo"),field("other","a/b"),""]:
            self.assertEqual(check(r,[c["corrected"][0],tail]),"fail" if "typo" in tail else "unknown")
        self.assertEqual(check(r,[c["corrected"][0]*2,c["corrected"][1]]),"unknown")
        self.assertEqual(check(r,[c["corrected"][0].replace('"1"','1'),c["corrected"][1]]),"unknown")

    def test_bound(self):
        for weights in ([],[0,0],[2,0,0],[1,1,0,1],[2,1,2,1,0],[1,3,0,2,2]):
            pool=[dict(event=i//2,key=i,coef=w,rate=.5) for i,w in enumerate(weights)]
            for b in (0,5,20,40,75,100):
                plan=policy(pool,b,.5)
                curves=[]
                for y in product(("unknown","pass"),repeat=len(pool)):
                    result=score(pool,plan,dict(enumerate(y)))
                    curves.append(result["extra"])
                self.assertAlmostEqual(max(curves),plan["high"])
                self.assertAlmostEqual(min(curves),plan["low"])
                self.assertAlmostEqual(curves[-1],plan["estimates"]["all"])
                self.assertAlmostEqual(mean(curves),plan["estimates"]["feature"])
                if len(set(weights)-{0})<=1:
                    self.assertEqual(set(curves),{0})
                for p in plan["probabilities"].values():
                    self.assertTrue(all(0<=x<=1 for x in p))
                    self.assertAlmostEqual(sum(p),plan["checks"])

    def test_rounds(self):
        self.assertEqual(rounds(["x","y","y","z"],[1,1,1,0],1),[.5,.25,.25,0])
        self.assertEqual(rounds(["x","y","y","z"],[1,1,1,0],2),[1,.5,.5,0])
        self.assertEqual(rounds(["x","y","y","z"],[1,1,1,0],4),[1,1,1,1])

    def test_denominator(self):
        slots=[dict(editor="E",event="s",arm=arm,id=t,site=site,replicate=i+1)
               for arm,arr in [("LOCAL",[("x","unknown"),("y","unknown"),(None,"fail")]),
                               ("DOCUMENT",[("x","unknown"),("y","unknown"),("y","unknown")])]
               for i,(t,site) in enumerate(arr)]
        pool,known=panel(slots,{"x":[""],"y":[""]},development(),["s"],"E")
        self.assertEqual([t["d"] for t in pool],[0,1])
        self.assertEqual(endpoints(known,pool,{"x":"pass","y":"unknown"}),[0,round(100/3,10)])
        self.assertEqual(endpoints(-100/3,pool,{"x":"pass","y":"pass"}),[0,0])
        self.assertEqual(policy(pool,20,.5)["probabilities"]["nonzero"],[0,1])
        self.assertEqual(policy(pool,20,.5)["probabilities"]["random"],[.5,.5])

    def test_rfc(self):
        old=retrospective()
        self.assertEqual([round(old[x]["extra"],2) for x in ("source","pair","full")],[31.44,0,.47])
        self.assertEqual(development()["rates"],[1/7,40/42])

if __name__=="__main__":
    unittest.main()
