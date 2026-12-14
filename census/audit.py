"""Exact equal-text budgets with uniform ties, retaining multiplicity via signed weights."""
from fractions import Fraction as F
from math import ceil, comb
from collections import Counter, defaultdict
POLICIES=('random','opposite','abstain','weight','combined')
def fp(row):return int(row['direct']=='pass' and row['reference']=='fail')
def fn(row):return int(row['direct']=='fail' and row['reference']=='pass')

def priority(row,policy):
    d,t=row['direct'],row['structured']
    opposite=int({d,t}=={'pass','fail'})
    return dict(random=0,opposite=opposite,abstain=int('unknown' in (d,t)),
                weight=abs(row['c']),combined=abs(row['c'])*(1+opposite))[policy]

def effects(row):
    # Integer sixths suffice for 1..3 repeats. First two entries lift L and lower U.
    c=row['c']*6
    assert c.denominator==1
    y=row['reference']
    gain=abs(int(c)) if y!='unknown' else 0
    lower=gain if (c>0 and y=='pass') or (c<0 and y=='fail') else 0
    return lower,gain-lower,fp(row),fn(row)

def table(block,policy,full=True):
    n=len({r['event'] for r in block})
    total=sum(abs(r['c']) for r in block)*6
    assert total.denominator==1 and sum(r['c'] for r in block)==0
    zero=int(total/2)
    assert 2*zero==total
    groups=defaultdict(list)
    for row in block:groups[priority(row,policy)].append(effects(row))
    used=0
    sums=[0]*4
    result=[]
    for score in sorted(groups,reverse=True):
        group=groups[score]; g=len(group)
        batch=list(map(sum,zip(*group)))
        if full:
            # Number of prefixes of each size producing a given change at the two endpoints.
            dist=[Counter() for _ in range(g+1)]
            dist[0][0,0]=1
            for i,(l,u,_,_) in enumerate(group):
                for j in range(i+1,0,-1):
                    for (a,b),count in dist[j-1].items():
                        dist[j][a+l,b+u]+=count
        for k in range(int(used>0),g+1):
            if not full and used+k!=ceil(len(block)/5):continue
            l,u,x,y=(F(a*g+b*k,g) for a,b in zip(sums,batch))
            row=dict(k=used+k,initial_width=100*F(2*zero,6*n),gain=100*(l+u)/(6*n),
                     lower=100*(l-zero)/(6*n),upper=100*(zero-u)/(6*n),false_pass=x,false_reject=y,errors=x+y)
            if full:
                d=dist[k]; denom=comb(g,k)
                assert sum(d.values())==denom
                counts=Counter()
                for (a,b),m in d.items():
                    lo=sums[0]+a-zero; hi=zero-sums[1]-b
                    assert lo<=hi
                    counts['winner']+=m*int(lo>0 or hi<0)
                    for target in (100,50,25):
                        counts[str(target)]+=m*int(100*(hi-lo)<=target*6*n)
                row.update({key:F(v,denom) for key,v in counts.items()})
            result.append(row)
        sums=[a+b for a,b in zip(sums,batch)]
        used+=g
    assert len(result)==(len(block)+1 if full else 1)
    return result

def stop(curve,target):
    p=[r[target] for r in curve]
    assert p==sorted(p)
    def percentile(q):return next((i for i,x in enumerate(p) if x>=q),None)
    return dict(target=target,reachable=bool(p[-1]),mean_checks=sum(1-x for x in p[:-1]) if p[-1] else None,
                median=percentile(F(1,2)),p95=percentile(F(95,100)))

def rounded(item):
    return {k:round(float(v),8) if isinstance(v,F) else v for k,v in item.items()}

def run(rows,dump):
    cols=('gain','false_pass','false_reject','errors')
    allcurves=[]; stops=[]; loo=[]; digests={}
    for which in ('reference','timed'):
        current=[dict(row,reference=row[which]) for row in rows]
        for omit in ['none']+sorted({r['event'] for r in current}):
            if omit!='none' and which=='timed':continue
            by={ed:[r for r in current if r['editor']==ed and r['event']!=omit] for ed in ('Qwen','GLM')}
            outcomes={}
            for ed,block in by.items():
                n=len({r['event'] for r in block})
                for rule in POLICIES:
                    ix=dict(reference=which,editor=ed,policy=rule,sources=n,texts=len(block))
                    curve=table(block,rule,omit=='none')
                    if omit=='none':
                        allcurves.extend(rounded(dict(**ix,**t)) for t in curve)
                        stops.extend(rounded(dict(**ix,**stop(curve,k))) for k in ('winner','100','50','25'))
                    outcomes[ed,rule]=curve
            for percent in ((5,10,20,30,50,100) if omit=='none' else (20,)):
                for rule in POLICIES:
                    pair=[outcomes[ed,rule][ceil(len(by[ed])*percent/100) if omit=='none' else 0] for ed in by]
                    summary=dict(checks=sum(p['k'] for p in pair),
                                 **{k:sum(p[k] for p in pair)/(2 if k=='gain' else 1) for k in cols})
                    if omit=='none':
                        digests.setdefault(which,{}).setdefault(str(percent),{})[rule]=rounded(summary)
                    if percent==20 and which=='reference':
                        loo.append(rounded(dict(omitted=omit,policy=rule,**summary,
                                   qwen_gain=pair[0]['gain'],glm_gain=pair[1]['gain'],
                                   qwen_errors=pair[0]['errors'],glm_errors=pair[1]['errors'])))
    dump('rfc_curves.csv',allcurves)
    dump('rfc_stops.csv',stops)
    dump('omit_source.csv',loo)
    index={(r['omitted'],r['policy']):r for r in loo}
    without=[r['omitted'] for r in loo if r['omitted']!='none' and r['policy']=='random']
    assert len(without)==24
    defdiff={e:round(index[e,'weight']['gain']-index[e,'random']['gain'],7) for e in without}
    digests['leave_one_weight_gain_over_random']=dict(min=min(defdiff.values()),max=max(defdiff.values()),
        worst=min(defdiff,key=defdiff.get),best=max(defdiff,key=defdiff.get))
    return digests
