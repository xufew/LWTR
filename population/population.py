"""Population vs conditioned audit. Exact probabilities, no sampled tie breaks."""
from pathlib import Path
from fractions import Fraction as F
from math import ceil
from collections import defaultdict
import io,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from roster import *
from robustness import robust
import screens

EDITORS=('Qwen','GLM')
TARGETS=('source','pair','contribution','full')
POLICIES=('random','weight','abstain','opposite','combined','oracle')
def masked():
    packets=freeze()
    a,b=[lines(ROOT/'readings'/(s+'.jsonl')) for s in 'AB']
    for s,g in zip('AB',(a,b)):
        for p,r in zip(lines(ROOT/'blind'/(s+'.jsonl')),g,strict=True):
            assert p==packets[r['id']] and set(r)=={'id','repair','joint','reason','evidence'}
            assert len(r['reason'].strip())>=10 and r['evidence'].strip() and any(r['evidence'] in x for x in p['candidate'])
            assert {r['repair'],r['joint']}<={'pass','fail','unknown'}
            assert (r['joint']!='pass' or r['repair']=='pass') and (r['repair']!='fail' or r['joint']=='fail')
    out={}
    for q in (a,b):
        assert len(q)==len(packets) and set(packets)=={r['id'] for r in q}
    b={r['id']:r for r in b}
    for r in a:
        uid=r['id']
        g={k:r[k] if r[k]==b[uid][k] else 'unknown' for k in ('joint','repair')}
        out[uid]=dict(**g,a=r['joint'],b=b[uid]['joint'])
    return out

def inputs():
    new=masked()
    old={r['id']:r for r in csvrows(C/'results/labels.csv')}
    assert not new.keys()&old.keys()
    pop=data(P/'selection.json')
    cards={r['id']:r for r in lines(P/'intake/cards.jsonl')}
    rows=[dict(r) for r in pop['rows'] if r['scope']=='local']
    chosen={(r['event'],r['editor'],r['replicate']) for r in pop['pairs'] if r['scope']=='local' and r['both_new']}
    assert len(chosen)==47
    roster={(r['event'],r['editor'],int(r['replicate']),r['arm'],r['id']) for r in csvrows(C/'rfc47_pairs.csv')}
    import design
    for r in rows:
        e,uid=r['event'],r['id']
        assert uid and digest(['text',e,pop['documents'][uid]])[:24]==uid
        assert design.site_grade(cards[e],pop['documents'][uid])==r['site']
        key=(e,r['editor'],r['replicate'])
        r['eligible']=key in chosen
        assert r['eligible']==(key+(r['arm'],uid) in roster)
        if uid in old:assert old[uid]['event']==e and r['site']=='unknown'
        r['archived']=old[uid]['reference'] if uid in old else r['site']
        r['grade']=new[uid]['joint'] if uid in new else r['archived']
        r['origin']='site' if r['site']!='unknown' else 'census' if uid in old else 'extra' if uid in new else 'unread'
    assert len(rows)==708 and len({r['id'] for r in rows if r['site']=='unknown'})==173
    return rows
