"""Write portable flat audit tables and enforce consistency with the report."""
from pathlib import Path
import csv, io, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

POLICIES=('random','nonzero','rounds','weight','format','resolution','format_weight','product','oracle')
def output(name,rows):
    buf=io.StringIO(newline='')
    writer=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    p=ROOT/name
    if p.exists():assert p.read_bytes()==buf.getvalue().encode()
    else:
        with p.open('xb') as f:f.write(buf.getvalue().encode())
def tables():
    report=read('results/report.json')
    projects=[]; budgets=[]
    for m in METHODS:
        view=report[m]
        for name,g in view['groups'].items():
            c=g['curves']['20']
            if name.startswith('project/'):
                n=name[8:]
                assert n[0] not in '=+-@'
                r=dict(project=n,reading=m,events=g['editors']['Qwen']['events'],informative=int(n in view['informative']))
                for ed in EDITORS:
                    v=g['editors'][ed]
                    assert v['events']==r['events']
                    r.update({ed+'_'+s:v[s] for s in ('pool','checks')})
                    r[ed+'_gain']=v['curves']['20']['extra']
                projects.append(dict(**r,**c))
        g=view['groups']['ALL']
        for b in ('5','10','20','30','50','100'):
            for p in POLICIES:
                c=g['curves'][b]
                row=g['resources'][b][p]
                assert abs(row['width']/len(EDITORS)-c[p])<1e-7
                assert abs(row['settled']+row['unresolved']-row['checks'])<1e-7
                budgets.append(dict(reading=m,percent=int(b),policy=p,mean_gain_pp=c[p],
                  mean_open_width_pp=c['width'],advantage_over_nonzero_pp=c[p]-c['nonzero'],
                  **{key:row[key] for key in ('checks','settled','unresolved','fail','tokens','seconds','missing',
                     'decisions_per_check','mean_width_per_1000_known_tokens')}))
    output('projects.csv',projects)
    output('budgets.csv',budgets)
    print(len(projects),'project readings and',len(budgets),'policy checks verified.')
if __name__=='__main__':tables()
