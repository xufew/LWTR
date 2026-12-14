"""Generate all ordered tasks offline and validate exported replies."""
from design import (ROOT, METHODS, read, digest, encode, keep, load_cards, edits, panel, assemble)
import scorer


def judges(packets):
    jobs = []
    for p in packets:
        c = dict(original=p["original"],corrected=p["published"],target_index=p["marked_passage"]-1,
                 task=p["obligation"])
        variant, packet = scorer.visible(c,p["candidate"])
        for method in METHODS:
            jobs.append(dict(job_id="j-"+digest(["judge-1214",method,p["id"]])[:24],
                             uid=p["id"],method=method,variant=variant,packet=packet,
                             messages=scorer.messages(variant,method,packet),
                             wire=dict(model="glm-5.2",temperature=0,max_tokens=3200,
                                       enable_thinking=False,stream=False)))
    return sorted(jobs,key=lambda j:j["job_id"])


def hashed(jobs):
    return [dict(job_id=j["job_id"],request_sha256=digest(dict(j["wire"],messages=j["messages"])))
            for j in jobs]


def manifest(phase,jobs):
    paths = ["intake/cards.jsonl","design.py","sessions.py","scorer.py","three.py","PROTOCOL.md","READING.md"]
    if phase == "judge":
        paths += ["edit.replies.json","selection.json","blind/A.jsonl","blind/B.jsonl","edit.freeze.json"]
    return dict(phase=phase,files={p:digest((ROOT/p).read_bytes()) for p in paths},requests=hashed(jobs))


def verify(phase,jobs):
    frozen = read(phase+".freeze.json")
    if frozen["manifest"] != manifest(phase,jobs):
        raise ValueError("Manifest drift")
    replies = read(phase+".replies.json")
    for r,h in zip(replies,hashed(jobs),strict=True):
        if (not all(r[k]==v for k,v in h.items()) or not 1<=len(r["attempts"])<=3 or
                any(a["started"] < frozen["utc"] for a in r["attempts"]) or
                not all(a["rate_limited"] for a in r["attempts"][:-1]) or
                r["attempts"][-1]["status"] != r["status"]):
            raise ValueError("Unbound attempt")
    return replies


def prepare():
    cards = load_cards()
    jobs = edits(cards)
    replies = verify("edit",jobs)
    rows,docs = assemble(cards,jobs,replies)
    pairs,chosen,packets = panel(cards,rows,docs)
    keep("selection.json",dict(rows=rows,documents=docs,pairs=pairs,chosen=chosen))
    (ROOT/"blind").mkdir(exist_ok=True)
    for reader in ("A","B"):
        ordered = sorted(packets,key=lambda p:digest(["order",reader,p["id"]]))
        keep(f"blind/{reader}.jsonl",b"".join(encode(p)+b"\n" for p in ordered))
    return rows,docs,pairs,chosen,packets
