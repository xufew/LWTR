"""Recheck old texts and evaluate masked controlled contrasts. Offline."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def div(a,b):
    return a/b if b else None
def summary(rows,method):
    cells=Counter((r['ref'],r['grades'][method]) for r in rows)
    contrast=defaultdict(dict)
    for r in rows:
        if r['ref'] in ('pass','fail'):
            contrast[r['source'],r['kind']][r['ref']]=r['grades'][method]
    assert all(len(d)==2 for d in contrast.values())
    right=sum(d['pass']=='pass' and d['fail']=='fail' for d in contrast.values())
    n=len(contrast)
    fp,fr=cells['fail','pass'],cells['pass','fail']
    abstain=cells['pass','unknown']+cells['fail','unknown']
    traps=sum(v for (ref,_),v in cells.items() if ref=='unknown')
    forced=traps-cells['unknown','unknown']
    return dict(pairs=n,both_right=right,fp=fp,fr=fr,abstain=abstain,
        false_pass=div(fp,n),false_reject=div(fr,n),
        false_pass_decided=div(fp,n-cells['fail','unknown']),
        false_reject_decided=div(fr,n-cells['pass','unknown']),
        traps=traps,trap_decided=forced,correct_decided=2*n-abstain-fp-fr)
def intervals(pool,start,grades):
    total=[start]
    lo=[]; hi=[]
    for r in pool:
        y=grades[r['key']]
        a=r['coef']
        if y=='pass':total.append(a)
        if y=='unknown':
            lo.append(min(a,0))
            hi.append(max(a,0))
    return [round(math.fsum(total+xs),10) for xs in (lo,hi)]
def gain(pool,probs,grades):
    return math.fsum(abs(r['coef'])*p for r,p in zip(pool,probs,strict=True) if grades[r['key']]!='unknown')
def arithmetic(rows):
    return {k:math.fsum(x[k] for x in rows)/len(rows) for k in rows[0]}
def extract_results(phase,cases,items):
    jobs=batches(cases,items,phase)
    replies=validate(phase,jobs)
    spans,invalid=decode(jobs,replies,items)
    full={k:dict(**v,extracted=spans[k],grades=judged(cases[v['source']],v['text'],spans[k])) for k,v in items.items()}
    examples={k:r for k,r in full.items() if r['kind']=='editor'}
    controls=[r for r in full.values() if r['kind']!='editor']
    results=dict(usage=usage(replies),invalid=invalid,control_cases=len(controls),distinct=len(examples),
                 cases=len({r['source'] for r in examples.values()}))
    for m in METHODS:
        results[m]=dict(all=Counter(r['grades'][m] for r in examples.values()),
            old_open=Counter(r['grades'][m] for r in examples.values() if r['grades']['frozen']=='unknown'),
            controls=summary(controls,m),
            by_control={kind:summary([r for r in controls if r['kind']==kind],m)
                        for kind in sorted({r['kind'] for r in controls})})
    return full,examples,results
def prior_results():
    cases,items=old()
    assert devbinding(batches(cases,items,'prior'))==read('prior.freeze.json')['binding']
    full,examples,res=extract_results('prior',cases,items)
    previous=read(V/'results/ledger.json')['open']
    assert all(r['grades']['frozen']==previous[k]['grade'] for k,r in examples.items())
    choices=read(V/'forecast.freeze.json')['predictions']['forecasts']['correction']['ALL']
    for method in METHODS:
        labels={k:r['grades'][method] for k,r in examples.items()}
        audit={}
        for ed,v in choices.items():
            p=v['plans']['20']
            g={name:gain(v['pool'],q,labels) for name,q in p['probabilities'].items()}
            g['extra']=g['weight']-g['nonzero']
            audit[ed]=dict(gains=g,checks=p['checks'],bounds=intervals(v['pool'],v['known'],labels))
        res[method]['audit']=audit
        res[method]['mean']=arithmetic([v['gains'] for v in audit.values()])
    assert abs(res['frozen']['mean']['extra']-0.4787703916874797)<1e-8
    save('prior/ledger.json',full)
    save('prior/report.json',res)
    for m in METHODS:
        print(m,res[m]['old_open'],{k:res[m]['controls'][k] for k in ('both_right','fp','fr','abstain','trap_decided')}, {k:round(x,3) for k,x in res[m]['mean'].items()})
    print('Extraction status',res['usage'],res['invalid'])
    return res
if __name__=='__main__':prior_results()
