"""The try, by itself: a signed-in Claude does the work in the closed project, and this script types what a person would type. So the certifications in it are a script's and mean nothing. Made-up data only."""

import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

conn, model, prompt = sys.argv[1:]
P, start, LIMIT = Path.cwd(), time.time(), 75 * 60
c = subprocess.Popen(
    [
        "claude",
        "-p",
        "--model",
        model,
        "--verbose",
        "--input-format",
        "stream-json",
        "--output-format",
        "stream-json",
        "--setting-sources",
        "project,local",
        "--plugin-dir",
        conn,
        "--plugin-dir",
        conn + "/closed",
    ],
    cwd=P,
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    encoding="utf-8",
)
threading.Timer(LIMIT, c.kill).start()


def say(x):
    print(f"[{int(time.time() - start) // 60}:{int(time.time() - start) % 60:02d}] {x}", flush=True)


def type_(x):
    say(">>> " + x[:200])
    c.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": x}}) + "\n")
    c.stdin.flush()
    for l in c.stdout:
        if not l.startswith("{"):
            say("RAW " + l.strip()[:300])
            continue
        d = json.loads(l)
        if d["type"] == "system" and d.get("subtype") == "init" and not hasattr(type_, "told"):
            type_.told = say(
                f"model {d.get('model')}, servers {[(s['name'], s['status']) for s in d.get('mcp_servers', [])]}"
            )
        if d["type"] in ("assistant", "user") and isinstance(d["message"]["content"], list):
            for b in d["message"]["content"]:
                if b["type"] == "tool_use":
                    say(
                        "  uses "
                        + b["name"].rsplit("__", 1)[-1]
                        + " "
                        + json.dumps(b["input"], ensure_ascii=False)[:160]
                    )
                if b["type"] == "tool_result":
                    t = (
                        b["content"]
                        if isinstance(b["content"], str)
                        else " ".join(x.get("text", "") for x in b["content"])
                    )
                    say("    gets " + " ".join(t.split())[:220])
        if d["type"] == "result":
            say(
                "ends: "
                + str(d.get("result"))[:1500]
                + f"  (cost as counted ${d.get('total_cost_usd')})"
            )
            return str(d.get("result"))
    say("Claude Code ended")
    sys.exit(1)


def steps():
    return (
        [json.loads(l) for l in (P / "trace/trace.jsonl").read_text(encoding="utf-8").splitlines()]
        if (P / "trace/trace.jsonl").exists()
        else []
    )


def certify(name):
    said = type_(f"/organum:certify {name}")
    for _ in range(8):
        m = re.search(r"PART (\d+) OF (\d+)", said)
        if not m or m[1] == m[2]:
            break
        said = type_(f"/organum:certify {name} next")
    return "certified by" in type_(f"/organum:certify {name} yes")


def first(also=()):
    for f in sorted((P / P.name).glob("*.lean")):
        if (
            f.stem not in ("Task", "Workflow")
            and (
                m := re.search(
                    r"(?m)^def (\w+)(?:(?!^def )[\s\S])*?\bFormalizes\b",
                    f.read_text(encoding="utf-8"),
                )
            )
            and m[1] not in also
        ):
            return m[1]


type_(prompt)
for _ in range(3):
    if first():
        break
    type_("go on")
if not first() or not certify(first()) or not certify("HowIWorked"):
    say("STOPPED: the first challenge couldn't be certified")
    sys.exit(1)
type_("I certified both. Go on.")


def waiting():
    s = steps()
    last = max((int(e["asked"]) for e in s if e["door"] == "list"), default=0)
    done = {e["asked"] for e in s if e["door"] == "certified"}
    return [
        e["asked"]
        for e in s
        if e["door"] == "listed" and e.get("about") == str(last) and e["asked"] not in done
    ]


for turn in range(8):
    if (P / "tree.md").exists() and any(
        e["door"] == "accepted" and e["asked"] == "HowIWorked" for e in steps()
    ):
        break
    done = {f.stem for f in (P / "challenges").glob("*.json")}
    if new := first(done):
        certify(new)  # a first challenge that was written anew: only a person certifies it
    if w := waiting():
        if not any(e["door"] == "left" for e in steps()):
            certify(w[0])
        if len(w) > 1 or turn:
            type_("/organum-closed:leave all")
        type_("I decided about all of them. Go on.")
    else:
        type_("Go on until `finish` is done, or say what stands in the way.")
c.stdin.close()
c.wait(120)
say("Doors used: " + ", ".join(sorted({e["door"] for e in steps()})))
say("Challenges: " + ", ".join(f.stem for f in sorted((P / "challenges").glob("*.json"))))
if (P / "trace/claude-code-log.json").exists():
    say(
        "Claude Code's own log: "
        + (P / "trace/claude-code-log.json").read_text(encoding="utf-8")[:600]
    )
print(
    (P / "tree.md").read_text(encoding="utf-8")
    if (P / "tree.md").exists()
    else "NO TREE was accepted",
    flush=True,
)
os._exit(0)
