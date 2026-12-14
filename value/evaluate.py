"""Replay the frozen selections, then apply separate evidence predicates."""
from pathlib import Path
import sys, math, statistics as stats, random, csv
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parent))
from allocation import *

def mean(a):
    a = list(a)
    return math.fsum(a)/len(a)

def average(items):
    return {k:mean(r[k] for r in items) for k in items[0]}

def score(pool,plan,grades):
    gains = {k:math.fsum(abs(x["coef"])*p for x,p in zip(pool,probs) if grades[x["key"]]!="unknown")
             for k,probs in plan["probabilities"].items()}
    extra = gains["weight"]-gains["nonzero"]
    assert plan["low"]-1e-7 <= extra <= plan["high"]+1e-7
    return dict(**gains,extra=extra,low=plan["low"],high=plan["high"],width=plan["width"],
                **{"pred_"+k:v for k,v in plan["estimates"].items()})

def endpoints(start,pool,grades):
    low,high=[start],[start]
    for x in pool:
        a=x["coef"]
        if grades[x["key"]]=="pass":
            low.append(a)
            high.append(a)
        elif grades[x["key"]]=="unknown":
            low.append(min(a,0))
            high.append(max(a,0))
    return [round(math.fsum(v),10) for v in (low,high)]

def ranks(vals):
    return [sum(y<x for y in vals)+(1+vals.count(x))/2 for x in vals]

def diagnostics(projects):
    out={}
    z=[round(r["extra"],10) for r in projects]
    for method in ["feature","pooled","all","zero"]:
        p=[round(r["pred_"+method],10) for r in projects]
        err=[a-b for a,b in zip(p,z)]
        if not z:
            continue
        out[method]=dict(mae=mean(map(abs,err)),bias=mean(err),
           rho=round(stats.correlation(ranks(p),ranks(z)),10) if len(set(p))>1 and len(set(z))>1 else None,
           decisions=sum((a>1)==(b>1) for a,b in zip(p,z)),predicted_above=sum(x>1 for x in p),
           regret=mean(max(0,b-1)-(b-1)*(a>1) for a,b in zip(p,z)))
    return dict(n=len(z),above=sum(b>1 for b in z),metrics=out)

def compare(data,labels):
    reports={}
    for project,byed in data.items():
        editors={}
        for ed,x in byed.items():
            pool=x["pool"]
            poolkeys=[y["key"] for y in pool]
            editors[ed]=dict(events=len(x["events"]),checks=x["plans"]["20"]["checks"],pool=len(pool),
                weights=Counter(str(abs(y["d"])) for y in pool),
                counts=Counter(labels[key] for key in poolkeys),
                before=endpoints(x["known"],pool,dict.fromkeys(poolkeys,"unknown")),
                after=endpoints(x["known"],pool,labels),
                curves={b:score(pool,v,labels) for b,v in x["plans"].items()})
        reports[project]=dict(editors=editors,curves={str(b):average([v["curves"][str(b)] for v in editors.values()]) for b in BUDGETS})
    projects=[x["curves"]["20"] for k,x in reports.items() if k!="ALL"]
    return dict(reports=reports,diagnostic=diagnostics(projects),
                opportunity=diagnostics([r for r in projects if r["high"]>1e-8 or r["low"]<-1e-8]))

def sensitivity(records,rows,docs,dev,grades):
    byproject=defaultdict(list)
    for r in records:
        byproject[r["project"]].append(r["id"])
    projects=sorted(byproject)
    events=[r["id"] for r in records]
    def calc(es,drop=None):
        if not es:
            return None
        gains=[]
        for ed in EDITORS:
            pool,_=panel(rows,docs,dev,es,ed,drop)
            v=score(pool,policy(pool,20,dev["pooled"]),grades)
            gains.append(v["extra"])
        return mean(gains)
    def grouped(ps):
        return calc([e for p in ps for e in byproject[p]])
    rng=random.Random(12142026)
    boot=sorted(grouped(rng.choices(projects,k=len(projects))) for _ in range(2000))
    return dict(omit_project={p:grouped([q for q in projects if q!=p]) for p in projects},
                omit_event={e:calc([x for x in events if x!=e]) for e in events},
                omit_repeat={str(j):calc(events,j) for j in (1,2,3)},
                quantiles=[boot[49],boot[1949]],all=boot)

