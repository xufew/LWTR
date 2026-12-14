"""Reference and source sensitivity, independent check of weights by grouping pair occurrences."""
from fractions import Fraction as F
from collections import defaultdict
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from itertools import product
from math import ceil
from jobs import save,events,roster
from historical import dump
from audit import table, stop, rounded

def interval(block,k):
    n=len({r['event'] for r in block})
    fixed=sum((r['c'] for r in block if r[k]=='pass'),F(0))
    open_c=[r['c'] for r in block if r[k]=='unknown']
    return [100*(fixed+sum(f(x,0) for x in open_c))/n for f in (min,max)]
def verify_by_enumeration(rows):
    # For each source enumerate all 2^u completions of its open joint statuses.
    by_uid={r['id']:r for r in rows}
    data=defaultdict(list)
    for pos in roster:data[pos['editor'],pos['event']].append(pos)
    output=[]
    for (ed,event),positions in sorted(data.items()):
        uids=set(p['id'] for p in positions)
        row=dict(event=event,editor=ed,pairs=len(positions)//2,texts=len(uids))
        for key in ('reference','timed','a','b'):
            y={i:by_uid[i][key] for i in uids}
            unknown=sorted(i for i in uids if y[i]=='unknown')
            scores=[]
            for values in product(('pass','fail'),repeat=len(unknown)):
                z={**y,**dict(zip(unknown,values))}
                change=sum((1 if p['arm']=='DOCUMENT' else -1)*int(z[p['id']]=='pass') for p in positions)
                scores.append(F(100*change,row['pairs']))
            assert [min(scores),max(scores)]==interval([by_uid[i] for i in uids],key)
            row[key+'_lower']=min(scores)
            row[key+'_upper']=max(scores)
        output.append(rounded(row))
    dump('by_source.csv',output)
def run(rows):
    verify_by_enumeration(rows)
    out=[]; summary={}
    for label in ('reference','timed','a','b'):
        full={}
        for omit in ['none']+sorted(set(events.values())):
            result=dict(reference=label,omitted=omit)
            for ed in ('Qwen','GLM'):
                group=[dict(r,reference=r[label],direct=None,structured=None) for r in rows if r['event']!=omit and r['editor']==ed]
                lo,hi=interval(group,'reference')
                result[ed+'_lower']=lo;result[ed+'_upper']=hi
                result[ed+'_sign']=int(lo>0)-int(hi<0)
                if omit=='none':
                    full[ed]=dict(lower=float(lo),upper=float(hi),methods={})
                    for order in ('random','weight'):
                        curve=table(group,order)
                        assert curve[-1]['lower']==lo and curve[-1]['upper']==hi
                        full[ed]['methods'][order]=dict(gain20=float(curve[ceil(len(group)/5)]['gain']),
                             **{k:rounded(stop(curve,k)) for k in ['winner','100','50','25']})
            out.append(rounded(result))
        summary[label]=full
    dump('leave_one_bounds.csv',out)
    save('results/sensitivity.json',summary)
    return summary
if __name__=='__main__':
    from reference import make_reference
    run(make_reference()[0])
