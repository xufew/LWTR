"""Offline, fixed-policy analysis of the new-project transfer study."""
import sys, random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from policies import *
from review import div, intervals, gain, arithmetic, extract_results

def mean(xs):
    a=list(xs)
    return div(math.fsum(a),len(a))

def costs(jobs,replies):
    per=defaultdict(dict)
    for j,r in zip(jobs,replies,strict=True):
        a=r['attempts']
        n=len(j['keys'])
        for k in j['keys']:
            per[k][j['editor']]=dict(tokens=sum(t['usage']['total_tokens'] for t in a if t['usage'])/n,
                seconds=math.fsum(t['seconds'] for t in a)/n,missing=sum(t['usage'] is None for t in a)/n)
    return dict(per)

def resources(p,pr,labels,cost,m):
    ids=EDITORS if m=='agreement' else [m] if m in EDITORS else []
    def weighted(f):
        return math.fsum(f(x['key'])*v for x,v in zip(p,pr,strict=True))
    out={name:weighted(lambda k:math.fsum(cost[k][ed][name] for ed in ids)) for name in ('tokens','seconds','missing')}
    out.update(checks=math.fsum(pr),settled=weighted(lambda k:labels[k]!='unknown'),
               unresolved=weighted(lambda k:labels[k]=='unknown'),fail=weighted(lambda k:labels[k]=='fail'),
               width=gain(p,pr,labels))
    return out

def pooled_cost(entries):
    d={k:math.fsum(row[k] for row in entries) for k in entries[0]}
    d['decisions_per_check']=div(d['settled'],d['checks'])
    d['mean_width_per_1000_known_tokens']=div(1000*d['width']/len(entries),d['tokens'])
    return d

def score(panel,m,labels,cost,global_group=False):
    p=panel['pool']
    start=panel['known']
    before=intervals(p,start,{r['key']:'unknown' for r in p})
    after=intervals(p,start,labels)
    curves={}; bills={}
    for budget,policy in panel['plans'].items():
        k=policy['checks']
        probs=dict(policy['probabilities'],oracle=allocation.priority(
            [abs(x['d'])*(labels[x['key']]!='unknown') for x in p],k))
        g={name:gain(p,v,labels) for name,v in probs.items()}
        assert all(v<=g['oracle']+1e-8 for v in g.values())
        gap=g['weight']-g['nonzero']
        assert policy['low']-1e-8<=gap<=policy['high']+1e-8
        assert abs(policy['width']-(before[1]-before[0]))<1e-8
        if budget=='100':assert abs(g['oracle']-policy['width']+after[1]-after[0])<1e-8
        curves[budget]=dict(**g,extra=gap,low=policy['low'],high=policy['high'],width=policy['width'],
                            **{'pred_'+k:v for k,v in policy['estimates'].items()})
        if global_group:bills[budget]={name:resources(p,v,labels,cost,m) for name,v in probs.items()}
    return dict(events=len(panel['events']),pool=len(p),checks=panel['plans']['20']['checks'],
                weights=Counter(str(abs(r['d'])) for r in p),counts=Counter(labels[r['key']] for r in p),
                before=before,after=after,curves=curves),bills

def forecast_error(projects):
    out={key:mean(abs(row['pred_'+key]-row['extra']) for row in projects) for key in ('feature','pooled','all','zero')}
    win=bool(projects) and all(out['feature']<out[k]-1e-10 for k in out if k!='feature')
    return dict(n=len(projects),mae=out,feature_beats_all=win)

def evaluate_method(by_group,m,labels,cost):
    out={}
    for name,both in by_group.items():
        summary={}; bills={}
        for ed,v in both.items():
            summary[ed],bills[ed]=score(v,m,labels,cost,name=='ALL')
        curves={str(b):arithmetic([s['curves'][str(b)] for s in summary.values()]) for b in BUDGETS}
        out[name]=dict(editors=summary,curves=curves)
        if name=='ALL':
            out[name]['resources']={b:{s:pooled_cost([bills[ed][b][s] for ed in EDITORS]) for s in pol}
                                    for b,pol in bills[EDITORS[0]].items()}
    projects={n[8:]:s['curves']['20'] for n,s in out.items() if n.startswith('project/')}
    informative=[n for n,c in projects.items() if c['high']>1e-9 or c['low']< -1e-9]
    return dict(groups=out,diagnostic=forecast_error(list(projects.values())),
                informative=informative,opportunity=forecast_error([projects[n] for n in informative]))

def histograms(slots,grades):
    out={}
    for e,(_,p) in slots.items():
        counts=[0]*(REPS+1)
        settled=counts.copy()
        for x in p:
            j=abs(x['d'])
            counts[j]+=1
            settled[j]+=int(grades[x['key']]!='unknown')
        out[e]=(counts,settled)
    return out
