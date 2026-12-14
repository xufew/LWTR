"""Produce forecasts without using the reference parser on editor outputs."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from value import *
from math import fsum

BUDGETS = (5,10,20,30,50,100)
POLICIES = ("random","nonzero","rounds","weight","forecast")
def development():
    old = read(DEV)["generated"]
    def rate(group):
        return (1+sum(t["reference"]!="unknown" for t in group))/(2+len(group))
    split = {flag:[t for t in old.values() if (sum(s.count("=>") for s in t["candidate"])>=3)==flag] for flag in (False,True)}
    assert len(old)==45
    return dict(pooled=rate(list(old.values())),rates=[rate(split[b]) for b in (False,True)])

def priority(scores, k):
    groups = defaultdict(list)
    for i,v in enumerate(scores):
        groups[v].append(i)
    p = [0.0]*len(scores)
    for v in sorted(groups,reverse=True):
        members = groups[v]
        count = min(k, len(members))
        for i in members:
            p[i] = count/len(members)
        k -= count
    assert not k
    return p

def rounds(events,weights,k):
    n = Counter(e for e,w in zip(events,weights) if w)
    if k >= sum(n.values()):
        return priority([w>0 for w in weights],k)
    # Each round selects one remaining positive text per available event.
    quota = defaultdict(float)
    j = 0
    while k:
        live = [e for e,size in n.items() if size>j]
        take = min(k,len(live))
        for e in live:
            quota[e] += take/len(live)
        k -= take
        j += 1
    return [quota[e]/n[e] if w else 0.0 for e,w in zip(events,weights)]

def policy(pool,percent,pooled):
    k = (len(pool)*percent+99)//100
    events = [r["event"] for r in pool]
    w = [abs(r["coef"]) for r in pool]
    rates = [r["rate"] for r in pool]
    p = dict(random=priority([1]*len(w),k),nonzero=priority([a>0 for a in w],k),
             rounds=rounds(events,w,k),weight=priority(w,k),
             forecast=priority([a*b for a,b in zip(w,rates)],k))
    assert all(abs(fsum(a)-k)<1e-7 for a in p.values())
    z = [(a-b)*v for a,b,v in zip(p["weight"],p["nonzero"],w)]
    return dict(checks=k,width=fsum(w), probabilities=p,
                low=fsum(min(v,0.) for v in z),high=fsum(max(v,0.) for v in z),
                estimates=dict(zero=0.,all=fsum(z),pooled=fsum(z)*pooled,
                               feature=fsum(v*b for v,b in zip(z,rates))))

def panel(rows,docs,training,events,editor,drop=None):
    grouped = defaultdict(list)
    for r in rows:
        if r["editor"]==editor and r["replicate"]!=drop:
            grouped[r["event"]].append(r)
    pool = []
    known = 0
    den = (3-int(drop is not None))*len(events)
    for j,e in enumerate(events):
        counts = Counter()
        states = {}
        assert len(grouped[e])==2*(3-int(drop is not None))
        for r in grouped[e]:
            key = r["id"]
            a = 1 if r["arm"]=="DOCUMENT" else -1
            if r["site"]=="pass":
                known += a
            if r["site"]=="unknown":
                counts[key] += a
            assert states.setdefault(key,r["site"])==r["site"]
        for key,d in sorted(counts.items()):
            b = sum(s.count("=>") for s in docs[key])>=2
            pool.append(dict(event=j,key=key,source=e,d=d,coef=100*d/den,rate=training["rates"][int(b)]))
    return pool, 100*known/den

def forecasts():
    records,rows,docs = observed()
    dev = development()
    f = {}
    for kind in PANELS:
        projects = {r["project"] for r in records if r["kind"]==kind}
        if not projects:
            continue
        f[kind] = {}
        for project in ["ALL"]+sorted(projects):
            events = [r["id"] for r in records if r["kind"]==kind and project in ("ALL",r["project"])]
            f[kind][project] = {}
            for ed in EDITORS:
                pool,known = panel(rows,docs,dev,events,ed)
                plans = {str(b):policy(pool,b,dev["pooled"]) for b in BUDGETS}
                f[kind][project][ed] = dict(events=events,pool=pool,known=known,plans=plans)
    return dict(training=dev,forecasts=f,edit=h(read("edit.freeze.json")),responses=h(read("edit.replies.json")))

def seal():
    obj = forecasts()
    name = "forecast.freeze.json"
    if not (ROOT/name).exists():
        save(name,dict(utc=utc(),predictions=obj))
    f = read(name)
    assert f["predictions"]==obj
    assert all(t["received_utc"]<=f["utc"] for r in read("edit.replies.json") for t in r["attempts"])
    print("Forecast", f["utc"], h(f), obj["training"])
    for k,pan in obj["forecasts"].items():
        for ed,x in pan["ALL"].items():
            p=x["plans"]["20"]
            print(k,ed,len(x["events"]),len(x["pool"]),p["checks"],p["low"],p["high"],p["estimates"])

if __name__=="__main__":
    seal()
