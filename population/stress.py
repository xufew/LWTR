"""Exploratory source resampling, reference diagnostics and pre-review bounds."""
from pathlib import Path
import sys,random
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import population as p

def rowsummary():
    rows=p.inputs()
    extra=p.masked()
    res={}
    report=[]
    pred=p.screens.verify()
    held={}
    for editor in p.EDITORS:
        block=p.ledger(rows,editor,'full')
        p.screen(block,pred)
        for t in block:
            if t['site']!='unknown':continue
            prior=held.setdefault(t['id'],t)
            assert all(t[k]==prior[k] for k in ('event','grade','origin','direct','structured'))
        for e in sorted({t['event'] for t in block}):
            event=[t for t in block if t['event']==e]
            net=Counter()
            for t in event:
                d=t['DOCUMENT']-t['LOCAL']
                if t['grade']=='pass':net['known']+=d
                if t['grade']=='unknown':net['minus']+=min(0,d);net['plus']+=max(0,d)
            lower=net['known']+net['minus']
            upper=net['known']+net['plus']
            assert -3<=lower<=upper<=3
            res[editor,e]=(lower,upper)
            report.append(dict(event=e,editor=editor,min_net=lower,max_net=upper,divisor=3))
    sources=sorted({r['event'] for r in rows})
    assert len(res)==118 and len(sources)==59 and len(held)==173
    p.write_csv('event_effects.csv',report)
    # Same 59 indices in each editor. No claim about random sampling of RFCs.
    rng=random.Random(1214)
    draws={ed:([],[]) for ed in p.EDITORS}
    for _ in range(20000):
        sample=[sources[rng.randrange(len(sources))] for _ in sources]
        for ed in p.EDITORS:
            for j in (0,1):draws[ed][j].append(sum(res[ed,e][j] for e in sample))
    stats={}
    for ed,(l,u) in draws.items():
        stats[ed]=dict(lower025=sorted(l)[499],upper975=sorted(u)[19499],den=177,
                       strict_pos=sum(x>0 for x in l),strict_neg=sum(x<0 for x in u),n=20000)
    p.put(p.ROOT/'results'/'resampling.json',p.enc(stats)+b'\n')
    # Separate truly identical source-text records from editor-specific slots.
    grades=[]
    for panel,f in [('all',lambda x:True),('new',lambda x:x['id'] in extra),('census',lambda x:x['origin']=='census')]:
        sub=[r for r in held.values() if f(r)]
        for policy in ('direct','structured','accept'):
            c=Counter()
            for x in sub:
                ref=x['grade']
                y=x[policy] if policy!='accept' else 'pass'
                key=('invalid' if y=='invalid' else 'abstain' if y=='unknown' else 'unverified' if ref=='unknown'
                     else 'correct' if y==ref else 'FP' if y=='pass' else 'FR')
                c[key]+=1
                c['detected']+=int(y=='fail' and ref=='fail')
            assert len(sub)==sum(v for k,v in c.items() if k!='detected')
            grades.append(dict(panel=panel,policy=policy,n=len(sub),**{k:c[k] for k in ('correct','FP','FR','abstain','invalid','unverified','detected')},
                failures=sum(r['grade']=='fail' for r in sub),failure_events=len({r['event'] for r in sub if r['grade']=='fail'})))
    p.write_csv('screening.csv',grades)
    attempts=[a for r in p.data(p.ROOT/'replies.json') for a in r['attempts']]
    account=dict(assigned=164,attempts=len(attempts),limited=sum(bool(x['rate_limited']) for x in attempts),
      unknown_usage=sum(x['usage'] is None for x in attempts),known_tokens=sum((x['usage'] or {}).get('total_tokens',0) for x in attempts))
    p.put(p.ROOT/'results'/'usage.json',p.enc(account)+b'\n')
    print(stats,account)
if __name__=='__main__':rowsummary()
