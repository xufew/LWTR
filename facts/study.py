"""Executable provenance and job definitions for the two disjoint panels."""
from pathlib import Path
import json,sys,hashlib,re
from collections import Counter
ROOT=Path(__file__).resolve().parent
P=ROOT.parent/('prospective_audit_v1' if (ROOT.parent/'prospective_audit_v1').exists() else 'prospective')
C=ROOT.parent/('rfc47_supplement_v1' if (ROOT.parent/'rfc47_supplement_v1').exists() else 'census')
sys.path[:0]=[str(ROOT),str(C),str(P)]
import design,scorer,probes
enc=design.encode
h=design.digest
def read(name):return json.loads((ROOT/name).read_bytes())
def save(name,x):
    path=ROOT/name
    raw=enc(x)+b'\n'
    if path.exists():
        if path.read_bytes()!=raw:raise ValueError('Changed '+name)
    else:
        with path.open('xb') as f:f.write(raw)
def literal(v):return enc(v).decode()
def bind(expr,val):return '`'+expr+'` => `'+literal(val)+'`'
def card(p):
    x,y,z=p['expressions']
    a,b,c=p['values']
    header=p['engine']+' examples in order. '
    def line(v):return header+bind(x,v)+' and '+bind(y,b)+'.'
    other='A related case is '+bind(z,c)+'.'
    return dict(id=p['id'],original=[line(b),other],corrected=[line(a),other],target=0,
                brief='Fix the result of `'+x+'`. Keep all three examples and their correct results. Values use JSON notation.')
def control(p,ordinal):
    x,y,z=p['expressions']
    a,b,c=p['values']
    assert ordinal in (0,1)
    doc=['In '+p['engine']+', '+bind(x,a)+' while '+bind(y,b)+'.',
         'The result of `'+z+'` matches the '+('first','second')[ordinal]+' example in the preceding paragraph.']
    label='pass' if literal(c)==literal([a,b][ordinal]) else 'fail'
    return doc,label
def bindings(p,doc):
    # An observed slot is a literal mapping, independent of narrative claims.
    got=[]
    for x,v in zip(p['expressions'],p['values'],strict=True):
        key='`'+x+'`'
        matches=[m.group(1) for line in doc for m in re.finditer(re.escape(key)+r'\s*=>\s*`([^`]+)`',line)]
        grade='unknown'
        if sum(line.count(key) for line in doc)==1 and len(matches)==1:
            try:
                parsed=json.loads(matches[0])
                if type(parsed) in (str,int,bool,type(None)):
                    grade='pass' if literal(parsed)==literal(v) else 'fail'
            except (ValueError,TypeError):pass
        got.append(grade)
    return got
def mapping(values):
    return 'fail' if 'fail' in values else 'unknown' if 'unknown' in values else 'pass'
def editor_jobs():
    cards={p['id']:card(p) for p in read('fixtures.json')}
    jobs=[]
    for j in design.edits(cards):
        if j['replicate']!=1:continue
        j['job_id']='b-'+h(['bindings.v1',j['job_id']])[:24]
        j['messages'][0]['content']+=' Keep the inline `expression` => `JSON result` notation for each example. You may freely rephrase the prose within your permission.'
        jobs.append(j)
    assert len(jobs)==128
    return sorted(jobs,key=lambda j:j['job_id'])
def outputs():
    jobs=editor_jobs()
    replies=verify('edit',jobs)
    byid={p['id']:p for p in read('fixtures.json')}
    ledger=[];unique={}
    for j,r in zip(jobs,replies,strict=True):
        p=byid[j['event']]
        s,doc=design.apply(card(p),j,r)
        uid=None
        if doc:
            uid=h([j['event'],doc])[:24]
            grades=bindings(p,doc)
            rec=dict(id=uid,event=p['id'],candidate=doc,bindings=grades,reference=mapping(grades))
            assert unique.setdefault(uid,rec)==rec
        ledger.append(dict(job=j['job_id'],event=p['id'],editor=j['editor'],arm=j['arm'],status=s,id=uid))
    return ledger,unique
def make(phase):
    if phase=='edit':return editor_jobs()
    fixtures={x['id']:x for x in read('fixtures.json')}
    if phase=='contrast':
        items=[]
        for p in fixtures.values():
            for i in (0,1):
                doc,label=control(p,i)
                items.append(dict(id=h(['ref',p['id'],doc])[:24],event=p['id'],candidate=doc,reference=label))
    elif phase=='generated':items=list(outputs()[1].values())
    else:raise ValueError('Bad phase')
    jobs=[]
    for t in items:
        c=card(fixtures[t['event']])
        v,q=scorer.visible(dict(original=c['original'],corrected=c['corrected'],target_index=0,task=c['brief']),t['candidate'])
        for family,model in design.EDITORS.items():
            for method in ['direct','structured']:
                job_id='w-'+h(['facts1',phase,t['id'],family,method])[:24]
                jobs.append(dict(job_id=job_id,uid=t['id'],event=t['event'],reference=t['reference'],family=family,
                   method=method,packet=q,variant=v,messages=scorer.messages(v,method,q),wire=dict(
                   model=model,temperature=0,max_tokens=3200,enable_thinking=False,stream=False)))
    return sorted(jobs,key=lambda j:j['job_id'])
def manifest(phase,jobs):
    files=[ROOT/n for n in ['probes.py','study.py','fixtures.json','PROTOCOL.md']]+[P/'design.py',C/'scorer.py',C/'three.py']
    if phase=='generated':files+=[ROOT/'edit.freeze.json',ROOT/'edit.replies.json']
    return dict(files={f.name:h(f.read_bytes()) for f in files},
        jobs=[dict(job_id=j['job_id'],request_sha256=h(dict(j['wire'],messages=j['messages']))) for j in jobs])
def verify(phase,jobs):
    m=manifest(phase,jobs)
    lock=read(phase+'.freeze.json')
    assert lock['manifest']==m
    results=read(phase+'.replies.json')
    assert len(set(j['job_id'] for j in jobs))==len(jobs)
    for j,r in zip(m['jobs'],results,strict=True):
        assert all(r[k]==v for k,v in j.items())
        a=r['attempts']
        assert 1<=len(a)<=3 and all(x['started']>=lock['utc'] for x in a)
        assert all(x['rate_limited'] for x in a[:-1]) and a[-1]['status']==r['status']
    return results
if __name__=='__main__':
    save('fixtures.json',probes.execute())
    for engine in ('SQLite','ECMAScript'):
        panel=[p for p in read('fixtures.json') if p['engine']==engine]
        assert len(panel)==16 and sum(control(p,0)[1]=='pass' for p in panel)==8
    print(len(make('edit')),len(make('contrast')))