def ledger(rows,editor,target):
    group=[r for r in rows if r['editor']==editor and (target=='full' or r['eligible'])]
    reps=Counter((r['event'],r['arm']) for r in group)
    n=len({r['event'] for r in group})
    assert n==(59 if target=='full' else 13) and all(reps[e,'DOCUMENT']==reps[e,'LOCAL'] for e,a in reps)
    by={}
    for r in group:
        e,uid=r['event'],r['id']
        den={'source':n*reps[e,r['arm']],'pair':len(group)//2,'full':177,'contribution':177}[target]
        t=by.setdefault(uid,dict(event=e,id=uid,site=r['site'],archived=r['archived'],grade=r['grade'],origin=r['origin'],DOCUMENT=0,LOCAL=0,c=F()))
        assert all(t[k]==r[k] for k in ('event','id','site','archived','grade','origin'))
        t['c']+=F(1 if r['arm']=='DOCUMENT' else -1,den)
        t[r['arm']]+=1
    assert sum(t['c'] for t in by.values())==0
    assert all(t['c']==0 for t in by.values() if t['origin']=='unread')
    return list(by.values())
def stats(block,key='grade'):
    return robust([(t['event'],t['id'],t['c'],t[key]) for t in block])
def probabilities(scores,k):
    if not 0<=k<=len(scores):raise ValueError('Bad budget')
    if k==0:return [F()]*len(scores)
    cutoff=sorted(scores,reverse=True)[k-1]
    p=F(k-sum(x>cutoff for x in scores),scores.count(cutoff))
    out=[F(1) if x>cutoff else p if x==cutoff else F() for x in scores]
    assert sum(out)==k
    return out
def diff_range(deltas,fixed):
    observed=sum((x for x,f in zip(deltas,fixed,strict=True) if f),F())
    return [observed+sum((q(F(),x) for x,f in zip(deltas,fixed,strict=True) if not f),F()) for q in (min,max)]
def value(v):return round(float(v),9)
def budget(items,k,policy):
    # All coefficients already include source or pair normalization.
    w=[abs(t['c'])*100 for t in items]
    def score(t,m):
        d,b=t['direct'],t['structured']
        opposite={d,b}=={'pass','fail'}
        return dict(random=0,weight=m,opposite=int(opposite),abstain=int('unknown' in (d,b)),
                    combined=m*(1+opposite),oracle=m*(t['grade']!='unknown'))[policy]
    p=probabilities([score(t,m) for t,m in zip(items,w)],k)
    n=len(p)
    delta=[m*(z-F(k,n)) for m,z in zip(w,p)]
    def total(fn):return sum((z*fn(t,m) for t,m,z in zip(items,w,p)),F())
    lower,upper=diff_range(delta,[t['grade']!='unknown' for t in items])
    before=diff_range(delta,[t['archived']!='unknown' for t in items])
    agnostic=diff_range(delta,[False]*n)
    gain=total(lambda t,m:m*(t['grade']!='unknown'))
    return dict(checks=k,gain=gain,if_all=total(lambda t,m:m),
        excess=gain-sum((m for t,m in zip(items,w) if t['grade']!='unknown'),F())*k/n,
        prior_low=before[0],prior_high=before[1],low=lower,high=upper,
        unseen_low=agnostic[0],unseen_high=agnostic[1],
        FP=total(lambda t,m:t['grade']=='fail' and t['direct']=='pass'),
        FR=total(lambda t,m:t['grade']=='pass' and t['direct']=='fail'),
        open_count=total(lambda t,m:t['grade']=='unknown'))
def screen(block,predictions):
    for t in block:
        if t['site']!='unknown':continue
        for method in ('direct','structured'):
            record=predictions[t['id'],method]
            t[method]=record['joint'] if record['status']=='valid' else 'invalid'
def write_csv(name,records):
    buf=io.StringIO(newline='')
    writer=csv.DictWriter(buf,fieldnames=list(records[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    put(ROOT/'results'/name,buf.getvalue().encode())
def compute():
    rows=inputs()
    new=masked()
    print('Masked',Counter(r['joint'] for r in new.values()),Counter((r['a'],r['b']) for r in new.values()))
    pred=screens.verify()
    details={};trace=[];curves=[];summary=[]
    for target in TARGETS:
        both={}
        for editor in EDITORS:
            block=ledger(rows,editor,target)
            screen(block,pred)
            pool=[t for t in block if t['site']=='unknown']
            st=stats(block)
            detail=dict(site=stats(block,'site')['bounds_pp'],archived=stats(block,'archived')['bounds_pp'],reference=st,
                weights=Counter(str(abs(t['c'])) for t in pool),grades=Counter(t['grade'] for t in pool),
                origins=Counter(t['origin'] for t in pool),nonzero_open=sum(1 for t in pool if t['c'] and t['grade']=='unknown'))
            assert abs(sum(float(abs(t['c'])*100) for t in pool)-(detail['site'][1]-detail['site'][0]))<1e-7
            print(target,editor,detail['site'],detail['archived'],st['bounds_pp'],detail['weights'],detail['grades'],st['min_reopen'])
            details[target+'/'+editor]=detail
            for t in pool:
                trace.append(dict(target=target,editor=editor,**t))
            for percent in (10,20,30,50,100):
                for policy in POLICIES:
                    result=budget(pool,ceil(F(percent*len(pool),100)),policy)
                    both[editor,percent,policy]=result
                    curves.append(dict(target=target,editor=editor,percent=percent,policy=policy,**{k:value(v) for k,v in result.items()}))
        for percent in (10,20,30,50,100):
            for policy in POLICIES:
                q,g=[both[e,percent,policy] for e in EDITORS]
                sums={'checks','FP','FR','open_count'}
                line=dict(target=target,percent=percent,policy=policy,**{k:value(F(q[k]+g[k],1 if k in sums else 2)) for k in q})
                assert line['low']<=line['excess']<=line['high'] and line['prior_low']<=line['excess']<=line['prior_high']
                if percent==20 and policy in ('random','weight','abstain','oracle'):
                    print(policy,*(round(line[k],4) for k in ['gain','excess','FP','FR','prior_high','high','unseen_high']))
                summary.append(line)
    write_csv('ledger.csv',trace)
    write_csv('by_editor.csv',curves)
    write_csv('targets.csv',summary)
    put(ROOT/'results'/'bounds.json',enc(details)+b'\n')
    put(ROOT/'results'/'additional.json',enc(new)+b'\n')
    return summary
if __name__=='__main__':compute()
