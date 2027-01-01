"""A try with three made-up papers and signed-in Claudes: one that leads, and one for each paper. This script types what a person would type, so its certifications mean nothing. Never use it on real data."""

import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

P, model, start = Path.cwd(), sys.argv[1], time.time()
TEXT = "https://raw.githubusercontent.com/organum-lean/claude-connector/claude/project-thread-5n5fc2/cloud/team/try/text.html"
PROMPT = f"""/whole Formalize this whole made-up text, and everything that its number for a lamp of 12 lux rests on: {TEXT}

Give every paper in the tree an AI of its own, also this text. Each starts without knowing what the others did, works on that one paper only, and passes on only what Lean can check. Make this part of what I certify, so that a tree made any other way is refused.

Give every sentence of the text a place. Follow the number down through the cited papers, only where one really uses the other, until you reach measurements. At most three steps deep.

At each step, work the number out again from the step below, with the same data as the paper. Pass your own number and its uncertainty up, not the printed one, and show me both. If a number can't be worked out again, say so and name it as an assumption.

Wherever one paper uses another's result, say what must be true for the two to fit together, and name it as an assumption. Show me what follows if each assumption is true, and what changes if it is false.

I certify only the first challenge. Every question after it is checked and certified by an AI that did none of the work, before any value is shown. Nobody else reads them, so tell me what it objected to. If something can't be done, say so and go on with the rest."""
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
        "--settings",
        ".claude/settings.json",
        "--mcp-config",
        ".mcp.json",
        "--strict-mcp-config",
    ],
    cwd=P,
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    encoding="utf-8",
)
threading.Timer(100 * 60, c.kill).start()
raw = open(P.parent / f"{P.name}.jsonl", "w", encoding="utf-8")


def say(x):
    print(f"[{int(time.time() - start) // 60}:{int(time.time() - start) % 60:02d}] {x}", flush=True)


def type_(x):
    say(">>> " + x[:300])
    c.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": x}}) + "\n")
    c.stdin.flush()
    for l in c.stdout:
        raw.write(l)
        raw.flush()
        if not l.startswith("{"):
            say("RAW " + l.strip()[:300])
            continue
        d = json.loads(l)
        who = "worker " if d.get("parent_tool_use_id") else ""
        if d["type"] == "system" and d.get("subtype") == "init" and not hasattr(type_, "told"):
            type_.told = say(
                f"model {d.get('model')}, servers {[(s['name'], s['status']) for s in d.get('mcp_servers', [])]}, agents {d.get('agents')}"
            )
        if d["type"] in ("assistant", "user") and isinstance(d["message"]["content"], list):
            for b in d["message"]["content"]:
                if b["type"] == "tool_use":
                    say(
                        f"  {who}uses "
                        + b["name"].rsplit("__", 1)[-1]
                        + " "
                        + json.dumps(b["input"], ensure_ascii=False)[:200]
                    )
                if b["type"] == "tool_result":
                    t = (
                        b["content"]
                        if isinstance(b["content"], str)
                        else " ".join(x.get("text", "") for x in b["content"] or [])
                    )
                    say(f"    {who}gets " + " ".join(t.split())[:260])
        if d["type"] == "result":
            say(
                "ends: "
                + str(d.get("result"))[:3000]
                + f"  (cost as counted ${d.get('total_cost_usd')})"
            )
            return
    say("Claude Code ended")
    sys.exit(1)


steps = lambda: (
    [json.loads(l) for l in (P / "trace/trace.jsonl").read_text(encoding="utf-8").splitlines()]
    if (P / "trace/trace.jsonl").exists()
    else []
)
over = lambda: any(e["door"] == "accepted" and e["asked"] == "OneWorkerEach" for e in steps())
type_(PROMPT)
for turn in range(12):
    if over():
        break
    pages = (
        {f.stem: f.read_text(encoding="utf-8") for f in sorted((P / "to-certify").glob("*.md"))}
        if (P / "to-certify").exists()
        else {}
    )
    if not pages:
        type_("Go on until `finish` is done, or say what stands in the way.")
        continue
    yes = {n: re.search(rf"yes {n} \d{{6}}", t)[0] for n, t in pages.items()}
    only = [n for n, t in pages.items() if "Only you can certify" in t]
    lines = [yes[n] for n in only] or [next(iter(yes.values()))]
    type_("\n".join(lines + (["leave all"] if not only and len(yes) > 1 else [])))
c.stdin.close()
try:
    c.wait(120)
except subprocess.TimeoutExpired:
    c.kill()
say("Accepted: " + ", ".join(e["asked"] for e in steps() if e["door"] == "accepted"))
say(f"{len(steps())} steps, {sum(e['door'] == 'begins' for e in steps())} workers")
if (P / "trace/claude-code-log.json").exists():
    say(
        "Claude Code's own log: "
        + (P / "trace/claude-code-log.json").read_text(encoding="utf-8")[-700:]
    )
print(
    (P / "tree.md").read_text(encoding="utf-8")
    if (P / "tree.md").exists()
    else "NO TREE was accepted",
    flush=True,
)
os._exit(0)
