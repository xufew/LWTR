"""Exploratory checks designed after seeing the prospective results."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evaluate import *

def compare_format():
    assert (ROOT/"results.freeze.json").exists()
    src=read("forecast.freeze.json")["predictions"]
    opened=read("results/ledger.json")["open"]
    grades={key:t["grade"] for key,t in opened.items()}
    estimates={}
    exceptional=set()
    for ed,v in src["forecasts"]["correction"]["ALL"].items():
        pool=v["pool"]
        plan=v["plans"]["20"]
        # Costs and pool size are unchanged. Neither rule inspects answer strings.
        eligible=[int(sum(s.count("=>") for s in opened[t["key"]]["text"])>=2) for t in pool]
        counts=[abs(t["d"]) for t in pool]
        flags=[int(w>0) for w in counts]
        k=plan["checks"]
        a=priority(list(zip(flags,eligible)),k)
        b=priority(list(zip(flags,eligible,counts)),k)
        assert b==plan["probabilities"]["forecast"]
        high=[]
        for t in pool:
            if abs(t["d"])>=2:
                exceptional.add(t["source"])
                high.append({**t,**opened[t["key"]]})
        def gain(p):
            return math.fsum(abs(t["coef"])*q for t,q in zip(pool,p) if grades[t["key"]]!="unknown")
        estimates[ed]=dict(format_only=gain(a),format_then_weight=gain(b),examples=high)
    records,rows,docs=observed()
    ids=[r["id"] for r in records if r["kind"]=="correction" and r["id"] not in exceptional]
    drops={}
    for ed in EDITORS:
        pool,_=panel(rows,docs,src["training"],ids,ed)
        d=policy(pool,20,src["training"]["pooled"])
        drops[ed]=score(pool,d,grades)["extra"]
    average_gain={m:mean(v[m] for v in estimates.values()) for m in ("format_only","format_then_weight")}
    result=dict(posthoc=True,receipt=h(read("results.freeze.json")),averages=average_gain,editors=estimates,
       count_by_feature=[dict(two_arrows=b,grades=Counter(r["grade"] for r in opened.values()
              if (sum(s.count("=>") for s in r["text"])>=2)==b)) for b in (False,True)],
       remaining_events=len(ids),after_joint_omission=drops)
    save("format.posthoc.json",result)
    print(average_gain,drops)
    return result

if __name__=="__main__":
    compare_format()
