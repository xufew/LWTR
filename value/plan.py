"""Plan a fixed-budget comparison from counts alone. No outcome column accepted."""
from pathlib import Path
import argparse,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from allocation import policy
from value import json,defaultdict,Counter,read,EDITORS

def advice(rows,percent):
    # Each event has equal mass, every paired slot stays in the denominator.
    slots=defaultdict(dict)
    info={}
    for r in rows:
        if set(r)!={"event","arm","replicate","id","needs_review"}:
            raise ValueError("Unexpected fields")
        event,arm,num,key,open_=map(r.get,("event","arm","replicate","id","needs_review"))
        if (not isinstance(event,str) or not event or arm not in ("LOCAL","DOCUMENT")
            or type(num)!=int or num<1 or type(open_)!=bool or (key is None and open_)
            or (key is not None and (not isinstance(key,str) or not key))):
            raise ValueError("Invalid assignment")
        if (arm,num) in slots[event] or info.setdefault((event,key),open_)!=open_:
            raise ValueError("Duplicate slot or inconsistent eligibility")
        slots[event][arm,num]=key
    if not slots or type(percent)!=int or not 0<=percent<=100:
        raise ValueError("Provide a nonempty ledger and integer percentage")
    pool=[]
    for e,events in sorted(slots.items()):
        reps={n for a,n in events if a=="LOCAL"}
        if reps!={n for a,n in events if a=="DOCUMENT"}:
            raise ValueError("Keep missing responses as null assignments")
        counts=Counter()
        for (arm,i),key in events.items():
            if info[e,key]:
                counts[key]+=1 if arm=="DOCUMENT" else -1
        for key,d in sorted(counts.items()):
            pool.append(dict(event=e,key=key,coef=100*d/(len(slots)*len(reps)),rate=1.))
    x=policy(pool,percent,1.)
    for i,row in enumerate(pool):
        row.pop("rate")
        row["selection"]={k:x["probabilities"][k][i] for k in ("random","nonzero","rounds","weight")}
    return dict(events=len(slots),pool=pool,checks=x["checks"],width_pp=x["width"],
        extra_vs_nonzero_pp=[x["low"],x["high"]],if_all_settle_pp=x["estimates"]["all"])

def benchmark():
    # Use only id, count and site information. No candidate grades.
    predictions=read("forecast.freeze.json")["predictions"]["forecasts"]
    for kind,samples in predictions.items():
        for ed in EDITORS:
            v=samples["ALL"][ed]
            ids=set(v["events"])
            rows=[dict(event=r["event"],arm=r["arm"],replicate=r["replicate"],id=r["id"],
                       needs_review=r["site"]=="unknown")
                  for r in read("results/ledger.json")["rows"] if r["editor"]==ed and r["event"] in ids]
            for b,obs in v["plans"].items():
                got=advice(rows,int(b))
                assert obs["checks"]==got["checks"]
                assert all(abs(a-c)<1e-8 for a,c in zip(got["extra_vs_nonzero_pp"],[obs["low"],obs["high"]]))
            print(kind,ed,"All budgets verified.")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    opt=parser.add_mutually_exclusive_group(required=True)
    opt.add_argument("--input",type=Path)
    opt.add_argument("--benchmark",action="store_true")
    parser.add_argument("--percent",type=int,default=20)
    args=parser.parse_args()
    if args.benchmark:
        benchmark()
    else:
        print(json.dumps(advice([json.loads(x) for x in args.input.read_bytes().splitlines()],args.percent),indent=2))
