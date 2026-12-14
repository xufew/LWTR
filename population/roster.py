"""Reconstruct the masked population extension from prior releases."""
import csv, hashlib, json, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def sibling(name, public):
    f=ROOT.parent/name
    return f if f.is_dir() else ROOT.parent/public
P=sibling('prospective_audit_v1','prospective')
C=sibling('rfc47_supplement_v1','census')
def enc(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(v):
    return hashlib.sha256(v if isinstance(v,bytes) else enc(v)).hexdigest()
def lines(path):
    return [json.loads(x) for x in path.read_bytes().splitlines()]
def csvrows(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def data(path):
    return json.loads(path.read_bytes())
def put(path,body):
    if path.exists():
        if path.read_bytes()!=body: raise ValueError('Changed '+path.name)
    else:
        path.parent.mkdir(exist_ok=True,parents=True)
        with path.open('xb') as f:f.write(body)
def packets():
    selection=data(P/'selection.json')
    cards={c['id']:c for c in lines(P/'intake/cards.jsonl')}
    seen={r['id'] for r in csvrows(C/'results/labels.csv')}
    rows=[r for r in selection['rows'] if r['scope']=='local']
    assert len(rows)==708 and len({r['event'] for r in rows})==59
    counts=Counter()
    for r in rows:
        if r['site']=='unknown':
            counts[r['editor'],r['event'],r['id']]+=1 if r['arm']=='DOCUMENT' else -1
    sys.path.insert(0,str(P))
    import design
    out={}
    for (editor,event,uid),n in counts.items():
        if not n or uid in seen:continue
        c=cards[event]
        doc=selection['documents'][uid]
        assert digest(['text',event,doc])[:24]==uid and design.site_grade(c,doc)=='unknown'
        out[uid]=dict(id=uid,original=c['original'],published=c['corrected'],marked_passage=c['target']+1,
                      obligation=design.task(c),candidate=doc)
    assert len(counts)==174 and len(out)==79
    return out
def freeze(create=False):
    out=packets()
    files={'selection':P/'selection.json','cards':P/'intake/cards.jsonl','labels':C/'results/labels.csv',
           'reading':P/'READING.md','design':P/'design.py','roster':Path(__file__),'protocol':ROOT/'PROTOCOL.md'}
    stamps={k:digest(f.read_bytes()) for k,f in files.items()}
    for letter in 'AB':
        ids=sorted(out,key=lambda uid:digest(['population-1',letter,uid]))
        buf=b''.join(enc(out[uid])+b'\n' for uid in ids)
        stamps[letter]=digest(buf)
        if create:
            put(ROOT/'blind'/(letter+'.jsonl'),buf)
        assert (ROOT/'blind'/(letter+'.jsonl')).read_bytes()==buf
    lock=ROOT/'read.freeze.json'
    if create and not lock.exists():
        put(lock,enc(dict(utc=datetime.now(timezone.utc).isoformat(),hashes=stamps))+b'\n')
    assert data(lock)['hashes']==stamps
    return out
if __name__=='__main__':print('packets',len(freeze(sys.argv[1:]==['freeze'])))
