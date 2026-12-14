"""After reading the new outcomes, audit every literal mismatch and withhold all.
The mapping is descriptive. It never upgrades a response or changes the reference.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from results import *
def run():
    records=read('results/ledger.json')['readings']
    cases=load_cases()
    labels={k:r['grades']['agreement'] for k,r in records.items() if r['kind']=='editor'}
    kinds={('1','one'):'number word',('0','zero'):'number word',('60','60 seconds'):'unit',
           ('0','"0"'):'quotes',('error','an error'):'article',('symbol','memory_usage'):'identifier',
           ('yes','Yes'):'case',('209,715,200','209715200'):'grouping'}
    audit={}
    for k,y in labels.items():
        if y!='fail':continue
        r=records[k]
        e=r['source']
        t=cases[e]
        x=r['extracted']['Qwen']
        assert r['extracted']['GLM']==x and binding('file','\n'.join(r['text']))==t['path']
        assert x not in (None,t['wrong'],t['truth'])
        audit[k]=dict(source=e,check=t['item'],expected=t['truth'],old=t['wrong'],span=x,
                  category=kinds[t['truth'],x],passage=r['text'][0])
    original=read('prediction.freeze.json')['binding']['by_group']['ALL']
    out={}
    for name,grade in [('reopen','unknown'),('credit','pass')]:
        new={k:(grade if k in audit else y) for k,y in labels.items()}
        results={}
        for ed,p in original.items():
            q=p['plans']['20']['probabilities']
            g={s:gain(p['pool'],v,new) for s,v in q.items()}
            results[ed]=dict(bounds=intervals(p['pool'],p['known'],new),extra=g['weight']-g['nonzero'])
        out[name]=dict(editors=results,extra=mean(v['extra'] for v in results.values()))
    assert len(audit)==17
    out['categories']=Counter(t['category'] for t in audit.values())
    print(out)
    save('results/mismatch.json',dict(out,records=audit))
if __name__=='__main__':run()
