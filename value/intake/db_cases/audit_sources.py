#!/usr/bin/env python3
"""Optional provenance audit. No network unless --online is requested."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(name):
    return [json.loads(s) for s in (ROOT / name).read_text(encoding="utf-8").splitlines()]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=180)
def fetch(url):
    with urlopen(url, timeout=60) as response:
        return response.read()


def check_raw(source, reader=fetch):
    url = source["url"]
    require(re.fullmatch(r"https://raw\.githubusercontent\.com/[\w.-]+/[\w.-]+/[a-f0-9]{40}\^?/[\w./-]+", url), url)
    raw = reader(url)
    require(digest(raw) == source["sha256"], url)
    require(hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == source["blob"], url)
    lines = raw.decode("utf-8").splitlines()
    if "line" in source:
        line = lines[source["line"] - 1]
        require(digest(line.encode()) == source["line_sha256"], url)
        require(line.startswith(source["scalar"], source["column"] - 1), url)
    for excerpt in source.get("excerpts", []):
        actual = "\n".join(lines[excerpt["start"]-1:excerpt["end"]])
        require(actual == excerpt["text"], url)


def audit(online=False, reader=fetch):
    cases = read("cases.jsonl")
    changes = read("corrections.jsonl")
    evidence = read("evidence.jsonl")
    licenses = read("licenses/sources.jsonl")
    diffs = {sha for r in read("search.jsonl") for sha in r["retrieved_diffs"]}
    require(len(cases) == len(changes) == len(evidence) == 30, "record count")
    require(len({x["url"] for x in cases}) == len(cases), "duplicate commit")
    verified = json.loads(subprocess.check_output([sys.executable, "-I", str(ROOT / "verify.py")]))
    sources = list(licenses)
    for lic in licenses:
        text = (ROOT / "licenses" / (lic["name"] + ".txt")).read_bytes()
        require(digest(text) == lic["sha256"], lic["name"])
    for case, doc, code in zip(cases, changes, evidence):
        key = case["id"]
        require(all(isinstance(x, str) and x for x in case.values()), key)
        require(key == doc["id"] == code["id"], key)
        require(case["kind"] == "correction" and case["url"] == doc["commit"], key)
        require(case["wrong"] != case["truth"] == verified[key], key)
        require(case["wrong"] in case["old"] and case["truth"] in case["new"], key)
        require(case["wrong"] == doc["before"]["scalar"], key)
        require(case["truth"] == doc["after"]["scalar"], key)
        require(doc["after"]["sha"] in diffs, key)
        require(doc["before"]["sha"] == doc["after"]["sha"] + "^", key)
        require(doc["before"]["path"] == case["path"] == doc["after"]["path"], key)
        require(doc["commit"].endswith("/" + doc["after"]["sha"]), key)
        require(all(s["path"] != case["path"] for s in code["files"]), key)
        sources.extend([doc["before"], doc["after"], *code["files"]])
    if online:
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda src: check_raw(src, reader), sources))
    return {"cases": len(cases), "sources": len({s["url"] for s in sources}), "raw_files_checked": online}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="redownload source bytes from GitHub")
    print(json.dumps(audit(online=parser.parse_args().online), sort_keys=True))
