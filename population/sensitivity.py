"""Leave-one deletion, opening non-site grades only, and assignment checks."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import population as p
from fractions import Fraction as F
from collections import Counter,defaultdict

def scope(block,fixed):
    def moves(t):
        c=t['c']
        if t['grade']=='unknown' or (fixed and t['site']!='unknown'):return (F(),F())
        a=c if t['grade']=='pass' else F()
        return a-min(0,c),max(0,c)-a
    lo=sum((u['c'] if u['grade']=='pass' else min(u['c'],0) if u['grade']=='unknown' else F()) for u in block)
    hi=sum((u['c'] if u['grade']=='pass' else max(u['c'],0) if u['grade']=='unknown' else F()) for u in block)
    down,up=[sorted((moves(t)[i] for t in block),reverse=True) for i in (0,1)]
    deltas=down if lo>0 else up
    distance=max(lo,-hi,0)
    n=next((i for i in range(len(deltas)+1) if sum(deltas[:i])>=distance),None)
    return dict(bounds=[p.value(100*lo),p.value(100*hi)],min_reopen=n,
        envelope=[[p.value(100*(lo-sum(down[:k]))),p.value(100*(hi+sum(up[:k])))] for k in (1,2,3)])
def raw(rows,editor,grade):
    # Check net multiplicities by counting equivalent grade assignments under each arm.
    s=[r for r in rows if r['editor']==editor]
    denom=len(s)//2
    assert len(s)==354 and sum(r['arm']=='LOCAL' for r in s)==denom
    byuid=defaultdict(Counter)
    labels={}
    for r in s:
        byuid[r['event'],r['id']][r['arm']]+=1
        assert labels.setdefault((r['event'],r['id']),r[grade])==r[grade]
    arms=Counter((r['arm'],r[grade]) for r in s)
    known=arms['DOCUMENT','pass']-arms['LOCAL','pass']
    neg=pos=0
    for k,m in byuid.items():
        if labels[k]=='unknown':
            d=m['DOCUMENT']-m['LOCAL']
            neg+=min(d,0)
            pos+=max(d,0)
    assert pos+neg==arms['DOCUMENT','unknown']-arms['LOCAL','unknown']
    net=(known+neg,known+pos)
    return dict(editor=editor,stage=grade,**{a+'_'+g:arms[a,g] for a in ['LOCAL','DOCUMENT'] for g in ['pass','fail','unknown']},
                fixed=known,lower_extra=neg,upper_extra=pos,lower=net[0],upper=net[1],denominator=denom)
def sensitivity():
    rows=p.inputs()
    omissions=[];opening={};counts=[];effects=[]
    retained={r['id']:r for r in p.csvrows(p.C/'results/labels.csv')}
    extra=p.masked()
    for editor in p.EDITORS:
        block=p.ledger(rows,editor,'full')
        for field in ('site','archived','grade'):
            a=raw(rows,editor,field)
            counts.append(a)
            assert [round(a[x]*100/177,8) for x in ('lower','upper')]==p.stats(block,field)['bounds_pp']
        st=p.stats(block)
        all_open=scope(block,False)
        assert all_open['min_reopen']==st['min_reopen']
        opening[editor]=dict(model_only=scope(block,True),any_grade=all_open)
        for source in sorted({t['event'] for t in block}):
            subset=[(t['event'],t['id'],t['c']*F(59,58),t['grade']) for t in block if t['event']!=source]
            r=p.robust(subset)
            omissions.append(dict(editor=editor,omit=source,lower=r['bounds_pp'][0],upper=r['bounds_pp'][1],sign=r['sign']))
            assert (source in st['single_remove'])==bool(st['sign'] and st['sign']!=r['sign'])
        for uid,grade_type in [('reference','joint'),('timed','joint'),('a','a'),('b','b')]:
            for t in block:
                i=t['id']
                t['variant']=retained[i][uid] if i in retained else extra[i][grade_type] if i in extra else t['site']
            z=p.stats(block,'variant')
            effects.append(dict(editor=editor,reading=uid,lower=z['bounds_pp'][0],upper=z['bounds_pp'][1],
                min_reopen=z['min_reopen'],min_remove=z['min_remove']))
    return opening,counts,effects,omissions
def main():
    opening,counts,effects,omissions=sensitivity()
    p.write_csv('counts.csv',counts)
    p.write_csv('omissions.csv',omissions)
    p.write_csv('read_variants.csv',effects)
    p.put(p.ROOT/'results'/'sensitivity.json',p.enc(opening)+b'\n')
    print(opening)
if __name__=='__main__':main()