def retrospective():
    with LEDGER.open() as f:
        old=list(csv.DictReader(f))
    out={}
    for name in ("source","pair","full"):
        m=[]
        for ed in EDITORS:
            rows=[r for r in old if r["target"]==name and r["editor"]==ed]
            pool=[dict(key=r["id"],event=r["event"],coef=100*float(Fraction(r["c"])),rate=1.) for r in rows]
            labels={r["id"]:r["grade"] for r in rows}
            assert len(labels)==len(pool)
            p=policy(pool,20,1.)
            a=score(pool,p,labels)
            m.append({k:a[k] for k in ("random","nonzero","weight","rounds","extra","low","high")})
        out[name]=average(m)
    return out

def evaluate():
    lock=read("forecast.freeze.json")
    assert lock["predictions"]==forecasts()
    assert lock["utc"]<=utc()
    assert all(t["received_utc"]<=lock["utc"] for r in read("edit.replies.json") for t in r["attempts"])
    # No new outcome check is called before both frozen files have been verified.
    records,rows,docs=observed()
    byid={r["id"]:r for r in records}
    judgments={}
    for r in rows:
        if r["site"]=="unknown":
            k,e=r["id"],r["event"]
            if k not in judgments:
                judgments[k]=dict(source=e,text=docs[k],grade=check(byid[e],docs[k]),strict=check(byid[e],docs[k],True))
    save("results/ledger.json",dict(rows=rows,open=judgments))
    labels={k:r["grade"] for k,r in judgments.items()}
    strict={k:r["strict"] for k,r in judgments.items()}
    attempts=[a for r in read("edit.replies.json") for a in r["attempts"]]
    report=dict(rfc=retrospective(),panels={},usage=dict(requests=len(rows),attempts=len(attempts),
        tokens=sum(t["usage"]["total_tokens"] for t in attempts if t["usage"]),
        missing=sum(t["usage"] is None for t in attempts),limited=sum(t["rate_limited"] for t in attempts),
        delivery=Counter(r["status"] for r in rows),site=Counter(r["site"] for r in rows)))
    for kind,data in lock["predictions"]["forecasts"].items():
        subset=[r for r in records if r["kind"]==kind]
        ids={r["id"] for r in subset}
        observed_rows=[r for r in rows if r["event"] in ids]
        part=compare(data,labels)
        part.update(strict=compare(data,strict)["reports"]["ALL"]["curves"]["20"],
                    events=len(subset),projects=len(data)-1,delivery=Counter(r["status"] for r in observed_rows),
                    site=Counter(r["site"] for r in observed_rows),
                    unique=Counter(r["grade"] for r in judgments.values() if r["source"] in ids))
        report["panels"][kind]=part
        sens=sensitivity(subset,observed_rows,docs,development(),labels)
        save("results/"+kind+".sensitivity.json",sens)
        print(kind,part["events"],part["projects"],part["unique"],part["reports"]["ALL"]["curves"]["20"],part["diagnostic"],sens["quantiles"])
    save("results/report.json",report)
    name="results.freeze.json"
    binding=dict(forecast=h(lock),outputs={p.name:h(p.read_bytes()) for p in sorted((ROOT/"results").glob("*.json"))})
    if not (ROOT/name).exists():
        save(name,dict(utc=utc(),**binding))
    assert all(read(name)[k]==v for k,v in binding.items())
    assert read(name)["utc"] >= lock["utc"]
    print(report["usage"])
    return report

if __name__=="__main__":
    evaluate()
