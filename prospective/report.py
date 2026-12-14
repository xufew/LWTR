"""Render the prospective results from the sealed machine-readable tables."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import ROOT, read, keep, EDITORS, METHODS, ARMS, lines


def interval(x):
    return "[%.2f, %.2f]" % tuple(x)


def render():
    r=read("RESULTS.json")
    b=read("BUDGET.json")["prospective"]
    d=r["diagnostic"]
    lines_out=["# Verified RFC corrections and new wording","",
        f"The source draw retained {r['selected_events']} of {r['eligible_events']} eligible RFCs from {r['source_count']} registered events. The preset maximum was 30. Each selected RFC contributes one pair. The comparisons by editor are conditional on different sets of sources. They do not rank the two editors.","",
        "## Assignment accounting","","| Stage | Slots | Attempts | Rate limits | Known tokens | Unknown usage |",
        "|---|---:|---:|---:|---:|---:|"]
    for k in ("edit","judge"):
        x=r[k]
        lines_out.append(f"| {k} | {x['slots']} | {x['attempts']} | {x['rate_limits']} | {x['known_tokens'].get('total_tokens',0)} | {x['unknown_usage']} |")
    lines_out+=["","Each interval is the document-wide minus local joint pass rate in percentage points. L and D show assignment counts of passes, failures and unresolved revisions. Site checks use exact publisher wording or an unchanged required passage. The wider case is excluded from the semantic test.","",
        "| Editor | Stratum | Pairs | Both new | L P/F/U | D P/F/U | Identity only | Site checks |",
        "|---|---|---:|---:|---|---|---|---|"]
    for editor in EDITORS:
        for scope in ("all","local","wider"):
            x=r["results"][editor][scope]
            counts=["/".join(str(x["arms"][k].get(g,0)) for g in ("pass","fail","unknown")) for k in ARMS]
            lines_out.append(f"| {editor} | {scope} | {x['pairs']} | {x['both_new']} | {counts[0]} | {counts[1]} | {interval(x['identity'])} | {interval(x['site'])} |")
    lines_out+=["","## Conditional sample of new wordings","",
        "Both readings used Codex. A shared omission or interpretation can survive agreement. A valid unknown is an abstention. A decision against an open reference is unverified. The first six outcome columns partition the texts. The last column requires both grades correct on a pair with one confirmed failure and one confirmed pass. A zero denominator means this ability could not be tested.",""]
    for axis in ("repair","joint"):
        x=d["all"]
        y=x["reference"][axis]
        lines_out+=[f"### {axis.title()}","",
            f"{x['texts']} texts. The two readings differed on {x['disagreements'][axis]}. The partial reference has {y.get('pass',0)} passes, {y.get('fail',0)} failures and {y.get('unknown',0)} unresolved.","",
            "| Grader | Correct | False pass | False rejection | Abstain | Missing | Unverified | Both right / eligible |",
            "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for m,display in zip((*METHODS,"anchor","always","none"),("Direct","Extraction","Exact publisher","Always pass","Always abstain")):
            row=x["methods"][m][axis]
            counts=" | ".join(str(row.get(k,0)) for k in ("correct","false_pass","false_fail","abstain","missing","unverified"))
            lines_out.append(f"| {display} | {counts} | {len(row['both_right'])}/{len(row['eligible'])} |")
        lines_out+=[""]
    lines_out+=["### Bounds for the selected pairs","",
        "| Editor | Pairs | Direct | Extraction | Reading A | Reading B | Shared |",
        "|---|---:|---|---|---|---|---|"]
    for e in EDITORS:
        if e not in d:
            continue
        cells=" | ".join(interval(d[e]["bounds"][m]) for m in (*METHODS,"A","B","reference"))
        lines_out.append(f"| {e} | {d[e]['texts']//2} | {cells} |")
    lines_out+=["","## Replaying a 20% audit","",
        "The budget rounds up separately within each editor. Every selected source contributes a single pair, so all absolute coefficients tie. The weight rule and random sampling are identical here. A nonzero difference between them would signal an implementation error. The last row for each editor is an upper bound on width reduction with access to reference availability.","",
        "| Editor | Priority | Reads | Width removed (pp) | Expected direct errors found |",
        "|---|---|---:|---:|---:|"]
    for e in EDITORS:
        if e not in b:
            continue
        for k in ("random","opposite","abstain","weight","combined","ceiling"):
            x=b[e]["percent"]["20"][k]
            lines_out.append(f"| {e} | {k} | {x['reads']} | {x['supported']['reduction_pp']:.2f} | {x['expected_errors']:.2f} |")
    lines_out+=["","## Two post hoc checks","",
        "All 96 grader requests returned. Direct judgment supplied one malformed JSON object for the document-wide GLM edit of RFC 3777, with an extra quotation mark before the rationale key. It is included in Missing. Deleting only that character yields a pass that agrees with both readings. The direct GLM interval changes from [−8.33, 0] to [0, 0]. The reference, four false passes and one opposing pair are unaffected. SYNTAX.json stores the exact offset and both sets of results.","",
        "All four joint failures passed the target check and both graders. They came from three RFCs. Both sides of RFC 3393 strengthened qualifications. The document-wide revision of RFC 2045 changed advice to an obligation. Only RFC 1542 paired a confirmed failure with a pass. Treating omission of the word attempt as acceptable changes the Qwen reference from [0, 16.67] to [−8.33, 8.33] and leaves no opposing pair. With all four failures reopened the Qwen and GLM ranges are [−16.67, 25] and [−16.67, 16.67]. QUALIFIERS.json reports the separate alternatives. None of these changes enters the primary grades."]
    lines_out+=["","## Event ledger","",
        "Each cell gives LOCAL then DOCUMENT. P denotes pass, F failure, U uncertainty and M a missing or invalid response. Read the candidate and cited evidence together before interpreting a disagreement. Candidate identifiers in the last column index the blind packets and the two reading files.","",
        "| RFC event | Editor / repeat | A | B | Shared | Direct | Extraction | Candidate IDs |",
        "|---|---|---|---|---|---|---|---|"]
    readers={a:{r["id"]:r["joint"] for r in lines("readings/"+a+".jsonl")} for a in ("A","B")}
    records={x["uid"]:x for x in lines("data/prospective.jsonl")}
    for c in sorted(read("selection.json")["chosen"],key=lambda r:r["event"]):
        ids=[c[k] for k in ARMS]
        def code(m,i):
            if m in readers:
                grade=readers[m][i]
            else:
                grade=(records[i][m] or {}).get("joint")
            return {"pass":"P","fail":"F","unknown":"U",None:"M"}[grade]
        values=" | ".join(" / ".join(code(m,i) for i in ids) for m in ("A","B","reference",*METHODS))
        lines_out.append(f"| {c['event']} | {c['editor']} / {c['replicate']} | {values} | {' / '.join(ids)} |")
    keep("REPORT.md",("\n".join(lines_out)+"\n").encode())


if __name__=="__main__":
    render()
