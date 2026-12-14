"""Grade-free planning. Only old grades, observed texts and slot counts enter."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from protocol import *
import allocation

BUDGETS=(5,10,20,30,50,100)
def feature(doc):
    return ''.join(str(int(b)) for b in (sum(t.count('=>') for t in doc)>=2,bool(strings(doc[0])),len(doc[0].split())>=22))
def training():
    prior=[r for r in read('prior/ledger.json').values() if r['kind']=='editor']
    assert len(prior)==179
    n=Counter(); ok=Counter()
    for r in prior:
        key=feature(r['text'])
        n[key]+=1
        ok[key]+=int(r['grades']['agreement']!='unknown')
    base=(sum(ok.values())+1)/(len(prior)+2)
    return dict(base=base,counts=n,settled=ok,rate={key:(ok[key]+4*base)/(n[key]+4) for key in (format(i,'03b') for i in range(8))})
def get_slots(rows,items,editor,train,drop=0):
    slots=defaultdict(Counter)
    known=Counter()
    for r in rows:
        if r['editor']!=editor or r['replicate']==drop:continue
        e=r['event']
        delta=1 if r['arm']=='DOCUMENT' else -1
        if r['site']=='pass':known[e]+=delta
        if r['site']=='unknown':slots[e][r['id']]+=delta
    out={}
    for e in {t['event'] for t in rows}:
        open_list=[]
        for k,d in sorted(slots[e].items()):
            idx=feature(items[k]['text'])
            open_list.append(dict(source=e,key=k,d=d,fmt=int(idx[0]),rate=train['rate'][idx]))
        out[e]=(known[e],open_list)
    return out
def pool(slots,events,R=REPS):
    assert events
    den=len(events)*R
    p=[dict(t,coef=100*t['d']/den,event=j) for j,e in enumerate(events) for t in slots[e][1]]
    return 100*sum(slots[e][0] for e in events)/den,p
def plan(p,b,base):
    a=allocation.policy(p,b,base)
    d=a['probabilities']
    k=a['checks']
    w=[abs(t['d']) for t in p]
    # Ties are determined on integer counts to avoid floating-point near ties.
    d['weight']=allocation.priority(w,k)
    d['format']=allocation.priority([(v>0,t['fmt'] if v else 0) for t,v in zip(p,w)],k)
    d['resolution']=allocation.priority([t['rate'] if v else 0 for t,v in zip(p,w)],k)
    d['format_weight']=allocation.priority([(v>0,t['fmt'] if v else 0,v) for t,v in zip(p,w)],k)
    d['product']=allocation.priority([v*t['rate'] for t,v in zip(p,w)],k)
    del d['forecast']
    assert all(abs(math.fsum(prob)-k)<1e-8 and all(0<=q<=1 for q in prob) for prob in d.values())
    return a
def forecasts(cases,rows,items):
    dev=training()
    by=groups(cases); form=styles(cases)
    strata={'ALL':list(cases)}
    strata.update({'project/'+p:es for p,es in by.items()})
    strata.update({'style/'+s:[e for e in cases if form[e]==s] for s in sorted(set(form.values()))})
    out=defaultdict(dict)
    for ed in EDITORS:
        slots=get_slots(rows,items,ed,dev)
        for name,es in strata.items():
            known,p=pool(slots,es)
            out[name][ed]=dict(events=es,known=known,pool=p,plans={str(b):plan(p,b,dev['base']) for b in BUDGETS})
    return dict(training=dev,by_group=dict(out),editing=h(read('edit.freeze.json')),responses=h(read('edit.replies.json')))
def confirm(cases,rows,items):
    f=read('prediction.freeze.json')
    assert f['binding']==forecasts(cases,rows,items)
    assert max(t['received_utc'] for r in read('edit.replies.json') for t in r['attempts'])<=f['utc']
    return f['binding']
def seal():
    cases,rows,items,stats=edits()
    lock=frozen('prediction.freeze.json',forecasts(cases,rows,items))
    out=confirm(cases,rows,items)
    print('Predictions',lock['utc'],h(lock),stats,len(cases),len(groups(cases)),len(items),Counter(t['status'] for t in rows))
    for ed,v in out['by_group']['ALL'].items():
        p=v['plans']['20']
        print(ed,len(v['pool']),p['checks'],p['low'],p['high'],p['estimates'])
if __name__=='__main__':seal()
