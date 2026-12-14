"""Replay static source and fixture checks. Uses neither prompts nor documentation."""
from pathlib import Path
import hashlib
from http import HTTPStatus
import json
import re

HERE = Path(__file__).resolve().parent


def extract(record, rule):
    texts = []
    for snip in record["snippets"]:
        code = snip["text"]
        if hashlib.sha256(code.encode()).hexdigest() != snip["excerpt_sha256"]:
            raise ValueError("Source checksum mismatch")
        texts.append(code)
    body = "\n".join(texts)
    for needle in rule["requires"]:
        if needle not in body:
            raise ValueError(f"Missing source feature {needle!r}")
    matches = re.findall(rule["pattern"], body, re.DOTALL)
    if rule["operation"] == "count":
        return str(len(matches))
    if len(matches) != 1:
        raise ValueError((rule["id"], "Expected one source match", matches))
    value, = matches
    operation = rule["operation"]
    if operation == "length":
        return str(len(value))
    if operation == "second":
        return value[1]
    if operation == "gozero" and value == "int":
        return str(int())
    if operation == "missing_error":
        return "yes" if int(value) != 0 else "no"
    if operation == "fixed" and value == "%.*f":
        return format(10 / 6, ".3f")
    if operation == "is_header":
        return "yes" if value == "Header" else "no"
    if operation == "hexlen":
        return str(int(value) * 2)
    if operation == "exit_success" and value == "EXIT_SUCCESS":
        return "0"
    if operation == "raw_timestamp" and value in {"String", "Unix"}:
        return "yes" if value == "Unix" else "no"
    if operation == "negate_flag":
        name, default = value
        return "--" + name + "=" + str(default != "true").lower()
    if operation == "empty":
        error = "oops"
        result = {"err.Error()": error, '""': ""}[value]
        return "yes" if not result else "no"
    if operation == "http":
        return str(HTTPStatus[value.upper()].value)
    if operation == "identity":
        return value
    if operation == "long":
        return "--" + value
    if operation == "short":
        return "-" + value
    if operation == "lower":
        return value.lower()
    raise ValueError(operation)


def read(name):
    rows = [json.loads(line) for line in (HERE / name).read_text(encoding="utf-8").splitlines()]
    by_id = {row["id"]: row for row in rows}
    if len(by_id) != len(rows):
        raise ValueError(f"Duplicate IDs in {name}")
    return by_id


def derive():
    evidence = read("sources.jsonl")
    rules = read("rules.jsonl")
    if set(rules) != set(evidence):
        raise ValueError("Rule and source IDs disagree")
    return {key: extract(evidence[key], rule) for key, rule in rules.items()}


if __name__ == "__main__":
    print(json.dumps(derive(), sort_keys=True))
