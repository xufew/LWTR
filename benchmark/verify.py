"""Checks for the portable release. All outputs are computed in temporary directories."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from panels import ROOT, PYTHON, ARCHIVES, JUDGES, check, read, load, digest
from benchmark import export, parse, score


def overlap(groups):
    report = {}
    for a, b in combinations(groups, 2):
        shared = sorted({r["source"] for r in groups[a]} & {r["source"] for r in groups[b]})
        def keys(panel):
            return {(r["source"], digest(r["packet"]["candidate"])): r["id"] for r in groups[panel]}
        x, y = keys(a), keys(b)
        matches = [dict(source=k[0], candidate_sha256=k[1], **{a: x[k], b: y[k]}) for k in sorted(x.keys() & y)]
        report[a + "_" + b] = dict(shared_events=shared, repeated_texts=matches)
    return report


def summarize(panel, rows, method):
    if method == "publisher":
        return publisher(panel, rows)
    result = score(panel, rows, {r["id"]: r[method] for r in rows})
    for axis in result.keys() - {"panel"}:
        del result[axis]["ledger"]
    return result


def publisher(panel, rows):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        inputs = folder / "inputs.jsonl"
        output = folder / "predictions.jsonl"
        export(rows, inputs)
        shutil.copyfile(ROOT / "example.py", folder / "example.py")
        subprocess.run(PYTHON + ["example.py", inputs.name, output.name], cwd=folder, check=True)
        preds = parse(panel, rows, output)
        check(len(preds) == len(rows) and all(preds.values()), "example failed")
        result = score(panel, rows, preds)
        for axis in result.keys() - {"panel"}:
            del result[axis]["ledger"]
        return result


def tests(panel, rows):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "in.jsonl"
        unknown = dict(id=rows[0]["id"], joint="unknown", repair="pass")
        conflict = dict(id=rows[1]["id"], joint="pass", repair="fail")
        path.write_text(json.dumps(unknown) + "\n" + json.dumps(conflict), encoding="utf-8")
        result = score(panel, rows, parse(panel, rows, path))["joint"]
        m = result["metrics"]
        check((m["abstain"], m["invalid"], m["missing"]) == (1, 1, len(rows) - 2), "coverage regression")
        if panel == "contrast":
            check(result["matched"]["both_correct"] == 0, "unresolved pair deemed correct")
        else:
            for e in result["editors"].values():
                check(e["bounds_pp"]["raw"] == [-100, 100], "missing judgments narrowed bounds")
        for bad in (json.dumps(dict(unknown, id="foreign")), json.dumps(unknown) + "\n" + json.dumps(unknown),
                    '{"id":"a","id":"b"}', 'not JSON'):
            path.write_text(bad, encoding="utf-8")
            try:
                parse(panel, rows, path)
            except ValueError:
                continue
            raise ValueError("unassignable row accepted")


def check_budget(groups, folder):
    lines = [json.loads(line) for line in (folder / "RECORDS.jsonl").read_bytes().splitlines()]
    def identity(r):
        return tuple(r[k] for k in ("panel", "id", "event", "editor", "arm", "replicate", "direct", "structured", "reference"))
    ours = []
    for panel in ("six", "heldout"):
        for r in groups[panel]:
            ours.append(identity(dict(r, panel="six_source" if panel == "six" else panel, id=r["uid"],
                                      **{k: r[k]["joint"] for k in (*JUDGES, "reference")})))
    check(sorted(ours) == sorted(map(identity, lines)), "budget comparison roster differs")


def test_extension():
    """A synthetic pair exercises the optional CLI. No synthetic record enters a result."""
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "data").mkdir()
        path = root / "data/prospective.jsonl"
        records = []
        for arm, prediction, label in (("LOCAL", "old", "fail"), ("DOCUMENT", "new", "pass")):
            packet = dict(original=["old"], obligation="Replace old with new", candidate=[prediction],
                          evidence=dict(published=["new"], marked_passage=1))
            records.append(dict(id=digest(["prospective", packet])[:24], source="test", event="test",
                                arm=arm, editor="GLM", replicate=3, packet=packet, direct=None, structured=None,
                                reference=dict(repair=label, joint=label)))
        def write():
            path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
            manifest = {"data/prospective.jsonl": sha256(path.read_bytes()).hexdigest()}
            (root / "MANIFEST.json").write_text(json.dumps(manifest), encoding="utf-8")
        write()
        cli = PYTHON + [str(ROOT / "benchmark.py")]
        opts = ["--panel", "prospective", "--extension", "."]
        subprocess.run(cli + ["export", *opts, "--output", "blind.jsonl"], cwd=root, check=True)
        subprocess.run(PYTHON + [str(ROOT / "example.py"), "blind.jsonl", "pred.jsonl"], cwd=root, check=True)
        subprocess.run(cli + ["score", *opts, "--predictions", "pred.jsonl", "--output", "score.json"],
                       cwd=root, check=True)
        group = read(root / "score.json")["joint"]["editors"]
        check(list(group) == ["GLM"] and group["GLM"]["bounds_pp"]["raw"] == [100, 100]
              and list(group["GLM"]["audit_20_percent"]) == ["single"], "extension smoke failed")
        path.write_bytes(path.read_bytes() + b" ")
        for issue in ("bad hash", "mismatched replicate"):
            if issue == "mismatched replicate":
                records[0]["replicate"] = 2
                write()
            try:
                load("prospective", root)
            except ValueError:
                continue
            raise ValueError("accepted " + issue)


def reproduce():
    manifest = read(ROOT / "MANIFEST.json")
    for name, expected in manifest.items():
        check(sha256((ROOT / name).read_bytes()).hexdigest() == expected, "digest mismatch " + name)
    groups = {p: load(p) for p in ARCHIVES}
    check(overlap(groups) == read(ROOT / "OVERLAP.json"), "event or candidate reuse mismatch")
    expected = read(ROOT / "RESULTS.json")
    for panel, rows in groups.items():
        tests(panel, rows)
        for method in (*JUDGES, "publisher"):
            computed = summarize(panel, rows, method)
            check(computed == expected[panel][method], f"report differs for {panel}/{method}")
            data = computed["joint"]
            if panel == "contrast":
                print(f'{panel}/{method}: {data["matched"]["both_correct"]}/24 whole pairs, '
                      f'{data["two_novel"]["both_correct"]}/5 with two novel targets')
            else:
                counts = data["metrics"]
                print(f'{panel}/{method}: {counts["correct"]}/{len(rows)} correct, '
                      f'{counts["false_pass"]} false pass, {counts["false_fail"]} false fail, '
                      f'{counts["abstain"]} abstain, {counts["decide_unknown"]} unverified')
    budget = ROOT / "audit_budget_v1"
    check_budget(groups, budget)
    study = read(budget / "RESULTS.json")["panels"]
    for panel in ("six", "heldout"):
        group = study["six_source" if panel == "six" else panel]
        for name, report in expected[panel]["direct"]["joint"]["editors"].items():
            check(report["audit_20_percent"]["with_archived_extraction"] == group[name]["percent"]["20"],
                  "per-editor 20% budget differs")
    test_extension()
    subprocess.run(PYTHON + ["budget.py", "verify"], cwd=budget, check=True)
    subprocess.run(PYTHON + ["sensitivity.py", "verify"], cwd=budget, check=True)
    print("Verified frozen inputs, reference scores, judge metrics, overlap, isolated example and audit budgets.")
