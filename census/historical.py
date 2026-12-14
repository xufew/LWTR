"""Run with Python 3.10+. Read the two published ZIPs only. No network or model calls."""
from pathlib import Path
from hashlib import sha256
import json, csv, io
from fractions import Fraction as F
from collections import Counter, defaultdict
from zipfile import ZipFile
from math import comb, ceil



HERE=Path(__file__).resolve().parent
root=HERE/'inputs' if (HERE/'inputs').is_dir() else HERE.parent
OUT=HERE/'results'
OUT.mkdir(exist_ok=True)
def readzip(name, folder, key):
    file = next(f for f in (root/name,root/'packages'/name,root/folder/name) if f.exists())
    assert sha256(file.read_bytes()).hexdigest()==key
    return ZipFile(file)
a = readzip("LWTR-benchmark-v1.zip","lwtr_benchmark_v1","a87860f93ff02284a9ea51d1fa600536a20642451f9dcdde4a4dc1a937c3f82a")
r = readzip("LWTR-prospective-audit-v1.zip","prospective_audit_v1","865356d5d59446a4206af6506d1f4dfe9a6de05954413ebf6b6876544d4b99c8")
def rows(z,name):
    return [json.loads(x) for x in z.read(name).splitlines()]
def csvbytes(name,lst):
    buf=io.StringIO(newline='')
    w=csv.DictWriter(buf,fieldnames=list(lst[0]),lineterminator=chr(10))
    w.writeheader()
    w.writerows(lst)
    return buf.getvalue().encode()
def dump(name,lst):
    data=csvbytes(name,lst)
    p=OUT/name
    if p.exists() and p.read_bytes()!=data:raise ValueError('Output drift '+name)
    if not p.exists():p.write_bytes(data)
def v(x):
    return round(float(x),8)
def coefs(data):
    # Equal weight per retained event, and equal weight per pair within an event.
    n=Counter(x['event'] for x in data if x['arm']=='DOCUMENT')
    z=defaultdict(F)
    for x in data:
        z[x['id']]+=F(1 if x['arm']=='DOCUMENT' else -1, n[x['event']])
    return len(n),z

# Historical grade access. An unresolved check still costs one unit.
historical=rows(a,'audit_budget_v1/RECORDS.jsonl')
archive=json.loads(a.read('audit_budget_v1/RESULTS.json'))
curves=[];stops=[]
for panel,editor in sorted({(x['panel'],x['editor']) for x in historical}):
    block=[x for x in historical if (x['panel'],x['editor'])==(panel,editor)]
    n,weight=coefs(block)
    ids=[x['id'] for x in block]
    N=len(ids)
    assert len(set(ids))==N
    assert sum(map(abs,weight.values()))==2*n
    for rule in ('random','opposite','abstain','weight','combined'):
        by_score=defaultdict(list)
        for x in block:
            d=x['direct'];t=x['structured'];y=x['reference'];c=weight[x['id']]
            conflict=int({d,t}=={'pass','fail'})
            key=dict(random=0,opposite=conflict,abstain=int('unknown' in (d,t)),
                     weight=abs(c),combined=abs(c)*(1+conflict))[rule]
            # Changes to lower endpoint and the decrease in upper endpoint.
            gain=abs(c) if y!='unknown' else F()
            plus=gain if (c>0 and y=='pass') or (c<0 and y=='fail') else F()
            by_score[key].append((plus,gain-plus,int({d,y}=={'pass','fail'})))
        base=(F(),F(),0)
        used=0;local=[]
        for k in sorted(by_score,reverse=True):
            tied=by_score[k]
            # All subsets of each tie, aggregated by size and changes.
            dist=[Counter() for i in range(len(tied)+1)]
            dist[0][(F(),F(),0)]=1
            for ix,vec in enumerate(tied,1):
                for j in range(ix,0,-1):
                    for b,m in dist[j-1].items():
                        dist[j][tuple(x+y for x,y in zip(b,vec))]+=m
            for take,count in enumerate(dist):
                if used and take==0: continue
                total=comb(len(tied),take)
                assert sum(count.values())==total
                val=Counter()
                for keys,m in count.items():
                    lo,hi,mistakes=(x+y for x,y in zip(base,keys))
                    lo-=n; hi=n-hi
                    assert lo<=hi
                    width=100*(hi-lo)/n
                    val['pp']+=m*(200-width)
                    val['errors']+=m*mistakes
                    val['winner']+=m*int(lo>0 or hi<0)
                    for lim in (100,50,25):val[str(lim)]+=m*int(width<=lim)
                value={key:F(x,total) for key,x in val.items()}
                local.append(value)
                curves.append(dict(panel=panel,editor=editor,policy=rule,k=used+take,N=N,
                                   **{k:v(x) for k,x in value.items()}))
            used+=len(tied)
            base=tuple(x+sum(y[j] for y in tied) for j,x in enumerate(base))
        assert len(local)==N+1
        target=archive["panels"][panel][editor]["percent"]["20"][rule]
        assert abs(local[ceil(N/5)]['pp']-target['supported']['reduction_pp'])<1e-7
        assert abs(local[ceil(N/5)]['errors']-target['expected_errors'])<1e-7
        for aim in ('winner','100','50','25'):
            probs=[x[aim] for x in local]
            assert probs==sorted(probs)
            reach=probs[-1]==1
            # Nested prefixes. P(T<=k) equals the probability of meeting the criterion at k.
            def kth(q):return next((j for j,p in enumerate(probs) if p>=q),None)
            stops.append(dict(panel=panel,editor=editor,N=N,policy=rule,target=aim,
                              reachable=reach,mean_checks=v(sum(1-p for p in probs[:-1])) if reach else None,
                              median=kth(F(1,2)),p95=kth(F(95,100)),prob_at_N_minus_1=v(probs[-2])))
