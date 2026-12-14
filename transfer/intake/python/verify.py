"""Reconstruct pinned Python defaults without downloading or running upstream code."""
import argparse
import ast
import hashlib
import json
import re
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent


def one(seq):
    result, = seq
    return result


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def extract(raw, spec, doc_line=None):
    """Identify the declared default by its qualified owner and exact argument name."""
    mode, owner, key = spec
    module = node = ast.parse(raw)
    references = None
    for name in owner.split("."):
        parent = node
        node = one(x for x in node.body if getattr(x, "name", "") == name)
    if doc_line is not None:
        scopes = (node, parent) if owner.endswith(".__init__") else (node,)
        if not any(ast.get_docstring(x, clean=False)
                   and x.body[0].lineno <= doc_line <= x.body[0].end_lineno for x in scopes):
            raise ValueError("Claim is outside the target's docstring")
    if mode in ("argument", "constant"):
        args = node.args
        params = args.posonlyargs + args.args
        pairs = list(zip(params[len(params) - len(args.defaults):], args.defaults))
        pairs.extend(zip(args.kwonlyargs, args.kw_defaults))
        param, expr = one((p, v) for p, v in pairs if p.arg == key and v is not None)
        # Copy the span of this parameter only. The function's docstring is never included.
        param.end_lineno, param.end_col_offset = expr.end_lineno, expr.end_col_offset
        obj = param
        if mode == "constant":
            scope = parent if isinstance(parent, ast.ClassDef) else module
            references = one(x for x in scope.body if isinstance(x, ast.Assign)
                             and len(x.targets) == 1 and isinstance(x.targets[0], ast.Name)
                             and x.targets[0].id == expr.id)
    elif mode in ("field", "dataclass"):
        obj = one(x for x in node.body if isinstance(x, (ast.Assign, ast.AnnAssign))
                  and any(isinstance(t, ast.Name) and t.id == key
                          for t in (x.targets if isinstance(x, ast.Assign) else [x.target])))
        if mode == "dataclass":
            # Keep the default keyword, omitting other metadata such as help text.
            if not isinstance(obj.value, ast.Call) or ast.unparse(obj.value.func) != "field":
                raise ValueError("Expected a dataclass field")
            references = one(k for k in obj.value.keywords if k.arg == "default")
            obj = obj.target
    else:
        raise ValueError(mode)
    text = raw.decode("utf-8")
    return [[part.lineno, ast.get_source_segment(text, part)] for part in (obj, references)
            if part is not None]


def solve(spec, witness):
    """Parse a declaration, with no evaluation of arbitrary Python expressions."""
    mode, _, key = spec
    if mode == "dataclass":
        field, keyword = witness
        if field[1] != key:
            raise ValueError("Unexpected dataclass field")
        witness = [keyword]
    statement = one(ast.parse(witness[0][1]).body)
    if isinstance(statement, ast.Assign):
        target = one(statement.targets)
    elif isinstance(statement, ast.AnnAssign):
        target = statement.target
    else:
        raise ValueError("Missing parameter declaration")
    if target.id != ("default" if mode == "dataclass" else key):
        raise ValueError("Unexpected identifier")
    expr = statement.value
    if mode == "constant":
        decl = one(ast.parse(witness[1][1]).body)
        if expr.id != one(decl.targets).id:
            raise ValueError("Mismatched constant")
        expr = decl.value
    scalar = ast.literal_eval(expr)
    if not isinstance(scalar, (str, int, float, bool, type(None))):
        raise ValueError("Expected a scalar")
    return str(scalar)


def online(repo, rev, path):
    if (not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo)
            or not re.fullmatch("[0-9a-f]{40}", rev)
            or not re.fullmatch(r"[A-Za-z0-9_./-]+", path) or ".." in path):
        raise ValueError("Invalid source reference")
    source = f"https://raw.githubusercontent.com/{repo}/{rev}/{path}"
    with urllib.request.urlopen(source, timeout=60) as response:
        return response.read()


def audit(record, read=online):
    """Authenticate both line references and repeat the extraction from the whole files."""
    for side in ("parent", "fix"):
        ref = record[side]
        raw = read(record["repo"], ref["sha"], record["path"])
        if sha256(raw) != ref["file_sha256"]:
            raise ValueError("File checksum mismatch")
        if sha256(raw.splitlines()[ref["doc_line"] - 1]) != ref["claim_sha256"]:
            raise ValueError("Claim line checksum mismatch")
        blob = b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
        if hashlib.sha1(blob).hexdigest() != ref["git_blob_sha1"]:
            raise ValueError("Git object mismatch")
        if extract(raw, record["spec"], ref["doc_line"]) != ref["witness"]:
            raise ValueError("Declaration mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="also audit upstream source bytes")
    opts = parser.parse_args()
    answers, revisions = {}, set()
    for line in (BASE / "evidence.jsonl").read_text().splitlines():
        record = json.loads(line)
        if opts.online:
            audit(record)
        key, rev = record["id"], record["fix"]["sha"]
        if key in answers or rev in revisions:
            raise ValueError("Repeated identifier or revision")
        revisions.add(rev)
        before, after = (solve(record["spec"], record[r]["witness"]) for r in ("parent", "fix"))
        if before != after:
            raise ValueError(f"Declaration changed for {key}")
        answers[key] = before
    print(json.dumps(answers, sort_keys=True))


if __name__ == "__main__":
    main()
