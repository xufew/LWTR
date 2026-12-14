"""Small deterministic edge cases. No service calls or additional labels."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import json
from fractions import Fraction as F
from itertools import permutations
from collections import Counter
import jobs, audit, timing

def scoring():
    tasks=jobs.make()
    assert Counter((j['family'],j['method'],j['tier']) for j in tasks)==Counter({
        (f,m,t):91 for f in jobs.models for m in ('direct','structured') for t in ('E0','E1')})
    grouped={}
    for j in tasks:
        p=j['packet']
        e0={k:v for k,v in p.items() if k!='background'}
        assert grouped.setdefault(j['uid'],e0)==e0
        assert json.loads(j['messages'][1]['content'])==p
        assert len(p.get('background',[]))==2*int(j['tier']=='E1')
        assert set(e0)=={'original','published','marked_passage','corrected_passages','candidate','obligation'}
        if j['method']!='direct':continue
        model=j['wire']['model']
        res=dict(status='completed',provider_model=model,finish_reason='stop',
                 candidate=json.dumps(dict(repair='pass',joint='pass',rationale='test only')))
        def status(rec):return jobs.scorer.grade(j['variant'],'direct',p,rec,model)['status']
        assert status(res)=='valid'
        assert status(dict(res,provider_model='other'))=='incomplete_or_mismatched'
        assert status(dict(res,candidate='broken'))=='invalid_response'
    p=next(j['packet'] for j in tasks if j['tier']=='E1')
    def field(s):
        return dict(state=s,candidate_paragraph=1,candidate_quote=p['candidate'][0],source_quote=p['background'][0],source_passage=5)
    obj=dict(targets=[dict(index=p['corrected_passages'][0],target=field('affirmed'),old_claim=field('absent'))],
             loss=field('absent'),new_claim=field('absent'))
    def structured(p):
        res=dict(status='completed',finish_reason='stop',provider_model='Qwen3.8-27B',candidate=json.dumps(obj))
        return jobs.scorer.grade('variable_length','structured',p,res,'Qwen3.8-27B')
    assert structured(p)['joint']=='pass'
    assert structured({k:v for k,v in p.items() if k!='background'})['joint']=='unknown'
    assert audit.priority(dict(direct=None,structured='pass',c=1),'abstain')==0
    assert audit.priority(dict(direct='unknown',structured='pass',c=1),'abstain')==1

def tiny():
    info=[(-1,'fail','pass','unknown'),(1,'pass','pass','fail'),(F(1,2),'unknown',None,None),
          (-F(1,2),'pass','fail','fail'),(0,'pass','pass','pass')]
    block=[dict(id=str(i),event='e'+str(int(i>=2)),c=F(c),reference=y,timed=y,direct=a,structured=b,
                seconds=1,direct_s=1,structured_s=1) for i,(c,y,a,b) in enumerate(info)]
    for rule in audit.POLICIES:
        exact=audit.table(block,rule)
        seq=[t for t in permutations(range(5)) if list(t)==sorted(t,key=lambda j:-audit.priority(block[j],rule))]
        for k,r in enumerate(exact):
            v=Counter()
            for order in seq:
                checked=order[:k]
                lo=hi=0
                for i,x in enumerate(block):
                    p=x['reference'] if i in checked else 'unknown'
                    c=x['c']*50
                    lo+=min(0,c) if p=='unknown' else c*(p=='pass')
                    hi+=max(0,c) if p=='unknown' else c*(p=='pass')
                    v['errors']+=int({p,x['direct']}=={'pass','fail'})
                v['winner']+=int(lo>0 or hi<0)
                v['gain']+=150-hi+lo
                for limit in [100,50,25]:v[str(limit)]+=int(hi-lo<=limit)
            assert all(r[key]==F(val,len(seq)) for key,val in v.items())
    both=[dict(x,editor=ed) for ed in ('Qwen','GLM') for x in block]
    m=timing.compute(both)['macro']['policies']
    assert m['weight']['budgets']['time20']['width']['checks']==2
    assert m['weight']['budgets']['time20']['errors']['checks']==0
    assert not m['combined']['budgets']['time100']['width']['feasible']
    assert m['weight']['targets']['sign']['attainable']
    # An endpoint exactly at 0 cannot establish a winner.
    for x in block:x['reference']='unknown'
    assert not audit.stop(audit.table(block,'random'),'winner')['reachable']

if __name__=='__main__':
    scoring()
    tiny()
    print('Passed matrix, parser, exhaustive tie, zero-weight, strict-sign and serial cost checks.')