dump('historical_curves.csv',curves)
dump('first_budget.csv',stops)
# RFC supplementary roster. No unobserved grade is filled.
sel=json.loads(r.read('selection.json'))
all_pairs=[p for p in sel['pairs'] if p['scope']=='local' and p['both_new']]
old=sel['chosen']
ref={x['id']:x for x in rows(r,'budget_input.jsonl')}
assert len(all_pairs)==47 and len(old)==24 and len(ref)==48
events=sorted(set(x['event'] for x in all_pairs))
assert len(events)==24 and all(x in all_pairs for x in old)
assignments=[]
for p in all_pairs:
    for arm in ('LOCAL','DOCUMENT'):
        uid=p[arm]
        assignments.append(dict(editor=p['editor'],event=p['event'],replicate=p['replicate'],arm=arm,id=uid,
                                original_pair=p in old,original_text=uid in ref))
assert len(set(x['id'] for x in assignments))==91
assert list(csv.DictReader(io.StringIO((HERE/'rfc47_pairs.csv').read_text())))==[{k:str(v) for k,v in row.items()} for row in assignments]
event_by_id={x['id']:x['event'] for x in assignments}
prior={x['id']:x for x in rows(r,'blind/A.jsonl')}
evidence={}
for uid,p in prior.items():
    e=event_by_id[uid]
    body={k:p[k] for k in ('original','published','marked_passage','obligation')}
    assert evidence.setdefault(e,body)==body
assert set(evidence)==set(events) and set(prior)==set(ref)
packets={uid:dict(id=uid,**evidence[e],candidate=sel['documents'][uid]) for uid,e in event_by_id.items()}
assert all(packets[uid]==p for uid,p in prior.items())
assert {p['id']:p for p in map(json.loads,(HERE/'blind/all91_E0.jsonl').read_bytes().splitlines())}==packets
final=[]
for panel,editor in sorted({(x['panel'],x['editor']) for x in historical}):
    data=[x for x in historical if (x['panel'],x['editor'])==(panel,editor)]
    n,w=coefs(data)
    fixed=sum((w[x['id']] for x in data if x['reference']=='pass'), F())
    left=[w[x['id']] for x in data if x['reference']=='unknown']
    lo,hi=[v(100*(fixed+sum(f(0,u) for u in left))/n) for f in (min,max)]
    final.append(dict(panel=panel,editor=editor,N=len(data),open_texts=len(left),lower_pp=lo,upper_pp=hi))

dump('historical_final.csv',final)
assert len(set(e.split('-')[0] for e in events))==24
assert len(set(x['event'] for x in old))==24
assert Counter(x['reference'] for x in ref.values())=={'unknown':5,'pass':39,'fail':4}
