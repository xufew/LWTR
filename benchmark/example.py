"""An input-only publisher-match baseline. Copy just this script and the exported JSONL."""
import json
import sys

with open(sys.argv[1], encoding="utf-8") as data, open(sys.argv[2], "x", encoding="utf-8") as out:
    for line in data:
        item = json.loads(line)
        doc = item["candidate"]
        if doc == item["evidence"]["published"]:
            grade = "pass"
        elif doc == item["original"]:
            grade = "fail"
        else:
            grade = "unknown"
        print(json.dumps(dict(id=item["id"], repair=grade, joint=grade)), file=out)
