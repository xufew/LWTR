"""Replay the development and prospective analyses using stored responses."""
from pathlib import Path
import sys
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parent))
from results import *
import review,boundary,robust,tables

def independently_count(data,report):
    # Do not use the policy planner, its pool, intervals() or fractional tie code.
    slots=data['slots']; items=data['readings']
    for ed in EDITORS:
        assigned=[s for s in slots if s['editor']==ed]
        assert Counter(s['arm'] for s in assigned)=={a:len(assigned)//2 for a in ('LOCAL','DOCUMENT')}
        den=len(assigned)//2
        known=0
        diff=Counter()
        for s in assigned:
            a=1 if s['arm']=='DOCUMENT' else -1
            if s['site']=='pass':known+=a
            elif s['site']=='unknown':
                k=s['id']
                assert items[k]['source']==s['event']
                diff[k]+=a
        def check_bounds(values,printed):
            fixed=known+sum(d for k,d in diff.items() if values[k]=='pass')
            rem=[d for k,d in diff.items() if values[k]=='unknown']
            limits=[fixed+sum(x for x in rem if x<0),fixed+sum(x for x in rem if x>0)]
            assert all(abs(100*a/den-b)<1e-8 for a,b in zip(limits,printed,strict=True))
        for m in METHODS:
            labels={k:items[k]['grades'][m] for k in diff}
            rep=report[m]['groups']['ALL']['editors'][ed]
            check_bounds(dict.fromkeys(diff,'unknown'),rep['before'])
            check_bounds(labels,rep['after'])
            assert rep['pool']==len(diff)
            positive=sorted([abs(v) for v in diff.values() if v],reverse=True)
            settled=[abs(v) for k,v in diff.items() if v and labels[k]!='unknown']
            for b in BUDGETS:
                k=math.ceil(Fraction(len(diff)*b,100))
                def lottery(n):return Fraction(min(k,n),n) if n else Fraction(0)
                # The last funded magnitude determines the tie probability.
                cutoff=positive[k-1] if k and len(positive)>=k else 0
                fixed=sum(v>cutoff for v in positive)
                fringe=Fraction(k-fixed,positive.count(cutoff)) if cutoff else Fraction(0)
                marg=sum(v*(1 if v>cutoff else fringe if v==cutoff else 0) for v in settled)
                gains=dict(random=sum(settled)*lottery(len(diff)),nonzero=sum(settled)*lottery(len(positive)),
                           weight=marg,oracle=sum(sorted(settled,reverse=True)[:k]))
                curve=rep['curves'][str(b)]
                assert all(abs(float(100*x/den)-curve[s])<1e-8 for s,x in gains.items())
    print('Assignment counts, both endpoints, two lotteries, weight priority and the oracle agree for every budget.')
def run():
    assert read('plan.freeze.json')['binding']==fp(['TRANSFER.md','RECHECK.md','common.py'])
    review.prior_results()
    boundary.development()
    report=evaluate()
    independently_count(read('results/ledger.json'),report)
    boundary.transfer()
    robust.run()
    tables.tables()
    print('Offline replay passed.')
if __name__=='__main__':run()
