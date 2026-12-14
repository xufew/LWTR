"""Rebuild the allocation first and only then reconstruct the checked outcomes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evaluate import *

def main():
    if read("inputs.json")!=verify_intake():
        raise ValueError("Cannot reproduce the supplied reference fields")
    assert (ROOT/"forecast.freeze.json").is_file() and (ROOT/"results.freeze.json").is_file()
    seal()
    report=evaluate()
    readset={k:{r["id"] for r in read("inputs.json")["retained"] if r["kind"]==k} for k in PANELS}
    observations=read("results/ledger.json")
    for kind,cohort in report["panels"].items():
        for ed,m in cohort["reports"]["ALL"]["editors"].items():
            subset=[r for r in observations["rows"] if r["editor"]==ed and
                    r["event"] in readset[kind]]
            assert len(subset)==6*m["events"]
            # Independently count integral successes and unresolved net exposures.
            passes=0
            counts=Counter()
            for r in subset:
                a=1 if r["arm"]=="DOCUMENT" else -1
                y=r["site"]
                if y=="unknown":
                    y=observations["open"][r["id"]]["grade"]
                if y=="pass":
                    passes+=a
                elif y=="unknown":
                    counts[r["id"]]+=a
            expected=[round(100*(passes+sum(fn(x,0) for x in counts.values()))/(3*m["events"]),10) for fn in (min,max)]
            assert expected==m["after"]
            assert abs(m["curves"]["100"]["weight"]+expected[1]-expected[0]-m["curves"]["100"]["width"])<1e-7
    print("Inputs, forecasts, checked grades, paired sensitivity and signed counts agree.")

if __name__=="__main__":
    main()
