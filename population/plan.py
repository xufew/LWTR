"""Grade-free audit planning for a single editor. Standard library only."""
import argparse,json,sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import ceil
from pathlib import Path

def plan(slots,percent=20,target='source'):
    """Normalize all slots before restricting the review pool."""
    if target not in ('source','pair') or type(percent)!=int or not 0<=percent<=100:
        raise ValueError('Check percentage and target')
    groups=defaultdict(dict)
    review={}
    for r in slots:
        if set(r)!={'event','arm','replicate','id','needs_review'}:
            raise ValueError('Expected only event, arm, replicate, id, needs_review')
        e,a,k,t,b=(r[x] for x in ('event','arm','replicate','id','needs_review'))
        if (not isinstance(e,str) or not e or a not in ('LOCAL','DOCUMENT') or
            type(k)!=int or k<1 or type(b)!=bool or (t is None and b) or
            (t is not None and (not isinstance(t,str) or not t))):
            raise ValueError('Invalid slot')
        if (a,k) in groups[e]:raise ValueError('Repeated assignment')
        if review.setdefault((e,t),b)!=b:raise ValueError('Inconsistent review pool')
        groups[e][a,k]=t
    n=len(groups)
    if n==0:raise ValueError('No assignments')
    pair_count=sum(len(m) for m in groups.values())//2
    c=defaultdict(F)
    for e,m in groups.items():
        if {k for a,k in m if a=='DOCUMENT'}!={k for a,k in m if a=='LOCAL'}:
            raise ValueError('Both arms required, including failed deliveries')
        denom=pair_count if target=='pair' else n*(len(m)//2)
        for (a,k),t in m.items():
            if review[e,t]:c[e,t]+=F(1 if a=='DOCUMENT' else -1,denom)
    w={key:abs(x)*100 for key,x in c.items()}
    size=len(w)
    k=ceil(F(percent*size,100))
    q=F(k,size) if size else F()
    counts=Counter(w.values())
    room=k
    lower=upper=F()
    priorities=[]
    for weight,count in sorted(counts.items(),reverse=True):
        prob=F(min(room,count),count)
        room=max(0,room-count)
        change=(prob-q)*weight*count
        lower+=min(change,0)
        upper+=max(change,0)
        priorities.append(dict(width_fraction=str(weight/100),n=count,selection_probability=str(prob),
            members=[dict(event=e,id=t) for e,t in sorted(w) if w[e,t]==weight]))
    def pp(x):return round(float(x),9)
    return dict(target=target,sources=n,pairs=pair_count,review_pool=size,checks=k,
        starting_width_pp=pp(sum(w.values())),random_probability=str(q),priority_blocks=priorities,
        extra_over_random_pp=[pp(lower),pp(upper)],extra_if_all_resolve_pp=pp(lower+upper))

def rfc():
    base=Path(__file__).resolve().parent.parent
    folder=base/('prospective' if (base/'prospective').is_dir() else 'prospective_audit_v1')
    d=json.loads((folder/'selection.json').read_bytes())
    both={(r['event'],r['editor'],r['replicate']) for r in d['pairs'] if r['scope']=='local' and r['both_new']}
    out=[]
    for ed in ('Qwen','GLM'):
        full=[x for x in d['rows'] if x['editor']==ed and x['scope']=='local']
        for name in ('source','pair','full'):
            rows=[dict(event=x['event'],id=x['id'],replicate=x['replicate'],arm=x['arm'],needs_review=x['site']=='unknown')
                  for x in full if name=='full' or (x['event'],ed,x['replicate']) in both]
            out.append(dict(editor=ed,panel=name,**plan(rows,20,'pair' if name=='pair' else 'source')))
    return out

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--input',type=Path,help='JSON lines of paired assignments')
    g.add_argument('--rfc',action='store_true',help='Replay the published 20 percent design')
    ap.add_argument('--percent',type=int,default=20)
    ap.add_argument('--target',choices=('pair','source'),default='source')
    args=ap.parse_args()
    if args.rfc:
        if args.percent!=20 or args.target!='source':ap.error('Use --input to customize the design')
        result=rfc()
    else:
        result=plan([json.loads(line) for line in args.input.read_bytes().splitlines()],args.percent,args.target)
    print(json.dumps(result,indent=2,ensure_ascii=False))
