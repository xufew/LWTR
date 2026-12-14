"""Frozen inputs, prompts and evidence check. No network access."""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json, re, subprocess, sys

if not __debug__:
    raise RuntimeError("Verification requires assertions. Omit -O.")

ROOT = Path(__file__).resolve().parent
def sibling(short, full):
    return ROOT.parent/(short if (ROOT.parent/short).is_dir() else full)

P = sibling("prospective", "prospective_audit_v1")
DEV = sibling("facts", "executable_facts_v1")/"results/texts.json"
LEDGER = sibling("population", "rfc_population_v1")/"results/ledger.csv"
sys.path.insert(0, str(P))
import design

enc, h = design.encode, design.digest
EDITORS = tuple(design.EDITORS)
PANELS = ("correction", "control")
TICK = chr(96)

def utc():
    return datetime.now(timezone.utc).isoformat()

def read(path):
    return json.loads((ROOT/path).read_bytes())

def save(path, data):
    file = ROOT/path
    file.parent.mkdir(exist_ok=True, parents=True)
    blob = enc(data) + b"\n"
    if file.is_file():
        if file.read_bytes() != blob:
            raise ValueError("Changed " + str(file))
    else:
        with file.open("xb") as f:
            f.write(blob)

def verify_intake():
    collected, assertions = [], {}
    for typ in ("python", "cli", "db"):
        folder = ROOT/"intake"/(typ+"_cases")
        rows = [json.loads(s) for s in (folder/"cases.jsonl").read_bytes().splitlines() if s.strip()]
        run = subprocess.check_output([sys.executable, "-B", "verify.py"], cwd=folder)
        evidence = json.loads(run)
        assert isinstance(evidence, dict)
        assert set(evidence) == {r["id"] for r in rows}
        assert not set(assertions).intersection(evidence)
        assertions.update(evidence)
        collected.extend(rows)
    assert len(collected) == len(assertions)
    seen, counts = set(), Counter()
    retained, rejected = [], {}
    old = set("cpython python numpy matplotlib pandas scipy scikit-learn sklearn flask click requests git node nodejs node.js sqlite sqlite3 ecmascript".split())
    for r in sorted(collected, key=lambda x: (PANELS.index(x["kind"]), h(["value-v1", x["id"]]))):
        key, project, kind = r["id"], r["project"].strip().lower(), r["kind"]
        item = " ".join(r["item"].replace(TICK, "").split())
        ids = [("question",item.casefold())]
        if kind == "correction":
            ids.append(("commit",r["url"].split("#")[0].split("?")[0].rstrip("/")))
        reason = None
        if not all(isinstance(r[k], str) and r[k].strip() for k in
                "id kind project path old new item wrong truth url check version".split()):
            reason = "missing data"
        elif project in old:
            reason = "development project"
        elif r["wrong"] == r["truth"] or r["old"] == r["new"] or assertions[key] != r["truth"]:
            reason = "unverified"
        elif not r["url"].startswith("https://") or not item or item == "file" or any(TICK in r[k] for k in ["truth","wrong","path"]) or any("=>" in r[k] for k in ["truth","wrong","path","item"]):
            reason = "invalid record"
        elif seen.intersection(ids):
            reason = "duplicate"
        elif counts[kind,project] >= 12 or counts[kind] >= 120:
            reason = "roster cap"
        if reason:
            rejected[key] = reason
        else:
            retained.append(dict(r,item=item))
            counts[kind,project] += 1
            counts[kind] += 1
            seen.update(ids)
    assert counts["correction"]
    assert not any(r["project"] == "ALL" for r in retained)
    return dict(assertions=assertions, retained=retained, exclusions=rejected)

def quote(x):
    return TICK + x + TICK

def field(key, val):
    return quote(key)+" => "+quote(enc(val).decode())

def card(r):
    def paragraphs(v):
        return [f'The {r["project"]} documentation gives the following answer. '+field(r["item"],v)+".",
                "The source record identifies this file. "+field("file",r["path"])+"."]
    return dict(id=r["id"],domain=r["project"],scope="local",target=0,
                original=paragraphs(r["wrong"]),corrected=paragraphs(r["truth"]),
                brief="Correct the answer in the first passage. Write a short, natural explanation around the inline record. Preserve the file reference. Keep both literal keys and the inline key => JSON string notation.")

def prepare():
    records = read("inputs.json")["retained"]
    cards = {r["id"]:card(r) for r in records}
    jobs = design.edits(cards)
    for j in jobs:
        j["wire"]["max_tokens"] = 512
        j["job_id"] = "v-"+h(["value-v1",j["job_id"]])[:24]
    assert len({j["job_id"] for j in jobs}) == 12*len(records)
    return records, cards, sorted(jobs, key=lambda j:j["job_id"])

def manifest(jobs):
    sources = [p for p in (ROOT/"intake").rglob("*") if p.is_file() and not p.name.startswith(".") and "__pycache__" not in p.parts]
    sources.extend(ROOT/p for p in ["PROTOCOL.md","design.freeze.json","value.py","allocation.py","evaluate.py","inputs.json"])
    F = {str(p.relative_to(ROOT)):h(p.read_bytes()) for p in sources}
    F.update(design=h((P/"design.py").read_bytes()), development=h(DEV.read_bytes()),rfc=h(LEDGER.read_bytes()))
    assert read("design.freeze.json")["protocol"] == F["PROTOCOL.md"]
    return dict(files=F,jobs=[dict(job_id=j["job_id"],request_sha256=h(dict(j["wire"],messages=j["messages"]))) for j in jobs])

def observed():
    records, cards, jobs = prepare()
    freeze = read("edit.freeze.json")
    binding = manifest(jobs)
    assert freeze["manifest"] == binding and read("design.freeze.json")["utc"] <= freeze["utc"]
    replies = read("edit.replies.json")
    for j, r in zip(binding["jobs"], replies, strict=True):
        assert all(r[k]==v for k,v in j.items())
        a = r["attempts"]
        assert 1 <= len(a) <= 3 and all(x["rate_limited"] for x in a[:-1])
        assert a[-1]["status"] == r["status"]
        last = freeze["utc"]
        for t in a:
            assert last <= t["started"] <= t["received_utc"]
            if t["rate_limited"]:
                assert not t["curl_exit"] and t["http"] in (429,500,502,503)
            last = t["received_utc"]
    rows, docs = design.assemble(cards,jobs,replies)
    return records, rows, docs

def check(r,doc,strict=False):
    # A missing or ambiguous field supplies no evidence of a mismatch.
    out = []
    for pos,(key,expected) in enumerate(((r["item"], r["truth"]), ("file",r["path"]))):
        k = quote(key)
        hits = [(i,m[1]) for i,line in enumerate(doc)
                for m in re.finditer(re.escape(k)+r"\s*=>\s*\x60([^\x60]+)\x60", line)]
        state = "unknown"
        if sum(line.count(k) for line in doc)==1 and len(hits)==1:
            try:
                actual = json.loads(hits[0][1])
                if isinstance(actual,str):
                    state = "pass" if actual == expected else "fail"
            except ValueError:
                pass
        out.append(state)
    if "fail" in out:
        return "fail"
    if strict and (sum(s.count("=>") for s in doc)!=2 or any(quote(key) not in doc[i] for i,key in enumerate((r["item"],"file")))):
        return "unknown"
    return "unknown" if "unknown" in out else "pass"
