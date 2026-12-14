"""Offline verification and replay of the three LWTR supplements."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
PY = [sys.executable, "-I", "-S", "-B"]


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify(folder, archive, checksum):
    path = ROOT / folder
    manifest = json.loads((path / "MANIFEST.json").read_bytes())
    for name, expected in manifest.items():
        member = (path / name).resolve()
        check(member.is_relative_to(path), "Unexpected member path")
        check(sha256(member.read_bytes()).hexdigest() == expected, f"Changed member {name}")
    package = ROOT / archive
    if package.exists():
        check(sha256(package.read_bytes()).hexdigest() == checksum, f"Changed archive {archive}")
        with ZipFile(package) as z:
            names = set(manifest) | {"MANIFEST.json"}
            check(len(z.namelist()) == len(names) and set(z.namelist()) == names, "Archive inventory mismatch")
            for name in names:
                check(z.read(name) == (path / name).read_bytes(), f"Archive differs from {folder}/{name}")
    else:
        print(f"{archive} absent. Verified the extracted manifest only.", flush=True)


def main():
    check(sys.version_info >= (3, 10), "Python 3.10 or newer is required")
    sums = {path: h for h, path in (line.split() for line in (ROOT / "SHA256SUMS").read_text().splitlines())}
    for folder, name in (("benchmark", "LWTR-benchmark-v1.zip"), ("prospective", "LWTR-prospective-audit-v1.zip"),
                         ("census", "LWTR-rfc-census-v1.zip")):
        archive = "packages/" + name
        verify(folder, archive, sums[archive])
    subprocess.run(PY + ["benchmark.py", "reproduce"], cwd=ROOT / "benchmark", check=True)
    subprocess.run(PY + ["replay.py"], cwd=ROOT / "prospective", check=True)
    stored = json.loads((ROOT / "prospective/RESULTS.json").read_bytes())["diagnostic"]
    with TemporaryDirectory() as tmp:
        for method in ("direct", "structured"):
            result = Path(tmp) / (method + ".json")
            subprocess.run(PY + ["benchmark/benchmark.py", "baseline", "--method", method,
                                  "--panel", "prospective", "--extension", "prospective",
                                  "--output", str(result)], cwd=ROOT, check=True)
            report = json.loads(result.read_bytes())
            for axis in ("repair", "joint"):
                expected = stored["all"]["methods"][method][axis]
                for key in ("correct", "false_pass", "false_fail", "missing", "abstain"):
                    check(report[axis]["metrics"][key] == expected.get(key, 0), f"{axis}/{method}/{key}")
            for editor, results in report["joint"]["editors"].items():
                for key in ("raw", "supported"):
                    check(results["bounds_pp"][key] == stored[editor]["bounds" if key == "raw" else key][method],
                          f"{editor}/{method}/{key} bounds differ")
    for cmd in ("replay.py", "tests.py"):
        subprocess.run(PY + [cmd], cwd=ROOT / "census", check=True)
    print("All three offline replays and the shared scoring checks passed.")


if __name__ == "__main__":
    main()
