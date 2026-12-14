"""Post hoc sensitivity of the local rewrite comparison to disputed qualifications."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from analyze import (read, lines, keep, check, EDITORS, bounds, label, discrimination, METHODS)


def run():
    data=lines("data/prospective.jsonl")
    fails=[r for r in data if label(r,"reference")=="fail"]
    check(len(fails)==4 and all(r["reference"]["repair"]=="pass" for r in fails),"Changed premise")
    check(all(label(r,m)=="pass" for r in fails for m in METHODS),"Changed predictions")
    def assess(group):
        ret={}
        for editor in EDITORS:
            block=[r for r in group if r["editor"]==editor]
            ret[editor]=dict(events=len(block)//2,reference=bounds(block,lambda r:label(r,"reference")),
                             contrasts=discrimination(block,"direct")["eligible"])
        return ret
    base=assess(data)
    check(all(base[e]["reference"]==read("RESULTS.json")["diagnostic"][e]["bounds"]["reference"] for e in EDITORS),
          "Base mismatch")
    opposed=sorted(x for e in EDITORS for x in base[e]["contrasts"])
    check(len(opposed)==1,"Different contrast population")
    def vary(ids,new):
        return assess([dict(r,reference=dict(r["reference"],joint=new)) if r["id"] in ids else r for r in data])
    variants={}
    for r in fails:
        variants[r["uid"]]=dict(event=r["event"],editor=r["editor"],arm=r["arm"],
                                **{g:vary({r["id"]},g) for g in ("unknown","pass")})
    out=dict(post_hoc=True,primary=base,by_text=variants,omitted_event=opposed[0],
             omit=assess([r for r in data if r["event"]!=opposed[0]]),
             all_four={g:vary({r["id"] for r in fails},g) for g in ("unknown","pass")})
    keep("QUALIFIERS.json",out)
    print("One-event omission",out["omit"],"all four open",out["all_four"]["unknown"])
    print("Allow the only opposing change",next(x["pass"] for x in variants.values() if x["event"]==opposed[0]))


if __name__=="__main__":
    run()
