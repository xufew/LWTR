"""Exploratory check prompted by asymmetric compliance during collection.

Retain a matched pair only when both patches are delivered. This targets
a different set of slots, with post-assignment selection. Recompute the
denominator and 20% budgets. The original assignment analysis is primary.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from results import *
def run():
    files=read('results/ledger.json')
    raw=files['slots']
    items={k:v for k,v in files['readings'].items() if v['kind']=='editor'}
    batch=defaultdict(list)
    for r in raw:batch[r['editor'],r['event'],r['replicate']].append(r)
    assert all(len(row)==2 and {r['arm'] for r in row}=={'LOCAL','DOCUMENT'} for row in batch.values())
    dev=training()
    z={}
    for m in METHODS:
        grade={k:v['grades'][m] for k,v in items.items()}
        a={}
        for ed in EDITORS:
            rows=[s for k,pair in batch.items() if k[0]==ed and all(t['status']=='delivered' for t in pair) for s in pair]
            n=len(rows)//2
            slots=get_slots(rows,items,ed,dev)
            known=100*sum(x[0] for x in slots.values())/n
            p=[dict(x,coef=100*x['d']/n,event=e) for e,(_,texts) in slots.items() for x in texts]
            v=plan(p,20,dev['base'])
            g={name:gain(p,q,grade) for name,q in v['probabilities'].items()}
            a[ed]=dict(matches=n,events=len(slots),pool=len(p),checks=v['checks'],bounds=intervals(p,known,grade),
                       extra=g['weight']-g['nonzero'],gains=g)
        z[m]=dict(editors=a,extra=mean(x['extra'] for x in a.values()))
    save('results/paired.json',z)
    print('Exploratory paired delivery',z['agreement']['extra'],[(ed,t['matches'],t['bounds']) for ed,t in z['agreement']['editors'].items()])
if __name__=='__main__':run()
