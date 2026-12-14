"""Offline verification and replay of the seven LWTR supplements."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
PY = [sys.executable, "-I", "-S", "-B"]


MANIFEST_SHA256 = {
    "benchmark": "686c3392020537f3adfbdf4701e6eb3b9ba2aa5758a0656ee99a2d60df2fb1bd",
    "prospective": "1a3923b36a332d12644f9cb30fac0dba6fa127a08d9a0f02bce1a2c1cb2f5b6b",
    "census": "cf4bce0cabe0b74817714406cfb5b94a6cf56d52ce51342049991d745fc7a46c",
    "population": "7aaa793187470631c62a28f229fb26f8ccaf66ef3d1409d17670434b9c461894",
    "transfer": "2f669f0a500ac602ecd121d57f8ad9a2c0754395103c110abba50529ce54466b",
    "value": "8d3b4dc8b9608c1682ff2b1db29d33094e0016108bb74638b7bc55bcee27ba52",
    "facts": "9f0b1d3179547b1738a498a0209e5230f66ba91ba05c5ae57d1fba6d3126e3ef"
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify(folder, archive, checksum):
    path = ROOT / folder
    raw = (path / "MANIFEST.json").read_bytes()
    check(sha256(raw).hexdigest() == MANIFEST_SHA256[folder], f"Changed manifest {folder}")
    manifest = json.loads(raw)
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
    check(sys.argv[1:] in ([], ["--probes"]), "Usage: reproduce.py [--probes]")
    check(sha256((ROOT / "SHA256SUMS").read_bytes()).hexdigest() == "5e809ad776caddfbe2c897f886f84726d77e66c6b436a798c75c00515d70fe02",
          "Changed release checksums")
    sums = {path: h for h, path in (line.split() for line in (ROOT / "SHA256SUMS").read_text().splitlines())}
    for folder, name in (("benchmark", "LWTR-benchmark-v1.zip"), ("prospective", "LWTR-prospective-audit-v1.zip"),
                         ("census", "LWTR-rfc-census-v1.zip"),
                         ("population", "LWTR-rfc-population-v1.zip"),
                         ("facts", "LWTR-executable-facts-v1.zip"),
                         ("value", "LWTR-prospective-value-v1.zip"),
                         ("transfer", "LWTR-resolution-transfer-v1.zip")):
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
    for cmd in ('population.py', 'robustness.py', 'sensitivity.py', 'stress.py', 'test_robustness.py', 'tests.py'):
        flags = ["--execute"] if cmd == "analyze.py" and "--probes" in sys.argv else []
        subprocess.run(PY + [cmd] + flags, cwd=ROOT / "population", check=True)
    for cmd in ('analyze.py', 'links.py', 'tests.py'):
        flags = ["--execute"] if cmd == "analyze.py" and "--probes" in sys.argv else []
        subprocess.run(PY + [cmd] + flags, cwd=ROOT / "facts", check=True)
    for args in (["tests.py"], ["replay.py"], ["plan.py", "--benchmark"], ["posthoc.py"], ["stress.py"]):
        subprocess.run(PY + args, cwd=ROOT / "value", check=True)
    for cmd in ("tests.py", "replay.py", "paired.py", "mismatch.py"):
        subprocess.run(PY + [cmd], cwd=ROOT / "transfer", check=True)
    print("All seven offline replays and the shared scoring checks passed.")


if __name__ == "__main__":
    main()
