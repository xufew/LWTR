"""Complete both E0 GLM screens without repeating a previous item."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from roster import *
sys.path.insert(0,str(C))
import scorer
def build():
    freeze()
    d=data(P/'selection.json')
    old={r['id'] for r in csvrows(C/'results/labels.csv')}
    cards={c['id']:c for c in lines(P/'intake/cards.jsonl')}
    left={r['id']:r['event'] for r in d['rows'] if r['scope']=='local' and r['site']=='unknown' and r['id'] not in old}
    assert len(left)==82
    import design
    jobs=[]
    for uid,event in left.items():
        c=cards[event]
        variant,packet=scorer.visible(dict(original=c['original'],corrected=c['corrected'],target_index=c['target'],task=design.task(c)),d['documents'][uid])
        for method in ('direct','structured'):
            jobs.append(dict(job_id='u-'+digest(['population1',uid,method])[:24],uid=uid,method=method,packet=packet,variant=variant,
               messages=scorer.messages(variant,method,packet),wire=dict(model='glm-5.2',temperature=0,max_tokens=3200,enable_thinking=False,stream=False)))
    return sorted(jobs,key=lambda j:j['job_id'])
def manifest(jobs):
    return dict(files=[digest(x.read_bytes()) for x in [ROOT/'read.freeze.json',ROOT/'screens.py',C/'scorer.py',C/'three.py']],
                jobs=[dict(job_id=j['job_id'],request_sha256=digest(dict(j['wire'],messages=j['messages']))) for j in jobs])
def verify():
    jobs=build()
    m=manifest(jobs)
    lock=data(ROOT/'screens.freeze.json')
    assert m==lock['manifest']
    out={(r['id'],r['method']):r for r in csvrows(C/'results/predictions.csv') if r['family']=='GLM' and r['tier']=='E0'}
    assert len(out)==182
    for j,a,r in zip(jobs,m['jobs'],data(ROOT/'replies.json'),strict=True):
        assert all(r[k]==v for k,v in a.items())
        assert 1<=len(r['attempts'])<=3 and all(x['started']>=lock['utc'] for x in r['attempts'])
        assert all(x['rate_limited'] for x in r['attempts'][:-1]) and r['status']==r['attempts'][-1]['status']
        out[j['uid'],j['method']]=scorer.grade(j['variant'],j['method'],j['packet'],r,j['wire']['model'])
    assert len(out)==346
    return out
if __name__=='__main__':print(Counter((k[1],v['status']) for k,v in verify().items()))
