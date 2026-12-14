"""Reopen shared grades jointly in the 20% primary policy contrast."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from results import *
def exposure(by,lab):
    effects=defaultdict(list)
    per_editor={}
    for ed,v in by.items():
        p=v['plans']['20']['probabilities']
        per_editor[ed]=dict()
        for x,w,q in zip(v['pool'],p['weight'],p['nonzero'],strict=True):
            if lab[x['key']]=='unknown':continue
            a=(w-q)*abs(x['coef'])
            per_editor[ed][x['key']]=a
            effects[x['key']].append(a/len(by))
    effect={k:math.fsum(a) for k,a in effects.items()}
    total=math.fsum(effect.values())
    def worst(effects):
        pos=sorted((x for x in effects.values() if x>0),reverse=True)
        neg=sorted(x for x in effects.values() if x<0)
        total=math.fsum(effects.values())
        def residual(k):return [total-math.fsum(pos[:k]),total-math.fsum(neg[:k])]
        erase=next((i for i in range(len(pos)+1) if total-math.fsum(pos[:i])<=1e-9),None)
        return dict(contrast=total,minimum_to_erase=erase,largest_positive=pos[:5],
                    bands={str(i):residual(i) for i in (1,2,5,10,20)})
    return dict(combined=worst(effect),editors={k:worst(v) for k,v in per_editor.items()},effects=effect)
def run():
    for old in (True,False):
        if not old and not (ROOT/'results/ledger.json').exists():continue
        if old:
            lab={k:r['grades']['agreement'] for k,r in read('prior/ledger.json').items() if r['kind']=='editor'}
            by=read(V/'forecast.freeze.json')['predictions']['forecasts']['correction']['ALL']
            expected=read('prior/report.json')['agreement']['mean']['extra']
        else:
            lab={k:r['grades']['agreement'] for k,r in read('results/ledger.json')['readings'].items() if r['kind']=='editor'}
            by=read('prediction.freeze.json')['binding']['by_group']['ALL']
            expected=read('results/report.json')['agreement']['groups']['ALL']['curves']['20']['extra']
        out=exposure(by,lab)
        assert abs(out['combined']['contrast']-expected)<1e-9
        save(('prior' if old else 'results')+'/reopen.json',out)
        print('Development' if old else 'Transfer',out['combined'])
if __name__=='__main__':run()
