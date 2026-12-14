"""Derive answers from implementation excerpts and recorded stdout, offline.

No case answer or documentary change text enters the computation. Pass
--live-jq to require byte-identical stdout from the five built-in probes.
"""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def load(name):
    rows = [json.loads(line) for line in (HERE / name).read_text(encoding="utf-8").splitlines()]
    out = {r["id"]: r for r in rows}
    if len(out) != len(rows):
        raise ValueError(f"duplicate ID in {name}")
    return out


def checked(text, expected):
    if sha256(text.encode("utf-8")).hexdigest() != expected:
        raise ValueError("source excerpt or output checksum failed")
    return text


def pick(pattern, text):
    found = re.findall(pattern, text, re.S)
    if len(found) != 1:
        raise ValueError(f"expected a single match for {pattern!r}, got {found!r}")
    return found[0]


# Literal, reviewed filters only. No code from the input files is executed.
JQ = {
    "zero": (["-cn", '"x" * 0'], ""),
    "stream": (["-c", "--stream", "."], '[[],"a",["b"]]\n'),
    "unique": (["-c", "unique_by(length)"], '["chunky","bacon","kitten","cicada","asparagus"]\n'),
    "suffix": (["-c", '[.[]|endswith("foo")]'], '["foobar","barfoo"]\n'),
    "update": (["-c", "(.a += length) | .a"], '{"a":5,"b":2}\n'),
}


