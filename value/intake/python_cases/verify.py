"""Read only implementation evidence. Never execute upstream Python or inspect editor output."""
import argparse
import ast
import hashlib
import json
import re
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent


def one(values):
    value, = values
    return value


def named(node, path):
    for part in filter(None, path.split(".")):
        node = one(x for x in node.body if getattr(x, "name", None) == part)
    return node


def assigned(node, key):
    return one(x for x in node.body if isinstance(x, (ast.Assign, ast.AnnAssign))
               and any(isinstance(t, ast.Name) and t.id == key for t in
                       (x.targets if isinstance(x, ast.Assign) else [x.target])))


def extract(data, spec):
    """Locate the expression by name, without searching for the expected value."""
    text = data.decode("utf-8")
    mode, owner, key = spec
    lines = text.splitlines()
    if mode == "schema":
        n, row = one((i, r) for i, r in enumerate(lines, 1)
                     if r.startswith("- func: " + owner + "("))
        return [[n, row]]
    module = ast.parse(data)
    node = named(module, owner)

    def fragment(obj):
        return [obj.lineno, ast.get_source_segment(text, obj)]

    if mode in ("arg", "constant_arg", "inherited"):
        prefix = []
        if mode == "inherited":
            if any(getattr(s, "name", "") == "__init__" for s in node.body):
                raise ValueError("Constructor no longer inherited")
            base = one(node.bases)
            prefix = [[node.lineno, lines[node.lineno - 1].strip()]]
            node = named(module, base.id + ".__init__")
        args = node.args
        pairs = list(zip((args.posonlyargs + args.args)[-len(args.defaults):],
                         args.defaults)) + list(zip(args.kwonlyargs, args.kw_defaults))
        param, expr = one((a, x) for a, x in pairs if a.arg == key)
        # A complete Python parameter, including the type annotation if any.
        block = ast.copy_location(ast.Name(id=key), param)
        block.end_lineno, block.end_col_offset = expr.end_lineno, expr.end_col_offset
        result = prefix + [fragment(block)]
        if mode == "constant_arg":
            while isinstance(expr, ast.Name):
                s = assigned(module, expr.id)
                result.append(fragment(s))
                expr = s.value
                if len(result) > 6:
                    raise ValueError("Unresolved reference")
        return result
    if mode in ("field", "parameter"):
        return [fragment(assigned(node, key))]
    if mode == "epsilon":
        ret = one(x for x in node.body if isinstance(x, ast.Return))
        return [fragment(ret), fragment(assigned(module, ret.value.id))]
    if mode == "group":
        choice = one(x for x in node.body if isinstance(x, ast.If)
                     and ast.unparse(x.test) == key + " is None")
        return [fragment(choice)]
    if mode == "count":
        branch = one(x for x in node.body if isinstance(x, ast.If)
                     and ast.unparse(x.test) == key + " is None")
        return [fragment(branch)]
    if mode == "fallback":
        get = one(x for x in ast.walk(node) if isinstance(x, ast.Call)
                  and ast.unparse(x.func) == "plot_opts.get" and x.args
                  and isinstance(x.args[0], ast.Constant) and x.args[0].value == key)
        return [fragment(get)]
    raise ValueError(mode)


def solve(spec, records):
    mode, owner, key = spec
    parts = [text for line, text in records]
    if mode == "schema":
        return one(re.findall(r"\b" + re.escape(key) + r"=([^, )]+)", parts[0]))
    if mode == "inherited":
        if not parts.pop(0).startswith("class " + owner + "("):
            raise ValueError(owner)
        mode = "arg"
    if mode in ("arg", "field", "constant_arg", "parameter"):
        symbols = {}
        for line in reversed(parts):
            stmt = ast.parse(line).body[0]
            name = stmt.target if isinstance(stmt, ast.AnnAssign) else one(stmt.targets)
            expr = stmt.value
            if mode == "parameter":
                expr = one(k.value for k in expr.keywords if k.arg == "default")
            symbols[name.id] = symbols[expr.id] if isinstance(expr, ast.Name) else ast.literal_eval(expr)
        return str(symbols[key])
    if mode == "epsilon":
        ret, const = [ast.parse(t).body[0] for t in parts]
        if ret.value.id != one(const.targets).id:
            raise ValueError(key)
        return str(ast.literal_eval(const.value))
    if mode == "fallback":
        return str(ast.literal_eval(ast.parse(parts[0], mode="eval").body.args[1]))
    branch = ast.parse(parts[0]).body[0]
    if ast.unparse(branch.test) != key + " is None":
        raise ValueError(key)
    if mode == "group":
        expr = one(x.value for x in branch.body if isinstance(x, ast.Assign)
                   and one(x.targets).id == key)
        return expr.func.attr.removeprefix("get_")
    if mode == "count":
        sub = one(branch.body)
        if not isinstance(sub.test, ast.Name) or sub.test.id != "normalize":
            raise ValueError("Unexpected normalized-count branch")
        return str(ast.literal_eval(one(sub.body).value))
    raise ValueError(mode)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def audit(row, read):
    """Reacquire both snapshots, verify original bytes and re-extract every witness."""
    for role in ("parent", "fix"):
        rev = row[role]
        doc = read(row["repo"], rev["sha"], row["doc_path"])
        code = read(row["repo"], rev["sha"], row["code_path"])
        if digest(doc) != rev["doc_hash"] or digest(code) != rev["code_hash"]:
            raise ValueError("Changed upstream bytes")
        if digest(doc.splitlines()[rev["doc_line"] - 1]) != rev["claim_hash"]:
            raise ValueError("Changed documentation line")
        if extract(code, row["spec"]) != rev["witness"]:
            raise ValueError("Changed implementation evidence")


def online(repo, sha, path):
    if (not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo)
            or not re.fullmatch("[0-9a-f]{40}", sha)
            or not re.fullmatch(r"[A-Za-z0-9_./-]+", path) or ".." in path):
        raise ValueError("Malformed source identifier")
    url = f"https://raw.githubusercontent.com/{repo}/{sha}/{path}"
    with urllib.request.urlopen(url, timeout=45) as response:
        return response.read()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="reacquire and hash pinned files")
    args = parser.parse_args()
    answers = {}
    seen = set()
    for text in (BASE / "evidence.jsonl").read_text().splitlines():
        row = json.loads(text)
        if args.online:
            from functools import lru_cache
            audit(row, lru_cache(maxsize=4)(online))
        if row["fix"]["sha"] in seen or row["id"] in answers:
            raise ValueError("Duplicate revision or key")
        seen.add(row["fix"]["sha"])
        parent, fix = (solve(row["spec"], row[r]["witness"]) for r in ("parent", "fix"))
        if parent != fix:
            raise ValueError("Behavior changed in the documentation patch")
        answers[row["id"]] = parent
    print(json.dumps(answers, sort_keys=True))


if __name__ == "__main__":
    main()
