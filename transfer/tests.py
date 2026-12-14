"""Small tests for editing, claim extraction and exact audit expectations."""
import sys,itertools,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from results import *
def test_edits():
    c=dict(project='Pkg',item='What is the default for opt?',wrong='42',truth='24',path='ref.md',anchor='opt')
    cases={'a':c,'b':dict(c,item='For opt2?',anchor='opt2')}
    jobs=edit_jobs(cases)
    assert len(jobs)==20
    def response(j):
        return dict(candidate=quote({str(i):dict(P1=card(cases[e])['corrected'][0]) for i,e in enumerate(j['events'])}),
                    provider_model=j['wire']['model'],status='completed',finish_reason='stop')
    replies=list(map(response,jobs))
    rows,items=assemble(cases,jobs,replies)
    assert len(rows)==40 and not items and all(r['site']=='pass' for r in rows)
    j=next(j for j in jobs if j['arm']=='LOCAL')
    r=response(j)
    assert apply_one(card(c),j,r,{'P2':'other'})==('permission',None)
    assert apply_one(card(c),j,r,None)==('invalid',None)
    assert not unpack(j,dict(r,candidate='{"0":{},"0":{}}'))
    assert not unpack(j,dict(r,candidate='[]'))
    replies[0]=dict(replies[0],candidate='{"0":{}}')
    rows,items=assemble(cases,jobs,replies)
    assert sum(t['site']=='fail' for t in rows)==2
    assert not unpack(j,dict(r,candidate=T*3+r['candidate']))
    assert unpack(j,dict(r,candidate=T*3+'json'+r['candidate']+T*3))
    assert apply_one(card(c),j,r,{'P1':chr(0xd800)})==('invalid',None)
    doc=['For opt use 24.',card(c)['original'][1]]
    assert judged(c,doc,dict(GLM='24',Qwen='42'))['agreement']=='unknown'
    assert judged(c,doc,dict(GLM='42',Qwen='42'))['agreement']=='fail'
    assert judged(c,doc,dict(GLM='24',Qwen='24'))['agreement']=='pass'
    assert judged(c,doc,{})['literal']=='unknown'
    assert judged(c,card(c)['corrected'],{})['frozen']=='pass'
    assert judged(c,card(c)['original'],{})['frozen']=='fail'
    items=controls(cases)
    assert len(items)==22
    jobs=batches(cases,items,'extract')
    assert all(len(j['keys'])==2 for j in jobs)
    replies=[dict(provider_model=j['wire']['model'],status='completed',finish_reason='stop',candidate='{"0":"2","1":null}') for j in jobs]
    spans,invalid=decode(jobs,replies,items)
    assert len(spans)==22 and all(all(v is None for v in r.values()) for r in spans.values())
    assert sum(invalid.values())==22
def test_policy():
    for d in [[],[0],[0,0,0],[2,-2,0],[5,-4,1,2,-1,0],[1,1,3,-2,0,2,1]]:
        p=[dict(event=i//3,key=str(i),coef=a*20/3,rate=(i%3+1)/4,fmt=i%2,d=a) for i,a in enumerate(d)]
        base=.55
        for b in BUDGETS:
            v=plan(p,b,base)
            k=math.ceil(len(p)*b/100)
            assert v['checks']==k
            for name,q in v['probabilities'].items():
                assert abs(sum(q)-k)<1e-10
                if name!='random' and k<=sum(bool(x) for x in d):
                    assert all(not y or a for a,y in zip(d,q))
            gaps=[]
            for bits in itertools.product([False,True],repeat=len(p)):
                labels={str(i):'pass' if on else 'unknown' for i,on in enumerate(bits)}
                dif=gain(p,v['probabilities']['weight'],labels)-gain(p,v['probabilities']['nonzero'],labels)
                gaps.append(dif)
                expected=max(sum(abs(r['coef']) for r in S if labels[r['key']]!='unknown') for S in itertools.combinations(p,k))
                oracle=allocation.priority([abs(a)*on for a,on in zip(d,bits)],k)
                assert abs(gain(p,oracle,labels)-expected)<1e-8
                if b==20:
                    slots={j:(0,[r for r in p if r['event']==j]) for j in range(3)}
                    assert abs(gap(histograms(slots,labels),[0,1,2])-dif)<1e-8
            assert abs(min(gaps)-v['low'])<1e-8 and abs(max(gaps)-v['high'])<1e-8
    assert allocation.rounds([0,0,1,2],[1,2,3,0],1)==[.25,.25,.5,0.]
    assert allocation.rounds([0,0,1,2],[1,2,3,0],2)==[.5,.5,1.,0.]
    assert allocation.rounds([0,0,1,2],[1,2,3,0],3)==[1.,1.,1.,0.]
if __name__=='__main__':
    test_edits()
    test_policy()
    print('Editing, extraction, trap controls, histograms and exact probability tests passed.')
