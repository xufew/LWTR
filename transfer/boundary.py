"""Supplementary, fixed after the development error and before transfer.
If a span starts or ends inside a quoted token, or competes with a direct
literal binding, withhold the target. Never turn unknown into a verdict.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from results import *
from review import summary

def guarded(r,record):
    a=record['extracted'].get('GLM')
    doc=record['text']
    if a is None or a!=record['extracted'].get('Qwen'):
        return record['grades']['agreement']
    s=doc[0]
    key=binding(r['item'],s)
    # Consider both kinds of delimiters, including nested JSON in code spans.
    quoted=[m.span(1) for pat in (r'"([^"\n]+)"',r'\x60([^\x60\n]+)\x60') for m in re.finditer(pat,s)]
    def complete(i,j):
        inside=[(x,y) for x,y in quoted if x<=i and j<=y]
        return not inside or (i,j) in inside
    ok=any(complete(*m.span()) for m in re.finditer(r'(?<!\w)'+re.escape(a)+r'(?!\w)',s))
    if (key is not None and key!=a) or not ok:return 'unknown'
    return record['grades']['agreement']
def compare(cases,items,pred):
    actual={}; ctrl=[]; changes=[]
    for k,r in items.items():
        verdict=guarded(cases[r['source']],r)
        if verdict!=r['grades']['agreement']:
            assert verdict=='unknown'
            changes.append(k)
        if r['kind']=='editor':actual[k]=verdict
        else:ctrl.append(dict(r,grades={'guarded':verdict}))
    audit={}
    for ed,v in pred.items():
        p=v['plans']['20']
        g={name:gain(v['pool'],q,actual) for name,q in p['probabilities'].items()}
        g['extra']=g['weight']-g['nonzero']
        audit[ed]=dict(gains=g,checks=p['checks'],bounds=intervals(v['pool'],v['known'],actual))
    return dict(controls=summary(ctrl,'guarded'),changes=sorted(changes),editor=Counter(actual.values()),audit=audit,
                mean=arithmetic([v['gains'] for v in audit.values()]))
def development():
    a=compare(evidence_old(),read('prior/ledger.json'),read(V/'forecast.freeze.json')['predictions']['forecasts']['correction']['ALL'])
    assert 'd9bbe9a556b78be4f8509040' in a['changes']
    save('prior/boundary.json',a)
    print('Development',len(a['changes']),a['editor'],a['controls'])
def transfer():
    a=compare(load_cases(),read('results/ledger.json')['readings'],read('prediction.freeze.json')['binding']['by_group']['ALL'])
    save('results/boundary.json',a)
    print('Transfer',len(a['changes']),a['editor'],a['controls'])
if __name__=='__main__':
    development()
    if (ROOT/'results/ledger.json').exists():transfer()
