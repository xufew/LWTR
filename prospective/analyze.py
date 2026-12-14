"""Offline replay of the prospective study. No gateway imports or secrets."""
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
if not (ROOT/"budget.py").is_file():
    sys.path.insert(1,str(ROOT.parent/"audit_budget_v1"))
import budget
from design import EDITORS, METHODS, ARMS, REPEATS, digest, encode, read, lines, keep, load_cards
from sessions import prepare, judges, verify, scorer

AXES = ("repair","joint")
CODES = {"pass","fail","unknown"}


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def grade_pair(x):
    return (x["repair"] in CODES and x["joint"] in CODES and
            (x["repair"] != "fail" or x["joint"] == "fail") and
            (x["joint"] != "pass" or x["repair"] == "pass"))


def reading(name,packets):
    records = lines(f"readings/{name}.jsonl")
    data = {r["id"]:r for r in records}
    check(len(data)==len(records) and set(data)=={p["id"] for p in packets},"Reading coverage")
    for p in packets:
        r = data[p["id"]]
        check(grade_pair(r) and isinstance(r["reason"],str) and len(r["reason"].strip())>=10 and
              isinstance(r["evidence"],str) and r["evidence"].strip() and
              any(r["evidence"] in text for text in p["candidate"]),"Untraceable reading "+p["id"])
    return data


def consensus(a,b):
    r = {k:a[k] if a[k]==b[k] else "unknown" for k in AXES}
    check(grade_pair(r),"Inconsistent reference")
    return r


def label(row,method,k="joint"):
    return row[method][k] if row[method] is not None else None


def summarize(block,method,axis):
    assigned = len(block)
    states = Counter()
    for r in block:
        ref,pred = label(r,"reference",axis),label(r,method,axis)
        if pred is None:
            states["missing"]+=1
        elif pred=="unknown":
            states["abstain"]+=1
        elif ref=="unknown":
            states["unverified"]+=1
        elif ref==pred:
            states["correct"]+=1
        else:
            states["false_"+pred]+=1
    check(sum(states.values())==assigned,"Grade classification")
    states["available_reference"] = sum(label(r,"reference",axis)!="unknown" for r in block)
    return dict(assigned=assigned,**states)


def discrimination(block,method,axis="joint"):
    groups = defaultdict(list)
    for r in block:
        groups[r["event"]].append(r)
    contrasts = []
    correct = []
    for e,items in groups.items():
        check(len(items)==2 and {x["arm"] for x in items}==set(ARMS),"Pair mismatch")
        if {label(r,"reference",axis) for r in items}=={"pass","fail"}:
            contrasts.append(e)
            if all(label(r,"reference",axis)==label(r,method,axis) for r in items):
                correct.append(e)
    return dict(eligible=sorted(contrasts),both_right=sorted(correct))


def exposure(replies):
    attempts = [a for r in replies for a in r["attempts"]]
    return dict(slots=len(replies),attempts=len(attempts),status=Counter(a["status"] for a in attempts),
                final=Counter(r["status"] for r in replies),rate_limits=sum(a["rate_limited"] for a in attempts),
                known_tokens=dict(sum((Counter(a["usage"]) for a in attempts if a["usage"]),Counter())),
                unknown_usage=sum(a["usage"] is None for a in attempts))


def bounds(rows,field):
    # Exact equal-event fractions. Failures consume a slot but never receive an ID.
    mult = Counter((r["event"],r["arm"]) for r in rows)
    sources = {r["event"] for r in rows}
    check(all(mult[e,"DOCUMENT"]==mult[e,"LOCAL"]>0 for e in sources),"Unequal arms")
    coef = defaultdict(Fraction)
    grades = {}
    for r in rows:
        if not r["id"]:
            continue
        key = r["event"],r["id"]
        value = field(r)
        check(grades.setdefault(key,value)==value,"Inconsistent label")
        den = len(sources)*mult[r["event"],r["arm"]]
        coef[key] += Fraction(100 if r["arm"]=="DOCUMENT" else -100,den)
    lo = hi = Fraction()
    for k,c in coef.items():
        if grades[k]=="pass":
            lo += c
            hi += c
        elif grades[k]!="fail":
            lo += min(c,0)
            hi += max(c,0)
    return [round(float(lo),6),round(float(hi),6)]


def full(rows,pairs):
    ret = {}
    for editor in EDITORS:
        ret[editor] = {}
        for scope in ("all","local","wider"):
            def included(r):
                return r["editor"] == editor and (scope=="all" or r["scope"]==scope)
            block = [r for r in rows if included(r)]
            if not block:
                continue
            subpairs = [p for p in pairs if included(p)]
            check(len(block)==2*len(subpairs)==len(REPEATS)*2*len({r["event"] for r in block}),"Incomplete")
            ret[editor][scope] = dict(events=len({r["event"] for r in block}),pairs=len(subpairs),
                status=Counter(r["status"] for r in block),arms={k:Counter(r["site"] for r in block if r["arm"]==k) for k in ARMS},
                identity=bounds(block,lambda r:"unknown"),site=bounds(block,lambda r:r["site"]),
                both_new=sum(p["both_new"] for p in subpairs),
                events_new=len({p["event"] for p in subpairs if p["both_new"]}),
                both_delivered=sum(p["both_delivered"] for p in subpairs),
                distinct=len({r["id"] for r in block if r["id"]}))
    return ret


