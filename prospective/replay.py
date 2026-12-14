"""Offline entry point for an extracted prospective release."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent


def confirm():
    manifest = json.loads((ROOT/"MANIFEST.json").read_bytes())
    for name,h in manifest.items():
        path = (ROOT/name).resolve()
        if not path.is_relative_to(ROOT) or hashlib.sha256(path.read_bytes()).hexdigest()!=h:
            raise ValueError(f"Archive mismatch in {name}")


if __name__=="__main__":
    if (ROOT/"release.py").is_file() and not (ROOT/"budget.py").is_file():
        import tempfile
        from zipfile import ZipFile
        with tempfile.TemporaryDirectory() as tmp:
            with ZipFile(ROOT/"LWTR-prospective-audit-v1.zip") as z:
                if any(Path(k).is_absolute() or ".." in Path(k).parts for k in z.namelist()):
                    raise ValueError("Unsafe archive name")
                z.extractall(tmp)
            subprocess.run([sys.executable,"-I","-S","-B","replay.py"],cwd=tmp,check=True)
        sys.exit(0)
    confirm()
    for file in ("intake/verify.py","checks.py","analyze.py","syntax_sensitivity.py","qualifiers.py","report.py"):
        subprocess.run([sys.executable,"-I","-S","-B",file],cwd=ROOT,check=True)
    confirm()
    print("All prospective checks passed.")