def derive(live=False):
    sources = load("sources.jsonl")
    logs = load("jq_runs.jsonl")
    raw = {}
    for key, record in sources.items():
        raw[key.removeprefix("cli_")] = "\n".join(
            checked(chunk["text"], chunk["excerpt_sha256"]) for chunk in record["snippets"]
        )

    def read(key, pattern):
        return pick(pattern, raw[key])

    def require(key, *parts):
        if not all(part in raw[key] for part in parts):
            raise ValueError(f"unexpected code in {key}")

    out = {}
    out["fd_dir"] = read("fd_dir", r'"d" \| "(\w+)" => file_types.directories = true')
    out["fd_link"] = read("fd_link", r'"(.)" \| "symlink" => FileType::SymLink')
    template, expected = read("fd_brace", r'vec!(\[.*?\]).*?vec!(\[.*?\])')
    out["fd_brace"] = json.loads(template)[json.loads(expected).index("{")]
    require("fd_case", "pattern_has_uppercase_char(pattern)", "expr_has_uppercase_char(&expr)",
            "chars.iter().any(|c| c.is_uppercase())")
    out["fd_case"] = "yes" if any(c.isupper() for c in "ABC") else "no"
    require("fd_threads", "available_parallelism()", ".min(limit)")
    limit = int(read("fd_threads", r"let limit = NonZeroUsize::new\((\d+)\)"))
    out["fd_threads"] = min(128, limit)
    out["fd_msrv"] = read("fd_msrv", r'rust-version = "([.\d]+)"')

    out["ripgrep_engine"] = read("ripgrep_engine", r'"([\w-]+)" => EngineChoice::Auto')
    out["ripgrep_separator"] = read("ripgrep_separator", r'None => b"(.)"')
    out["ripgrep_without"] = read("ripgrep_without", r'cmd.arg\("([^"]+)"\)')
    expected = read("ripgrep_heading", r'let expected = "(.*?)";')
    out["ripgrep_heading"] = expected.count("sherlock")
    start, end = read("ripgrep_boundary", r'Look::WordStart(\w*?)Unicode.*?Look::WordEnd(\w*?)Unicode')
    if start != end:
        raise ValueError("nonuniform boundary kinds")
    out["ripgrep_boundary"] = start.lower() or "full"
    require("ripgrep_count", "non_matching.contains(self.line_terminator().as_byte())",
            "return false;", "searcher.multi_line_with_matcher(&self.matcher)")
    # The literal a cannot span LF, so the non-multiline increment applies.
    step = int(read("ripgrep_count", r"else \{\s*self.match_count \+= (\d+);"))
    out["ripgrep_count"] = step * sum("a" in line for line in "aa\n".splitlines())

    outputs = {}
    for key, (argv, stdin) in JQ.items():
        row = logs["cli_jq_" + key]
        if (row["arguments"], row["stdin"]) != (argv, stdin):
            raise ValueError(f"inconsistent jq input in {key}")
        output = checked(row["stdout"], row["stdout_sha256"])
        if live:
            result = subprocess.run(["jq", *argv], input=stdin.encode(), capture_output=True,
                                    check=True, timeout=10)
            if result.stdout != output.encode():
                raise ValueError(f"observed different jq output in {key}")
        outputs[key] = [json.loads(line) for line in output.splitlines()]
    out["jq_zero"] = {str: "string", type(None): "null"}[type(outputs["zero"][0])]
    leaf, = [v for v in outputs["stream"] if len(v) == 2 and v[1] == "b"]
    out["jq_stream"] = leaf[0][0]
    out["jq_unique"] = outputs["unique"][0][0]
    out["jq_suffix"] = len(outputs["suffix"][0])
    out["jq_update"] = outputs["update"][0]
    out["jq_time"] = read("jq_time", r'strptime\([^)]*\)\|(\w+);')

    for key, field in [("bucket", "DirectoryBucket"), ("crypt", "DirectoryNameEncryption"),
                       ("space", "CacheMinFreeSpace")]:
        value = read("rclone_" + key, field + r'\s+\S+\s+`config:"(\w+)"')
        if key == "space":
            old, new = read("rclone_space", r'ReplaceAll\(o.Name, "(.)", "(.)"\)')
            value = "--" + value.replace(old, new)
        out["rclone_" + key] = value
    out["rclone_root"] = read("rclone_root", r'root := pop\("(\w+)"\)')
    require("rclone_delete", "c.DeleteMode = DeleteModeDefault")
    out["rclone_delete"] = read("rclone_delete", r'DeleteModeDefault = DeleteMode(\w+)').lower()
    require("rclone_cutoff", "minCopySize := fs.SizeSuffixBase", "if cs < minCopySize")
    # Go iota starts at zero on the first line inside a const block.
    base, mult = read("rclone_cutoff", r'const \(\s*SizeSuffixBase SizeSuffix = (\d+) << \(iota \* (\d+)\)')
    out["rclone_cutoff"] = int(base) << (0 * int(mult))

    require("curl_rate", "else if(denominator > numerator)", "err = PARAM_NUMBER_TOO_LARGE;")
    maximum = read("curl_rate", r"case 's':.*?numerator = (\d+);")
    out["curl_rate"] = "no" if 1001 > int(maximum) else "yes"
    require("curl_timing", '"time_posttransfer"', "writeTime", "secs, us")
    divisor = read("curl_timing", r"secs = us / (\d+);")
    out["curl_timing"] = {1:"microseconds", 1000:"milliseconds", 1000000:"seconds"}[int(divisor)]
    require("curl_mime", "contenttype = HTTPPOST_CONTENTTYPE_DEFAULT;")
    out["curl_mime"] = read("curl_mime", r'HTTPPOST_CONTENTTYPE_DEFAULT "([^"]+)"')
    out["curl_download"] = read("curl_download", r'CURLINFO_SIZE_DOWNLOAD\s+= CURLINFO_(\w+)').lower()
    out["curl_share"] = read("curl_share", r'CURLSHOPT_SHARE:.*?va_arg\(param, (\w+)\)')
    out["curl_callback"] = read("curl_callback", r'typedef (\w+) \(\*curl_xferinfo_callback\)')
    answers = {"cli_" + k: str(v) for k, v in out.items()}
    if set(answers) != set(sources) or len(logs) != len(JQ):
        raise ValueError("inconsistent case set")
    return answers


if __name__ == "__main__":
    print(json.dumps(derive("--live-jq" in sys.argv), sort_keys=True))