def judge_packets(packets):
    jobs = judges(packets)
    replies = verify("judge",jobs)
    results = {}
    for j,r in zip(jobs,replies,strict=True):
        result = scorer.grade(j["variant"],j["method"],j["packet"],r)
        results.setdefault(j["uid"],{})[j["method"]] = result
    return replies,results


def assessment(chosen,packets,results):
    a,b = [reading(x,packets) for x in ("A","B")]
    by_id = {p["id"]:p for p in packets}
    ledger = []
    for pair in chosen:
        for arm in ARMS:
            uid = pair[arm]
            p = by_id[uid]
            old,new,doc = p["original"],p["published"],p["candidate"]
            anchor = "pass" if doc==new else "fail" if doc==old else "unknown"
            packet = dict(original=old,candidate=doc,obligation=p["obligation"],
                          evidence=dict(published=new,marked_passage=p["marked_passage"]))
            grades = {}
            for m in METHODS:
                r = results[uid][m]
                grades[m] = {k:r[k] for k in AXES} if r["status"]=="valid" else None
            ledger.append(dict(id=digest(["prospective",packet])[:24],uid=uid,source=pair["event"],
                event=pair["event"],editor=pair["editor"],arm=arm,replicate=pair["replicate"],
                packet=packet,reference=consensus(a[uid],b[uid]),**grades,
                A={k:a[uid][k] for k in AXES},B={k:b[uid][k] for k in AXES},
                **{key:dict.fromkeys(AXES,val) for key,val in (("anchor",anchor),("always","pass"),("none","unknown"))}))
    check(len({r["id"] for r in ledger})==len(ledger)==len(packets),"Paired panel size")
    return sorted(ledger,key=lambda r:r["id"])


def diagnostic(ledger):
    methods = (*METHODS,"anchor","always","none")
    out = {}
    for editor in ("all",*EDITORS):
        block = [r for r in ledger if editor=="all" or r["editor"]==editor]
        if not block:
            continue
        out[editor]=dict(texts=len(block),methods={})
        d = out[editor]
        for x in ("A","B","reference"):
            d[x] = {k:dict(Counter(label(r,x,k) for r in block)) for k in AXES}
        d["disagreements"] = {k:sum(label(r,"A",k)!=label(r,"B",k) for r in block) for k in AXES}
        for m in methods:
            d["methods"][m] = {k:dict(**summarize(block,m,k),**discrimination(block,m,k)) for k in AXES}
        if editor!="all":
            d["bounds"] = {m:bounds(block,lambda r:label(r,m)) for m in (*methods,"reference","A","B")}
            d["supported"] = {m:bounds(block,lambda r:label(r,m) if label(r,m)==label(r,"reference") else "unknown")
                               for m in methods}
    return out


def run():
    cards = load_cards()
    rows,docs,pairs,chosen,packets = prepare()
    eligible = {p["event"] for p in pairs if p["scope"]=="local" and p["both_new"]}
    check(len({p["event"] for p in chosen})==len(chosen)==min(30,len(eligible)),"Selection size")
    replies,results = judge_packets(packets)
    ledger = assessment(chosen,packets,results)
    diag = diagnostic(ledger)
    b_rows = [dict(panel="prospective",editor=r["editor"],event=r["event"],arm=r["arm"],
                   replicate=r["replicate"],id=r["uid"],**{m:label(r,m) for m in (*METHODS,"reference")}) for r in ledger]
    data = budget.analyze(b_rows) if b_rows else {}
    for editor,entry in data.get("prospective",{}).items():
        for costs in entry["percent"].values():
            check(costs["random"]==costs["weight"],"Single pair weights must tie")
            check(costs["opposite"]==costs["combined"],"Constant weight mismatch")
        for m in (*METHODS,"reference"):
            check(all(abs(a-b)<1e-5 for a,b in zip(entry["baseline"][m],diag[editor]["bounds"][m],strict=True)),
                  "Independent interval mismatch")
    report = dict(source_count=len(cards),scopes=Counter(c["scope"] for c in cards.values()),
          topics=Counter(c["domain"] for c in cards.values()),by_type=Counter(c["provenance"]["record"]["errata_type_code"] for c in cards.values()),
          edit=exposure(read("edit.replies.json")),judge=exposure(replies),results=full(rows,pairs),
          eligible_events=len(eligible),selected_events=len(chosen),selected_topics=Counter(p["domain"] for p in chosen),
          judge_validity={m:Counter(x[m]["status"] for x in results.values()) for m in METHODS},diagnostic=diag)
    keep("RESULTS.json",report)
    keep("JUDGMENTS.json",results)
    keep("BUDGET.json",data)
    keep("budget_input.jsonl",b"".join(encode(r)+b"\n" for r in b_rows))
    (ROOT/"data").mkdir(exist_ok=True)
    keep("data/prospective.jsonl",b"".join(encode({k:v for k,v in r.items() if k not in ("A","B","anchor","always","none")})+b"\n" for r in ledger))
    print("Verified",len(rows),"assignments,",len(eligible),"eligible RFCs,",len(chosen),"sampled pairs,",len(replies),"judge slots")
    if ledger:
        print("Joint",diag["all"]["reference"],"opposite grades",len(diag["all"]["methods"]["direct"]["joint"]["eligible"]))
    return report


if __name__=="__main__":
    run()
