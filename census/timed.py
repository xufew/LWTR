"""One blinded item at a time. Record all elapsed wall time between display and valid submission."""
from pathlib import Path
import json, time, os, sys
from datetime import datetime,timezone
here=Path(__file__).resolve().parent
items=[json.loads(x) for x in (here/'queue.jsonl').read_bytes().splitlines()]
log=here/'log.jsonl'
events=[json.loads(x) for x in log.read_bytes().splitlines()] if log.exists() else []
def record(kind, **data):
    entry=dict(kind=kind,utc=datetime.now(timezone.utc).isoformat(),**data)
    with log.open('a') as fp:
        fp.write(json.dumps(entry,ensure_ascii=False)+'\n')
        fp.flush()
        os.fsync(fp.fileno())
    return entry
i=sum(e['kind']=='done' for e in events)
if i>=len(items):
    print("Finished",i)
    sys.exit()
p=items[i]
active=events and events[-1]['kind']=='start'
if len(sys.argv)>1:
    assert active and events[-1]['id']==p['id']
    obj=json.load(sys.stdin)
    assert p['id']==obj['id']
    assert obj['repair'] in ('pass','fail','unknown') and obj['joint'] in ('pass','fail','unknown')
    assert obj['repair']!='fail' or obj['joint']=='fail'
    assert obj['joint']!='pass' or obj['repair']=='pass'
    assert obj['evidence'].strip() and any(obj['evidence'] in text for text in p['candidate']), 'quote mismatch'
    assert len(obj['reason'].strip())>=10
    record('done',id=p['id'],answer=obj)
    i+=1
    active=False
if i==len(items):
    print('Finished',i)
else:
    if not active:record('start',id=items[i]['id'])
    print(i+1,'/',len(items),json.dumps(items[i],ensure_ascii=False))
