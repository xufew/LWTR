"""Post hoc, single-character diagnostic. Never alter a primary reply or verdict."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from analyze import (prepare, judges, judge_packets, assessment, diagnostic, check, digest,
                     keep, scorer, read, budget, METHODS, label)

JOB="j-03d02ccf5ce00255f66a07b2"
HASH="2e87064966a44d7e87c6d30690e62100372b041bca06b70b998770e52647ed37"


def run():
    _,_,_,chosen,packets=prepare()
    jobs=judges(packets)
    replies,results=judge_packets(packets)
    bad=[(j,r) for j,r in zip(jobs,replies,strict=True) if results[j["uid"]][j["method"]]["status"]!="valid"]
    check(len(bad)==1,"Different invalid response count")
    j,r=bad[0]
    raw=r["candidate"]
    check(j["job_id"]==JOB and j["method"]=="direct" and digest(raw.encode())==HASH,"Wrong response")
    i=raw.index('" "rationale":')
    other=raw[:i]+raw[i+1:]
    check(len(other)==len(raw)-1 and raw[i]=='"',"Unexpected edit")
    g=scorer.grade(j["variant"],"direct",j["packet"],dict(r,candidate=other))
    check(g["status"]=="valid","Still invalid")
    primary=read("RESULTS.json")["diagnostic"]
    results[j["uid"]]["direct"]=g
    ledger=assessment(chosen,packets,results)
    row=next(x for x in ledger if x["uid"]==j["uid"])
    secondary=diagnostic(ledger)
    name=row["editor"]
    entries=[dict(panel="prospective",editor=x["editor"],event=x["event"],arm=x["arm"],
                  replicate=x["replicate"],id=x["uid"],**{m:label(x,m) for m in (*METHODS,"reference")}) for x in ledger]
    costs=budget.analyze(entries)
    base=read("BUDGET.json")
    def summarize(d,b):
        return dict(overall=d["all"]["methods"]["direct"],raw=d[name]["bounds"]["direct"],
                    supported=d[name]["supported"]["direct"],reference=d[name]["bounds"]["reference"],
                    twenty_percent=b["prospective"][name]["percent"]["20"])
    report=dict(post_hoc=True,job=JOB,original_sha256=HASH,removed_index=i,removed_character=raw[i],
                event=row["event"],editor=name,arm=row["arm"],alternative=g,reference=row["reference"],
                primary=summarize(primary,base),syntax_only=summarize(secondary,costs))
    keep("SYNTAX.json",report)
    print("Alternate parse",report["alternative"],"reference",report["reference"],
          "raw",report["primary"]["raw"],"->",report["syntax_only"]["raw"])


if __name__=="__main__":
    run()
