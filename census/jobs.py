"""Offline job matrix and bindings for the supplementary census."""
from pathlib import Path
from hashlib import sha256
import csv, json, itertools, sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import scorer
def enc(o):
    return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def h(x):return sha256(x if isinstance(x,bytes) else enc(x)).hexdigest()
def read(path):return json.loads((ROOT/path).read_bytes())
def lines(path):return [json.loads(x) for x in (ROOT/path).read_bytes().splitlines()]
def check(lock):
    for f,key in read(lock)['files'].items():
        if h((ROOT/f).read_bytes())!=key:raise ValueError('Input drift '+f)
def save(path,value):
    p=ROOT/path
    b=enc(value)+b'\n'
    if p.exists():
        if b!=p.read_bytes():raise ValueError('Changed record '+str(path))
    else:
        with p.open('xb') as f:f.write(b)
with (ROOT/'rfc47_pairs.csv').open(newline='') as f: roster=list(csv.DictReader(f))
events={r['id']:r['event'] for r in roster}
edits={r['id']:r['editor'] for r in roster}
models={'GLM':'glm-5.2','Qwen':'Qwen3.8-27B'}
def make():
    check('read.freeze.json')
    context=read('context.json')
    assert len(roster)==94 and len(events)==91 and set(events.values())==set(context) and len(context)==24
    docs=lines('blind/all91_E0.jsonl')
    assert len(docs)==91 and set(events)=={p['id'] for p in docs}
    jobs=[]
    for p in sorted(docs,key=lambda x:h(['blocks-v1',x['id']])):
        uid=p['id']; block=[]
        c=dict(original=p['original'],corrected=p['published'],target_index=p['marked_passage']-1,task=p['obligation'])
        for family,arm,tier in itertools.product(models,['direct','structured'],['E0','E1']):
            variant,packet=scorer.visible(c,p['candidate'])
            assert variant=='variable_length' and len(packet['original'])==2
            if tier=='E1':
                packet['background']=context[events[uid]]['extra']
                assert len(packet['background'])==2
            msg=scorer.messages(variant,arm,packet)
            if tier=='E1':
                msg[0]['content']+='\nTwo additional RFC paragraphs appear in background, one before and one after the target. Use these as context only. They are outside the excerpt and need not be preserved. They follow the full corrected document in the source numbering (5 and 6). The published correction takes precedence.'
            jid='s-'+h(['rfc47-1',uid,arm,tier,family])[:24]
            block.append(dict(job_id=jid,uid=uid,family=family,method=arm,tier=tier,variant=variant,packet=packet,messages=msg,
                    wire=dict(model=models[family],temperature=0,max_tokens=3200,enable_thinking=False,stream=False)))
        jobs.extend(sorted(block,key=lambda j:j['job_id']))
    assert len(set(j['job_id'] for j in jobs))==len(jobs)==728
    return jobs
def manifest(jobs):
    return dict(files={p:h((ROOT/p).read_bytes()) for p in ('read.freeze.json','context.json','context.py','jobs.py','scorer.py','three.py')},
        jobs=[dict(job_id=j['job_id'],request_sha256=h(dict(j['wire'],messages=j['messages']))) for j in jobs])
def verify(jobs):
    m=manifest(jobs); lock=read('judge.freeze.json')
    assert all(lock[k]==v for k,v in m.items())
    replies=read('replies.json')
    for j,r,q in zip(jobs,replies,m['jobs'],strict=True):
        assert all(r[k]==v for k,v in q.items())
        a=r['attempts']
        assert 1<=len(a)<=3 and all(x['started']>=lock['utc'] and x['seconds']>=0 for x in a)
        assert all(x['rate_limited'] for x in a[:-1]) and a[-1]['status']==r['status']
    return replies
