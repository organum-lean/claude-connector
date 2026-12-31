"""One correction to finished work, in a new session. A script types for the person: it leaves every question to Claude, so no person certifies anything. The last message goes to a file."""
import json, os, subprocess, sys, threading, time
from pathlib import Path
conn, model, prompt, out = sys.argv[1:]
P, start = Path.cwd(), time.time()
c = subprocess.Popen(["claude", "-p", "--model", model, "--verbose", "--input-format", "stream-json", "--output-format", "stream-json", "--setting-sources", "project,local", "--plugin-dir", conn, "--plugin-dir", conn + "/closed"], cwd=P, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
threading.Timer(45 * 60, c.kill).start()
steps = lambda: [json.loads(l) for l in (P / "trace/trace.jsonl").read_text(encoding="utf-8").splitlines()]
before, cost = len(steps()), None
def type_(x):
    global cost
    print(">>>", x[:300], flush=True); c.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": x}}) + "\n"); c.stdin.flush()
    for l in c.stdout:
        if not l.startswith("{"): print("RAW", l.strip()[:300]); continue
        d = json.loads(l)
        if d["type"] in ("assistant", "user") and isinstance(d["message"]["content"], list):
            for b in d["message"]["content"]:
                if b["type"] == "tool_use": print("  uses", b["name"].rsplit("__", 1)[-1], json.dumps(b["input"], ensure_ascii=False)[:200], flush=True)
                if b["type"] == "tool_result": print("    gets", " ".join(str(b["content"]).split())[:240], flush=True)
        if d["type"] == "result": cost = d.get("total_cost_usd"); print("ends:", str(d.get("result"))[:400], flush=True); return str(d.get("result"))
    print("Claude Code ended"); sys.exit(1)
def waiting():
    s = steps(); last = max((int(e["asked"]) for e in s if e["door"] == "list"), default=0); done = {e["asked"] for e in s if e["door"] in ("certified", "left")}
    return [e["asked"] for e in s if e["door"] == "listed" and e.get("about") == str(last) and e["asked"] not in done]
said, stops = type_(prompt), 0
for _ in range(4):
    if not waiting(): break
    stops += 1; type_("/organum-closed:leave all"); said = type_("I left them to you. Go on.")
Path(out).write_text(said, encoding="utf-8")
new = steps()[before:]; many = lambda d: sum(e["door"] == d for e in new)
c.stdin.close(); c.wait(120)
print(f"done in {int(time.time() - start)} s, ${cost}; stops for the person {stops}, certified {many('certified')}, records marked wrong {many('wrong')}, answers accepted {many('accepted')}, steps {len(new)}", flush=True); os._exit(0)
