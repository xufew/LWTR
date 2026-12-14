"""Post hoc parser for a single controlled relation. Inputs are the visible passages."""
from pathlib import Path
from collections import Counter
import json, re, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import study as s

BIND=r'`([^`]+)` => `([^`]+)`'
SOURCE=re.compile(r'(SQLite|ECMAScript) examples in order\. '+BIND+' and '+BIND+r'\.')
OTHER=re.compile(r'A related case is '+BIND+r'\.')
LEFT=re.compile(r'In (SQLite|ECMAScript), '+BIND+' while '+BIND+r'\.')
RIGHT=re.compile(r'The result of `([^`]+)` matches the (first|second) example in the preceding paragraph\.')

def resolve(published,candidate):
    """No model access, runtime, expected label, pair metadata or lookup table."""
    if len(published)!=2 or len(candidate)!=2:return 'unknown'
    a,b=SOURCE.fullmatch(published[0]),OTHER.fullmatch(published[1])
    x,y=LEFT.fullmatch(candidate[0]),RIGHT.fullmatch(candidate[1])
    if not all((a,b,x,y)):return 'unknown'
    if (x.groups()!=a.groups() or y[1]!=b[1] or len({x[2],x[4],y[1]})!=3):return 'unknown'
    try:
        values=[json.loads(z) for z in (a[3],a[5],b[2])]
        if any(type(z) not in (str,int,bool,type(None)) for z in values):return 'unknown'
        first,second,third=map(s.literal,values)
    except ValueError:return 'unknown'
    if first==second or third not in (first,second):return 'unknown'
    predicted=first if y[2]=='first' else second
    return 'pass' if third==predicted else 'fail'

def main():
    jobs=s.make('contrast')
    replies=s.verify('contrast',jobs)
    cells={}
    items={}
    statuses=Counter()
    for j,r in zip(jobs,replies,strict=True):
        uid=j['uid']
        packet=j['packet']
        answer=resolve(packet['published'],packet['candidate'])
        assert items.setdefault(uid,answer)==answer
        # Extra words cannot be ignored by the narrow grammar.
        assert resolve(packet['published'],packet['candidate']+['extra'])=='unknown'
        assert resolve(packet['published'],[packet['candidate'][0],packet['candidate'][1]+' extra.'])=='unknown'
        g=s.scorer.grade(j['variant'],j['method'],packet,r,j['wire']['model'])
        tag=g['joint'] if g['status']=='valid' else 'invalid'
        statuses[g['status']]+=1
        c=cells.setdefault(j['family']+'/'+j['method'],{})
        key=j['event']
        assert j['reference'] not in c.setdefault(key,{})
        c[key][j['reference']]=dict(id=uid,model=tag,parser=answer)
    summary={}
    for name,pairs in cells.items():
        assert len(pairs)==32
        scores=Counter()
        for x in pairs.values():
            good,bad=x['pass']['model'],x['fail']['model']
            scores[good+'/'+bad]+=1
        summary[name]=dict(transitions=scores,parser_pairs=sum(all(o[k]['parser']==k for k in ('pass','fail')) for o in pairs.values()))
    assert len(items)==64
    s.save('results/links.json',dict(post_hoc=True,summary=summary,items=items,statuses=statuses))
    print(summary)
if __name__=='__main__':main()
