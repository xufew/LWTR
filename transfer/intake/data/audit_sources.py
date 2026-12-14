#!/usr/bin/env python3
"""Audit the package and optionally re-read pinned upstream bytes."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent


def require(ok, label):
    if not ok:
        raise ValueError(label)


def rows(name):
    return [json.loads(line) for line in (ROOT / name).read_text(encoding="utf-8").splitlines()]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def fetch(url):
    with urlopen(url, timeout=60) as response:
        return response.read()


def check(source, raw):
    url = source["url"]
    require(digest(raw) == source["sha256"], url)
    require(hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == source["blob"], url)
    lines = raw.decode("utf-8").splitlines()
    if "line" in source:
        line = lines[source["line"] - 1]
        require(digest(line.encode()) == source["line_sha256"], url)
        require(line.startswith(source["scalar"], source["column"] - 1), url)
    for excerpt in source.get("excerpts", []):
        section = lines[excerpt["start"] - 1:excerpt["end"]]
        require("\n".join(section) == excerpt["text"], url)


def continuity(evidence):
    # A docs-only repository is checked against tagged implementation files instead.
    current = {(row["id"], source["url"]): source
               for row in evidence for source in row["files"]
               if not source.get("tag") and not source["sha"].endswith("^")}
    parents = []
    for pair in rows("continuity.jsonl"):
        key = pair["id"]
        now = current.pop((key, pair["current"]))
        prior = pair["before"]
        require(prior["repo"] == now["repo"] and prior["path"] == now["path"], key)
        require(prior["sha"] == now["sha"] + "^", key)
        require(pair["identical_file"] == (prior["sha256"] == now["sha256"]), key)
        if pair["identical_file"]:
            require(prior["blob"] == now["blob"], key)
        elif key == "db_sp05":
            spans = [[s["start"], s["end"]] for s in now["excerpts"]]
            require(spans == pair["excerpt_ranges"], key)
            prior["excerpts"] = now["excerpts"]
        elif key == "db_pu01":
            old = prior["excerpts"][0]
            require(digest(old["text"].encode()) == old["sha256"], key)
            match = re.search(r"expireTimeOfIncompleteChunkedMessageMillis = (\d+) \* (\d+);", old["text"])
            revised = re.search(r"TimeUnit.MINUTES.toMillis\((\d+)\)", now["excerpts"][0]["text"])
            require(match and revised and int(match[1]) * int(match[2]) == int(revised[1]) * 60000, key)
        else:
            raise ValueError(("unreviewed implementation change", key))
        parents.append(prior)
    require(not current, "missing implementation parent")
    return parents


def audit(online=False, reader=fetch):
    cases = rows("cases.jsonl")
    docs = rows("corrections.jsonl")
    evidence = rows("evidence.jsonl")
    licenses = rows("licenses/sources.jsonl")
    projects = Counter(case["project"] for case in cases)
    require(len(projects) == 17 and max(projects.values()) <= 10, "project coverage")
    require(len(cases) == len(docs) == len(evidence) == 78, "counts")
    values = json.loads(subprocess.check_output([sys.executable, "-I", str(ROOT / "verify.py")]))
    require(len(cases) == len(values) == len({row["id"] for row in cases}), "unique IDs")
    require(len({row["after"]["sha"] for row in docs}) == len(cases), "duplicate commit")
    questions = {" ".join(row["item"].casefold().split()) for row in cases}
    require(len(questions) == len(cases), "duplicate question")
    diffs = set()
    for query in rows("search.jsonl"):
        require(set(query["retrieved_diffs"]) <= set(query["commits"]), query["query"])
        diffs.update((query["repository"], sha) for sha in query["retrieved_diffs"])
    sources = list(licenses) + continuity(evidence)
    for license_file in licenses:
        raw = (ROOT / "licenses" / (license_file["name"] + ".txt")).read_bytes()
        check(license_file, raw)
    for case, doc, impl in zip(cases, docs, evidence):
        key = case["id"]
        require(all(isinstance(value, str) and value.strip() for value in case.values()), key)
        require(key == doc["id"] == impl["id"] and case["kind"] == "correction", key)
        require(case["wrong"] != case["truth"] == values[key], key)
        require(case["wrong"] in case["old"] and case["truth"] in case["new"], key)
        require(case["anchor"] in case["item"] and case["item"].endswith("?"), key)
        require(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]*", case["anchor"]), key)
        require(not any(c in case[f] for c in ("=>", "`", "\n")
                        for f in ("item", "path", "wrong", "truth")), key)
        before, after = doc["before"], doc["after"]
        repo, sha = after["repo"], after["sha"]
        require((repo, sha) in diffs and before["repo"] == repo, key)
        require(doc["commit"] == case["url"] == f"https://github.com/{repo}/commit/{sha}", key)
        require(before["sha"] == sha + "^" and before["path"] == after["path"] == case["path"], key)
        require(before["scalar"] == case["wrong"] and after["scalar"] == case["truth"], key)
        require(before["line_sha256"] != after["line_sha256"], key)
        for src in (before, after):
            require(src["blob"].startswith(src["patch_blob_prefix"]), key)
        for file in impl["files"]:
            require(file["path"] != case["path"] and bool(file["excerpts"]), key)
            if repo == "apache/doris-website":
                require(file["repo"] == "apache/doris" and file["tag"] == case["version"], key)
            else:
                require(file["repo"] == repo and case["version"] == "commit " + sha[:12], key)
                require(file["sha"] == sha or (key == "db_fl03" and file["sha"] == sha + "^"), key)
        sources.extend([before, after, *impl["files"]])
    by_url = {}
    licensed = {f["repo"] for f in licenses}
    for src in sources:
        repo, sha = src["repo"], src["sha"]
        require(repo in licensed and re.fullmatch(r"[\w.-]+/[\w.-]+", repo), repo)
        require(re.fullmatch(r"[a-f0-9]{40}\^?", sha), sha)
        expected = f"https://raw.githubusercontent.com/{repo}/{sha}/" + quote(src["path"])
        require(src["url"] == expected, src["url"])
        by_url.setdefault(expected, []).append(src)
    if online:
        def verify_url(url):
            data = reader(url)
            for src in by_url[url]:
                check(src, data)
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(verify_url, by_url))
    return dict(cases=len(cases), projects=len(projects), unique_sources=len(by_url),
                licenses=len(licenses), raw_files_checked=online)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="Download pinned source bytes again")
    print(json.dumps(audit(online=parser.parse_args().online), sort_keys=True))
