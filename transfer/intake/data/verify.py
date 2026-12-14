#!/usr/bin/env python3
"""Read only evidence.jsonl. Return scalar observations without running upstream code."""
import hashlib
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def require(condition, info):
    if not condition:
        raise ValueError(info)


def one(text, pattern):
    values = re.findall(pattern, text, flags=re.MULTILINE)
    require(len(values) == 1, ("expected a single match", pattern, len(values)))
    return values[0]


def source_text(row):
    fragments = []
    for file in row["files"]:
        for excerpt in file["excerpts"]:
            text = excerpt["text"]
            require(hashlib.sha256(text.encode()).hexdigest() == excerpt["sha256"], row["id"])
            require(text.count("\n") == excerpt["end"] - excerpt["start"], row["id"])
            fragments.append(text)
    return "\n".join(fragments)


def recover(row):
    text = source_text(row)
    pattern = row["pattern"]
    mode = row["transform"]
    if mode == "unchanged":
        # Check the distribution's startup script on both sides of the edit.
        values = re.findall(pattern, text)
        require(len(values) == 2 and values[0] == values[1], row["id"])
        require(text.count("readFromConfig ${KEY_ENV_LOG_MAX} ${DEFAULT_ENV_LOG_MAX}") == 2,
                row["id"])
        return values[0]
    if mode == "terminal":
        # The builder imports a constant from the implementation of more_like_this.
        refs = re.findall(pattern, text)
        require(len(refs) == 2 and refs[0].endswith(".DEFAULT_MAX_DOC_FREQ"), row["id"])
        require(refs[0].split(".")[0] == Path(row["files"][1]["path"]).stem, row["id"])
        return refs[1]
    value = one(text, pattern)
    if mode == "raw":
        return value
    if mode == "constant":
        return one(text, r"\b" + re.escape(value) + r' = "(\w+)";')
    if mode == "subtype":
        return one(text, r'name = "(\w+)", value = ' + re.escape(value) + r'\.class')
    if mode == "family":
        return one(text, r"case " + re.escape(value) + r":\s+(\w+)HttpClientConfigurations ")
    if mode == "import":
        return one(text, r"import ([\w.]+\." + re.escape(value) + r");")
    if mode == "int":
        return str(int(value))
    if mode == "comma":
        return format(int(value), ",")
    if mode == "product":
        return str(math.prod(map(int, value)))
    if mode == "mib":
        count, remainder = divmod(math.prod(map(int, value)), 1024 ** 2)
        require(remainder == 0, row["id"])
        return str(count) + "Mi"
    if mode == "join":
        require('DATE_FORMAT_STRING + " " + TIME_FORMAT_STRING;' in text, row["id"])
        return " ".join(value)
    if mode == "singular":
        require(value.endswith("S"), row["id"])
        return value[:-1].lower()
    if mode == "lower":
        return value.lower()
    if mode == "hours":
        return value + "h"
    if mode == "minutes":
        return value + "m"
    if mode == "flag":
        return {"true": "1", "false": "0"}[value]
    if mode == "enabled":
        return {"true": "enabled", "false": "disabled"}[value]
    raise ValueError(mode)


def observations():
    data = {}
    for line in (ROOT / "evidence.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        key = row["id"]
        require(key not in data, key)
        data[key] = recover(row)
        require(isinstance(data[key], str) and data[key], key)
    require(len(data) == 78, "incomplete evidence")
    return data


if __name__ == "__main__":
    print(json.dumps(observations(), sort_keys=True))