def gap(hist,es,R=REPS):
    # Each occurrence of a resampled project is a complete separate copy.
    n=[0]*(REPS+1); y=n.copy()
    for e in es:
        counts,resolved=hist[e]
        for j in range(R+1):
            n[j]+=counts[j]; y[j]+=resolved[j]
    left=(sum(n)+4)//5
    nonzero=sum(n[1:])
    if left>=nonzero:return 0.
    base=left/nonzero
    terms=[]
    for j in range(R,0,-1):
        if not n[j]:continue
        take=min(left,n[j])
        terms.append((take/n[j]-base)*j*y[j])
        left-=take
    assert not left
    return math.fsum(terms)*100/(len(es)*R)
def perturb(cases,rows,items,dev,labels,primary):
    by=groups(cases); projects=sorted(by); events=list(cases)
    def panels(drop):
        return {ed:histograms(get_slots(rows,items,ed,dev,drop),labels) for ed in EDITORS}
    full=panels(0)
    def compute(es,H=full,R=REPS):
        return mean(gap(t,es,R) for t in H.values())
    def blocks(ps):
        return compute([e for p in ps for e in by[p]])
    for ed,hist in full.items():
        assert abs(gap(hist,events)-primary['ALL']['editors'][ed]['curves']['20']['extra'])<1e-8
    for p,es in by.items():
        assert abs(compute(es)-primary['project/'+p]['curves']['20']['extra'])<1e-8
    rng=random.Random(14122026)
    draws=sorted(blocks(rng.choices(projects,k=len(projects))) for _ in range(2000))
    return dict(omit_project={p:blocks([j for j in projects if j!=p]) for p in projects},
                omit_event={e:compute([j for j in events if j!=e]) for e in events},
                omit_repeat={str(i):compute(events,panels(i),REPS-1) for i in range(1,REPS+1)},
                quantiles=[draws[49],draws[1949]],all=draws)
def evaluate():
    assert read('inputs.json')==roster()
    cases,rows,items,edit_stats=edits()
    forecast=confirm(cases,rows,items)
    jobs,binding=prepare('extract','verify')
    f=read('extract.freeze.json')
    assert f['binding']==binding
    assert read('prediction.freeze.json')['utc']<=f['utc']
    assert read('edit.freeze.json')['utc']>=max(a['received_utc'] for r in read('prior.replies.json') for a in r['attempts'])
    full,examples,checks=extract_results('extract',cases,{**items,**controls(cases)})
    cost=costs(jobs,read('extract.replies.json'))
    assert set(full)==set(cost) and set(examples)==set(items)
    for ed in EDITORS:assert all(ed in v for v in cost.values())
    assert abs(sum(t['tokens'] for x in cost.values() for t in x.values())-checks['usage']['tokens'])<1e-6
    edit_stats.update(slots=len(rows),status_by_slot=Counter(t['status'] for t in rows),sites=Counter(t['site'] for t in rows))
    for phase,usage_stats in [('edit',edit_stats),('extract',checks['usage'])]:
        usage_stats['seconds']=math.fsum(a['seconds'] for r in read(phase+'.replies.json') for a in r['attempts'])
    report=dict(events=len(cases),projects=len(groups(cases)),styles=Counter(styles(cases).values()),
                sources=Counter(r['group'] for r in cases.values()),edit=edit_stats,checks=checks)
    save('results/ledger.json',dict(slots=rows,readings=full,cost=cost))
    for m in METHODS:
        labels={k:r['grades'][m] for k,r in examples.items()}
        result=evaluate_method(forecast['by_group'],m,labels,cost)
        if m=='agreement':
            sens=perturb(cases,rows,items,forecast['training'],labels,result['groups'])
            save('results/sensitivity.json',sens)
            result['sensitivity']=dict(quantiles=sens['quantiles'],**{k:[min(v.values()),max(v.values())] for k,v in sens.items() if k.startswith('omit')})
        report[m]=result
        print(m,checks[m]['all'],{s:round(x,5) for s,x in result['groups']['ALL']['curves']['20'].items()})
    save('results/report.json',report)
    stamp=frozen('results.freeze.json',dict(inputs=fp(['extract.freeze.json','extract.replies.json']),
                  results=fp(['results/'+n+'.json' for n in ('ledger','report','sensitivity')])))
    assert max(a['received_utc'] for r in read('extract.replies.json') for a in r['attempts'])<=stamp['utc']
    print('Primary',report['agreement']['opportunity'],report['agreement']['sensitivity'])
    return report
if __name__=='__main__':evaluate()
