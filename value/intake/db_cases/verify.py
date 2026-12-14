#!/usr/bin/env python3
"""Recover scalars offline solely from the pinned implementation/fixture excerpts."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def require(condition, label):
    if not condition:
        raise ValueError(label)


def one(text, pattern):
    values = re.findall(pattern, text, flags=re.MULTILINE)
    require(len(values) == 1, ("expected unique match", pattern, len(values)))
    return values[0]


def catalog(text, key):
    return one(text, key + r" => '\{([^}]+)\}'").split(",")


def pg_output(text, name):
    names = catalog(text, "proargnames")
    types = catalog(text, "proallargtypes")
    i = names.index(name)
    require(catalog(text, "proargmodes")[i] == "o", name)
    return types[i]


def sql_type(name):
    return {"int2": "smallint", "int4": "integer", "int8": "bigint",
            "float4": "real", "float8": "double precision", "bool": "boolean"}[name]


def initial(text, name):
    return one(text, r"\b" + re.escape(name) + r'\s*=\s*"?(\w+)')


def sql_flag(text, field):
    constant = one(text, "Name: " + field + r", Value: BoolToOnOff\((\w+)\)")
    return {"true": "ON", "false": "OFF"}[initial(text, constant)]


def json_type(text):
    quoted, conversion = one(text, r'"cursor_position", (true|false), "(%[diu])"')
    require("appendJSONKeyValue(buf, key, value, escape_key);" in text, "flag propagation")
    require("appendStringInfoString(buf, value);" in text, "unescaped token")
    token = conversion % 1
    parsed = json.loads(json.dumps(token) if quoted == "true" else token)
    return {int: "number", str: "string"}[type(parsed)]


def recover(records):
    data = {}
    for row in records:
        chunks = []
        for source in row["files"]:
            for excerpt in source["excerpts"]:
                text = excerpt["text"]
                require(hashlib.sha256(text.encode()).hexdigest() == excerpt["sha256"], row["id"])
                require(text.count("\n") == excerpt["end"] - excerpt["start"], row["id"])
                chunks.append(text)
        require(row["id"] not in data, "duplicate record")
        data[row["id"]] = "\n".join(chunks)

    out = {}
    for key, s in data.items():
        if key == "db_pg01":
            require(r"SELECT bit_count('\x1234567890'::bytea);" in s, "regression query")
            value = one(s, r"^-+\n +(\d+)\n\(1 row\)")
        elif key == "db_pg02":
            value = sql_type(pg_output(s, "num_mxids"))
        elif key == "db_pg03":
            function = one(s, r"SELECT \* FROM (\w+)\(\)")
            require(one(s, r"proname => '(\w+)'") == function, "view binding")
            value = pg_output(s, "size")
        elif key == "db_pg04":
            value = one(s, r"name => 'data_checksums', type => '(\w+)'")
        elif key == "db_pg05":
            token = one(s, r"classId = (\w+);\s+referenced.objectId = partcollation\[i\]")
            value = one(s, r"CATALOG\((\w+),\d+," + token + r"\)")
        elif key == "db_pg06":
            value = sql_type(one(s, r"OUT jit_generation_time (\w+)"))
        elif key == "db_pg07":
            value = one(s, r"(\w+)\s+call_cntr;")
        elif key == "db_pg08":
            value = one(s, r"(\w+)\s+bgw_notify_pid;")
        elif key == "db_pg09":
            value = json_type(s)
        elif key == "db_pg10":
            modes = catalog(s, "proargmodes")
            names = catalog(s, "proargnames")
            value = [n for n, mode in zip(names, modes) if mode == "i"][3]
        elif key == "db_pg11":
            value = catalog(s, "proargnames")[6]
        elif key in {"db_sr01", "db_sr02"}:
            value = one(s, r'CONF_m?Int32\(\w+, "(-?\d+)"\)')
        elif key == "db_sr03":
            field = one(s, r"setSchema_sample_file_count\((\w+)\)")
            value = initial(s, initial(s, field))
        elif key == "db_sr04":
            value = initial(s, "enableScanDataCache")
        elif key == "db_sr05":
            count = int(initial(s, initial(s, "maxBatchRows")))
            factor = int(one(s, r"currentTotalRows > maxBatchRows \* (\d+)"))
            value = str(count * factor)
        elif key == "db_sr06":
            value = one(s, r"analyzeBooleanProp\(properties, [\w.]+,\s+(true|false)\)")
            require(one(s, r'getOrDefault\([\w.]+, "(true|false)"\)') == value, "parser mismatch")
        elif key == "db_sr07":
            require('"TIMESTAMPDIFF"' in s and "node.setType(fn.getReturnType());" in s,
                    "function resolution")
            suffix = one(s, r'node.getTimeUnitIdent\(\), "(\w+)"')
            name = ("DAY" + "S_" + suffix).lower()
            value = one(s, "'" + name + r"', True, False, '(\w+)', \['DATETIME', 'DATETIME'\]")
        elif key == "db_sr08":
            value = initial(s, "cboMaterializedViewRewriteRelatedMVsLimit")
        elif key == "db_td01":
            value = initial(s, one(s, r"Name: WaitTimeout, Value: strconv.FormatInt\((\w+),"))
        elif key == "db_td02":
            value = sql_flag(s, "TiDBEnablePlanReplayerCapture")
        elif key == "db_td03":
            value = initial(s, one(s, r"ChecksumTableConcurrency:\s+(\w+),"))
        elif key == "db_td04":
            value = initial(s, one(s, r"vVal = variable\.(\w+)"))
        elif key == "db_td05":
            value = sql_flag(s, "TiDBPersistAnalyzeOptions")
        elif key == "db_td06":
            algorithm = one(s, r"DuplicateResolution:\s+(\w+),")
            value = one(s, r"case " + algorithm + r':\s+return "(\w+)"')
        elif key == "db_td07":
            require("DefaultTiKVClient()" in s, "client constructor")
            value = one(s, r"GrpcConnectionCount:\s+(\d+),")
        elif key == "db_td08":
            value = one(s, r"TCPKeepAlive:\s+(true|false),")
        elif key == "db_td09":
            value = initial(s, one(s, r"vVal = strconv.Itoa\(variable\.(\w+)\)"))
        elif key == "db_td10":
            value = one(s, r"StatsLoadConcurrency:\s+(\d+),")
        elif key == "db_td11":
            version = one(s, r"client-go/v2 v[\w.-]+-([a-f0-9]{12})")
            dependency = [f["sha"] for r in records if r["id"] == key
                          for f in r["files"] if f["repo"] == "tikv/client-go"]
            require(len(dependency) == 1 and dependency[0].startswith(version), "module pin")
            value = one(s, r"CommitterConcurrency:\s+(\d+),")
        else:
            raise ValueError(key)
        out[key] = value
    require(len(out) == 30, "incomplete source set")
    return out


if __name__ == "__main__":
    rows = [json.loads(line) for line in (ROOT / "evidence.jsonl").read_text(encoding="utf-8").splitlines()]
    print(json.dumps(recover(rows), sort_keys=True))
