"""Trace masked judgments to candidate quotations and open all disputes."""
from pathlib import Path
from collections import Counter
from datetime import datetime
from statistics import median
from math import ceil
import sys, json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from jobs import ROOT,h,check,read,lines,save,events,edits
import historical as hist

AXES=('repair','joint')
def seconds(start,finish):
    return (datetime.fromisoformat(finish)-datetime.fromisoformat(start)).total_seconds()
def grades(rec):
    assert all(rec[k] in ('pass','fail','unknown') for k in AXES)
    assert rec['repair']!='fail' or rec['joint']=='fail'
    assert rec['joint']!='pass' or rec['repair']=='pass'
    return {k:rec[k] for k in AXES}
def validate(p,r):
    assert r['id']==p['id'] and len(r['reason'].strip())>=10 and r['evidence'].strip()
    assert any(r['evidence'] in t for t in p['candidate'])
    return grades(r)
def agree(a,b):
    return grades({k:a[k] if a[k]==b[k] else 'unknown' for k in AXES})
def summary(values):
    return dict(n=len(values),sum_s=round(sum(values),6),median_s=round(median(values),6),
                p95_s=sorted(values)[ceil(.95*len(values))-1])
def session(letter):
    packets=lines('blind/'+letter+'.jsonl')
    ordered=sorted(hist.packets,key=lambda uid:h(('new1214'+letter+uid).encode()))
    assert packets==[hist.packets[uid] for uid in ordered]
    log=lines('readings/'+letter+'.jsonl')
    assert len(log)==2*len(packets)
    latest=read('read.freeze.json')['utc']
    out={}
    for p,a,b in zip(packets,log[::2],log[1::2],strict=True):
        assert a['kind']=='start' and b['kind']=='done' and a['id']==b['id']==p['id']
        assert latest<=a['utc']<b['utc']
        latest=b['utc']
        out[p['id']]=dict(**validate(p,b['answer']),seconds=seconds(a['utc'],b['utc']))
    return out,log[0]['utc'],latest
def make_reference():
    check('read.freeze.json')
    A,a0,a1=session('A'); B,b0,b1=session('B')
    old=[{r['id']:validate(hist.packets[r['id']],r) for r in hist.rows(hist.r,f'readings/{s}.jsonl')} for s in 'AB']
    assert set(old[0])==set(old[1])==set(hist.ref)
    coeff={}
    for ed in ('Qwen','GLM'):
        n,c=hist.coefs([x for x in hist.assignments if x['editor']==ed])
        assert n==13 and not (set(c)&set(coeff))
        coeff.update(c)
    rows=[]
    for uid in sorted(events):
        t=agree(A[uid],B[uid]); prior=uid in hist.ref
        y=agree(old[0][uid],old[1][uid]) if prior else t
        if prior:assert hist.ref[uid]['reference']==y['joint']
        rows.append(dict(id=uid,editor=edits[uid],event=events[uid],c=coeff[uid],archived=prior,
                         reference=y['joint'],reference_repair=y['repair'],timed=t['joint'],timed_repair=t['repair'],
                         a=A[uid]['joint'],b=B[uid]['joint'],a_s=A[uid]['seconds'],b_s=B[uid]['seconds'],
                         seconds=round(A[uid]['seconds']+B[uid]['seconds'],6)))
    assert len(rows)==len(coeff)==91
    hist.dump('labels.csv',rows)
    metrics={'elapsed_both_s':seconds(min(a0,b0),max(a1,b1)),'serial_both':summary([r['seconds'] for r in rows]),
             'sessions':{a:summary([x['seconds'] for x in batch.values()]) for a,batch in zip('AB',(A,B))}}
    for key,sub in [('all',rows),('old',[r for r in rows if r['archived']]),('new',[r for r in rows if not r['archived']]),
                    *[(ed,[r for r in rows if r['editor']==ed]) for ed in ('Qwen','GLM')]]:
        metrics[key]=dict(n=len(sub),counts={k:Counter(r[k] for r in sub) for k in ('reference','timed','reference_repair','timed_repair','a','b')},
             weights=Counter(str(abs(r['c'])) for r in sub),fresh_pair=Counter(r['a']+' to '+r['b'] for r in sub),
             repeat=Counter(r['reference']+' to '+r['timed'] for r in sub),
             timing=summary([r['seconds'] for r in sub]))
    save('results/reference.json',metrics)
    return rows,metrics
if __name__=='__main__':print(json.dumps(make_reference()[1],indent=2))
