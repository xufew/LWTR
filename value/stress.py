"""Exploratory diagnostics on examples selected after the primary analysis."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evaluate import *

def run():
    data=read("results/ledger.json")
    obs=read("results/report.json")["panels"]["correction"]["reports"]
    f=read("forecast.freeze.json")["predictions"]["forecasts"]["correction"]
    vals={r["id"]:r for r in read("inputs.json")["retained"]}
    focus=["4ba426689b720bce03f37136","623e72cd7348876322458d02","00bc478e0b2d6ff693ddc489"]
    alt={k:v["grade"] for k,v in data["open"].items()}
    affected=[]
    for k in focus:
        record=data["open"][k]
        case=vals[record["source"]]
        assert alt[k]=="unknown" and quote(enc(case["wrong"]).decode()) in record["text"][0]
        alt[k]="fail"
        affected.append(dict(id=k,expected=case["truth"],old=case["wrong"],**record))
    check=compare(f,alt)["reports"]["ALL"]
    gains=check["curves"]["20"]
    # Retain the original forecasts when the population of settlements is changed.
    decisions={k:v["curves"]["20"] for k,v in obs.items() if k!="ALL" and v["curves"]["20"]["high"]>1e-8}
    byproject={k:diagnostics([r for name,r in decisions.items() if name!=k]) for k in decisions}
    outcome=dict(posthoc=True,changed=affected,conditional=check,leave_one_informative_out=byproject)
    save("semantic.posthoc.json",outcome)
    print("Additional failures",gains["extra"],check["editors"]["Qwen"]["after"],check["editors"]["GLM"]["after"])
    print("Leaving one project out",[(k,d["metrics"]["feature"]["mae"],d["metrics"]["all"]["mae"]) for k,d in byproject.items()])
if __name__=="__main__":
    run()
