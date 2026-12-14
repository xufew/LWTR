"""Small offline tests. Simulated documents never enter the public panels."""
from pathlib import Path
import sys
import json
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import analyze
from design import edits, assemble, panel, apply, site_grade, EDITORS, ARMS
from sessions import judges

class Checks(unittest.TestCase):
    def setUp(self):
        self.source = dict(original=["Old.","Context."],corrected=["New.","Context."],brief="Fix.",target=0,
                           id="x",scope="local",domain="test")
        self.cards = {"x":self.source}
        self.jobs = edits(self.cards)
        self.job = next(j for j in self.jobs if j["arm"]=="LOCAL")

    def response(self,job,edits=None):
        if edits is None:
            edits = [dict(id="P1",text="The new claim in " + job["arm"] + ".")]
        return dict(job_id=job["job_id"],candidate=json.dumps(dict(edits=edits)),provider_model=job["wire"]["model"],
                    finish_reason="stop",status="completed")

    def test_patches(self):
        r = self.response(self.job,[])
        self.assertEqual(apply(self.source,self.job,r),("delivered",self.source["original"]))
        for raw,reason in [('{"edits":[{"id":"P2","text":"a"}]}',"permission"),
                           ('{"edits":[{"id":"P10","text":"a"}]}',"invalid"),
                           ('{"edits":[],"edits":[]}',"invalid"),
                           ('{"edits":[{"id":"P1","text":"a"},{"id":"P1","text":"a"}]}',"invalid")]:
            self.assertEqual(apply(self.source,self.job,dict(r,candidate=raw)),(reason,None))
        self.assertEqual(apply(self.source,self.job,dict(r,status="delivery_unknown")),("delivery_unknown",None))
        self.assertEqual(site_grade(self.source,None),"fail")
        self.assertEqual(site_grade(self.source,self.source["original"]),"fail")
        self.assertEqual(site_grade(self.source,self.source["corrected"]),"pass")
        self.assertEqual(site_grade(self.source,["New claim.","Context."]),"unknown")

    def test_blind(self):
        rows,docs = assemble(self.cards,self.jobs,[self.response(j) for j in self.jobs])
        pairs,chosen,packets = panel(self.cards,rows,docs)
        self.assertEqual((len(rows),len(pairs),len(chosen),len(packets)),(12,6,1,2))
        self.assertEqual(len(judges(packets)),4)
        self.assertTrue(all(set(p)=={"id","original","published","candidate","marked_passage","obligation"} for p in packets))
        reverse = [dict(r,site="pass") for r in reversed(rows)]
        self.assertEqual(panel(self.cards,reverse,docs),(pairs,chosen,packets))
        changed = {uid:["  New.   ","Context."] for uid in docs}
        self.assertFalse(panel(self.cards,rows,changed)[1])
        for job in self.jobs:
            other = next(k for k in self.jobs if k["arm"]!=job["arm"] and k["editor"]==job["editor"])
            a,b = (json.loads(j["messages"][1]["content"]) for j in (job,other))
            del a["permission"],b["permission"]
            self.assertEqual(a,b)

    def test_bounds(self):
        rows = [dict(arm=arm,event="e",id=k) for arm,ids in zip(ARMS,(["a","b"],["a",None])) for k in ids]
        self.assertEqual(analyze.bounds(rows,lambda r:"unknown"),[-50.,0.])
        self.assertEqual(analyze.bounds(rows,lambda r:"pass"),[-50.,-50.])
        rows.extend([dict(arm=a,event="f",id="a") for a in ARMS])
        self.assertEqual(analyze.bounds(rows,lambda r:"unknown"),[-25.,0.])

    def test_disagreement(self):
        a,b = dict(repair="pass",joint="fail"),dict(repair="pass",joint="pass")
        self.assertEqual(analyze.consensus(a,b),dict(repair="pass",joint="unknown"))
        items = [dict(event="x",arm=arm,reference=grade,direct=pred)
                 for arm,grade,pred in zip(ARMS,(a,b),(None,dict(joint="unknown")))]
        result = analyze.summarize(items,"direct","joint")
        self.assertEqual((result["missing"],result["abstain"]),(1,1))
        self.assertEqual(analyze.discrimination(items,"direct"),dict(eligible=["x"],both_right=[]))


if __name__=="__main__":
    unittest.main()
