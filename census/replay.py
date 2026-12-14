"""Rebuild tables without network access. Requires Python 3.10 or later."""
from pathlib import Path
from hashlib import sha256
import json, sys
ROOT=Path(__file__).resolve().parent
if not __debug__ or sys.version_info<(3,10):raise SystemExit('Use Python 3.10+ without -O')
sys.path.insert(0,str(ROOT))
if (ROOT/'MANIFEST.json').is_file():
    for p,key in json.loads((ROOT/'MANIFEST.json').read_bytes()).items():
        assert (ROOT/p).resolve().is_relative_to(ROOT)
        if sha256((ROOT/p).read_bytes()).hexdigest()!=key:raise ValueError('File changed '+p)
from jobs import read,save
import audit, factorial, timing, historical, reference, sensitivity

def tidy(x):
    if isinstance(x,dict):return {k:tidy(v) for k,v in x.items()}
    if isinstance(x,list):return [tidy(v) for v in x]
    if isinstance(x,float):return round(x,7)
    return x

def old_checks():
    total=0
    for panel,edit in {(x['panel'],x['editor']) for x in historical.historical}:
        block=[x for x in historical.historical if x['panel']==panel and x['editor']==edit]
        n,c=historical.coefs(block)
        for policy in audit.POLICIES:
            newer=audit.table([dict(x,c=c[x['id']]) for x in block],policy)
            orig=[x for x in historical.curves if x['panel']==panel and x['editor']==edit and x['policy']==policy]
            for a,b in zip(newer,orig,strict=True):
                total+=1
                for key in ('winner','gain','errors','100','50','25'):
                    assert abs(a[key]-b['pp' if key=='gain' else key])<1e-7
    assert total==490
    print('Archive: 490 tied-budget distributions verified.')
def main():
    old_checks()
    rows,ref=reference.make_reference()
    sens=sensitivity.run(rows)
    print('RFC: 47 eligible pairs, 91 texts, 182 traced readings.',ref['all']['counts']['reference'])
    experiment=factorial.compute(rows)
    print('Grading:',experiment['transport'])
    data=audit.run(rows,historical.dump)
    save('results/budgets.json',data)
    print('20% budget:',data['reference']['20'])
    for label in ['reference','timed']:
        for order in ['random','weight']:
            actual=data[label]['20'][order]['gain']
            expected=sum(sens[label][e]['methods'][order]['gain20'] for e in ('Qwen','GLM'))/2
            assert abs(actual-expected)<1e-7
        assert len({r['errors'] for r in data[label]['100'].values()})==1
    pred=experiment['cells']['GLM/direct/E0']['joint']
    assert data['reference']['100']['random']['errors']==pred['false_pass']+pred['false_reject']
    for label,items in [('timing',rows),('timing_request_only',
                        [dict(r,direct_s=r['direct_request_s'],structured_s=r['structured_request_s']) for r in rows])]:
        output=timing.compute(items)
        for policy,p in output['macro']['policies'].items():
            nom=p['budgets']['nominal20']
            for axis,outcome,metric in [('width','gain_pp','gain'),('errors','direct_errors','errors')]:
                observed=nom[axis][outcome]
                se=nom[axis][outcome+'_mcse']
                assert abs(data['timed']['20'][policy][metric]-observed)<max(.00001,6*se)
        save('results/'+label+'.json',tidy(output))
    print('Equal-time and nominal budgets verified. Timing MC uses 4096 orders per editor and policy.')
if __name__=='__main__':main()
