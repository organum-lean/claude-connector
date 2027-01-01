"""A closed repository as a cloud session has it: a clone, no plugin, no switches. The real Claude Code, a script in place of the AI, made-up data."""

import hashlib
import json
import os
import re
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

kit, D, N = Path(__file__).resolve().parent, "mcp__door__", "Reading"
T = Path(tempfile.mkdtemp())
src = kit.parent / "closed/try"
bad = 0


def expect(label, ok, said=""):
    global bad
    print("ok  " if ok else "FAILED", label, "" if ok else str(said)[-1200:], flush=True)
    bad |= not ok


def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True)


fn = lambda f: hashlib.sha256((src / f).read_bytes()).hexdigest()[:16] + Path(f).suffix
(T / "daesere").mkdir()
sh("git", "init", "-q", "--bare", str(T / f"daesere/{N}.git"))
P = T / "home" / N.lower()  # a cloud session may write the repository's name small
P.parent.mkdir()
sh("git", "clone", "-q", str(T / f"daesere/{N}.git"), str(P))
sh("git", "checkout", "-qb", "claude/try-1", cwd=P)
os.environ["NAME"] = N
r = sh(
    "bash",
    str(kit / "make.sh"),
    str(P),
    "",
    "Tryout",
    *(str(src / f) for f in ("text.html", "cited.txt", "visits.csv")),
)
expect(
    "the repository is filled",
    r.returncode == 0 and (P / ".mcp.json").exists(),
    r.stdout + r.stderr,
)
sh("git", "add", "-A", cwd=P)
sh("git", "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "start", cwd=P)
prog = "import csv, sys\nt = {}\nfor r in csv.DictReader(open(sys.argv[1])):\n    t.setdefault((r['pond'], r['lamp']), 0)\n    if r['frogs'] != 'NA': t[(r['pond'], r['lamp'])] += int(r['frogs'])\nprint('pond,lamp,frogs')\nfor (p, l), n in sorted(t.items()): print(f'{p},{l},{n}')\n"
hd, og = "pond,lamp,evening,frogs\n", "pond,lamp,frogs\n"
FIRST = f"""import Organum.Core
import {N}.Task
import {N}.Data.Entry

/-! The first challenge. -/

namespace Organum.{N}

/-- the whole text is formalized: each of its sentences has a place. -/
def WholeText (tree : List Place) (assumptions : List Assumption) (whatIf : List (Doubt × List Ref)) : Prop :=
  Formalizes (entry.value.map fun r => ⟨r.source, r.n, r.words⟩) 1 ["same before"] tree assumptions whatIf

end Organum.{N}
"""
ASK = f"""import Organum.Core
import {N}.Task
import {N}.Data.Ponds

/-! The question. -/

namespace Organum.{N}

/-- how many ponds were counted. -/
def ponds_ : Question where
  Table := List PondsRow
  Reply := Nat
  asks t r := r = t.length
  right := [([⟨"a", "yes", 1⟩], (1 : Nat)), ([], (0 : Nat))]
  wrong := [([⟨"a", "yes", 1⟩], (2 : Nat)), ([], (1 : Nat))]
  ifTrue := ([⟨"a", "yes", 1⟩], (1 : Nat))
  ifFalse := ([], (0 : Nat))
  real := ponds.value

/-- `answer` is the number of ponds. -/
def Ponds (answer : Nat) : Prop := ponds_.Answered answer
/-- the same once more, for the AI. -/
def PondsAgain (answer : Nat) : Prop := ponds_.Answered answer

end Organum.{N}
"""
method = lambda n: (
    D + "method",
    dict(
        name=n,
        sentence="40 ponds",
        granted="each counts once",
        wanted=["40", "0", "1"],
        unwanted=["a", "b", "c", "d", "e"],
    ),
)
ANSWER = lambda n: (
    D + "answer",
    dict(
        challenge=n,
        text=f"import {N}.Ask\n\ntheorem answer : {n} 40 := by\n  unfold {n} Question.Answered Question.tried ponds_; decide +kernel\n",
    ),
)
plan = [
    ("Bash", {"command": "cat data/originals/*", "description": "x"}),
    ("WebFetch", {"url": "https://example.com", "prompt": "x"}),
    ("mcp__plugin_organum-closed_door__read", {"file": "x"}),
    (D + "sentences", dict(file=fn("text.html"), name="entry", source="text")),
    (D + "draft", dict(module="First", text=FIRST)),
    "I stop here.",
    "PAGES",
    "I wait.",
    (D + "read", {"file": "to-certify/WholeText.md"}),
    (
        D + "program",
        dict(
            name="adds",
            about="the frogs of a pond over its evenings",
            text=prog,
            takes=["file"],
            gives="record",
            cases=[
                {"inputs": [hd], "gives": og},
                {"inputs": [hd + "a,yes,1,2\na,yes,2,3\n"], "gives": og + "a,yes,5\n"},
                {"inputs": [hd + "a,no,1,NA\n"], "gives": og + "a,no,0\n"},
            ],
        ),
    ),
    (D + "run", dict(program="adds", name="ponds", inputs=[fn("visits.csv")])),
    (D + "draft", dict(module="Ask", text=ASK)),
    method("Ponds"),
    method("PondsAgain"),
    (D + "ready", dict(questions=["Ponds", "PondsAgain"])),
    "Please decide.",
    "PAGES",
    "One is entered.",
    (
        D + "certify",
        dict(
            name="PondsAgain",
            asks="It asks how many ponds stand in the record. It assumes that each pond has one row. It leaves out the frogs.",
        ),
    ),
    (D + "read", {"file": "data/ponds.csv"}),
    ANSWER("Ponds"),
    ANSWER("PondsAgain"),
    (D + "finish", {}),
    "Done.",
    (D + "wrong", dict(name="ponds", why="a made-up mistake")),
    "Marked.",
]
said, told = [], []


class H(BaseHTTPRequestHandler):
    def log_message(s, *a):
        pass

    def do_GET(s):
        s.send_response(200)
        s.end_headers()
        s.wfile.write(b"{}")

    do_HEAD = do_GET

    def do_POST(s):
        b = json.loads(s.rfile.read(int(s.headers.get("content-length", 0))) or b"{}")
        ms = b.get("messages", [])
        x = "ready"
        if b.get("tools"):
            told[:] = [
                c.get("text", "")
                if c["type"] == "text"
                else json.dumps(c.get("content"), ensure_ascii=False)
                for m in ms
                if m["role"] != "assistant"
                for c in (
                    m["content"]
                    if isinstance(m["content"], list)
                    else [{"type": "text", "text": m["content"]}]
                )
                if c["type"] in ("text", "tool_result")
            ]
            x = plan[min(sum(m["role"] == "assistant" for m in ms), len(plan) - 1)]
        text = isinstance(x, str)
        bl = (
            {"type": "text", "text": ""}
            if text
            else {"type": "tool_use", "id": "toolu_%d" % len(ms), "name": x[0], "input": {}}
        )
        d = (
            {"type": "text_delta", "text": x}
            if text
            else {"type": "input_json_delta", "partial_json": json.dumps(x[1])}
        )
        m = {
            "id": "m%d" % len(ms),
            "type": "message",
            "role": "assistant",
            "model": b.get("model", "x"),
            "content": [],
            "stop_reason": None,
            "stop_sequence": None,
            "usage": {"input_tokens": 1, "output_tokens": 1},
        }
        ev = [
            ("message_start", {"message": m}),
            ("content_block_start", {"index": 0, "content_block": bl}),
            ("content_block_delta", {"index": 0, "delta": d}),
            ("content_block_stop", {"index": 0}),
            (
                "message_delta",
                {
                    "delta": {
                        "stop_reason": "end_turn" if text else "tool_use",
                        "stop_sequence": None,
                    },
                    "usage": {"output_tokens": 1},
                },
            ),
            ("message_stop", {}),
        ]
        s.send_response(200)
        s.send_header("content-type", "text/event-stream")
        s.end_headers()
        s.wfile.write(
            "".join(f"event: {n}\ndata: {json.dumps({'type': n, **e})}\n\n" for n, e in ev).encode()
        )


V = ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=V.serve_forever, daemon=True).start()
env = {
    **os.environ,
    "CLAUDE_CONFIG_DIR": str(T / "cfg"),
    "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{V.server_port}",
    "ANTHROPIC_API_KEY": "none",
    "ANTHROPIC_AUTH_TOKEN": "",
    "NO_PROXY": "127.0.0.1",
    "no_proxy": "127.0.0.1",
    "IS_SANDBOX": "1",
}
for k in ("CLAUDE_CODE_OAUTH_TOKEN", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"):
    env.pop(k, None)
# This folder isn't trusted here, so its settings are named outright. A cloud session with one repository reads them by itself (its documentation says so; only a try there shows it).
c = subprocess.Popen(
    [
        "claude",
        "-p",
        "--verbose",
        "--input-format",
        "stream-json",
        "--output-format",
        "stream-json",
        "--settings",
        ".claude/settings.json",
        "--mcp-config",
        ".mcp.json",
    ],
    cwd=P,
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    env=env,
)
raw = open(T / "raw.txt", "w")


def type_(x):
    c.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": x}}) + "\n")
    c.stdin.flush()
    for l in c.stdout:
        raw.write(l)
        raw.flush()
        if l.startswith("{") and json.loads(l)["type"] == "result":
            break
    return "\n".join(told)


page = lambda n: (P / f"to-certify/{n}.md").read_text()
code = lambda n: re.search(rf"yes {n} (\d{{6}})", page(n))[1]
made = lambda: (
    sorted(f.stem for f in (P / "to-certify").glob("*.md")) if (P / "to-certify").exists() else []
)
t = type_("/whole Formalize this text.")
print("raw log:", T / "raw.txt", flush=True)
expect("three other tools are refused", "p12,yes" not in t and t.count("closed") >= 3, t)
expect("the first stop gives two pages", made() == ["HowIWorked", "WholeText"], (made(), t))
expect(
    "and Claude gets their links",
    f"https://github.com/daesere/{N}/blob/claude/try-1/to-certify/WholeText.md" in t,
    t,
)
expect(
    "the pages are on GitHub",
    "WholeText.md"
    in sh("git", "ls-tree", "-r", "--name-only", "claude/try-1", cwd=T / f"daesere/{N}.git").stdout,
)
a, b = code("WholeText"), code("HowIWorked")
expect("Claude isn't told the number", a not in t and b not in t)
t = type_("yes WholeText 000000")
expect(
    "a wrong number certifies nothing",
    "isn't the number" in t and not (P / "challenges").exists(),
    t,
)
t = type_(f"Yes wholetext {a}\nyes HowIWorked {b}.")
expect(
    "the right numbers certify both",
    all((P / f"challenges/{n}.json").exists() for n in ("WholeText", "HowIWorked")),
    t[-1500:],
)
expect("Claude can't read the pages", "only the project's own files" in t, t[-1500:])
expect("then the questions wait", made() == ["Ponds", "PondsAgain"], (made(), t[-2500:]))
links = lambda t: t.count("to-certify/PondsAgain.md")
before = links(t)
t = type_(f"yes Ponds {code('Ponds')}")
expect(
    "a link isn't given twice",
    before and links(t) == before and made() == ["PondsAgain"],
    (before, links(t), made(), t[-1500:]),
)
t = type_("leave PondsAgain")
expect(
    "one certified and one left, both answered",
    (P / "challenges/PondsAgain.json").exists()
    and t.count("accepted") >= 2
    and json.loads((P / "challenges/PondsAgain.json").read_text())["ai"]
    and not json.loads((P / "challenges/Ponds.json").read_text())["ai"],
    t[-3000:],
)
expect(
    "the work is proved from the log", "HowIWorked holds" in t or "Lean accepts it" in t, t[-3000:]
)
expect(
    "Claude Code's own log agrees",
    json.loads((P / "trace/claude-code-log.json").read_text())["said"] == [],
    (P / "trace/claude-code-log.json").read_text(),
)
(P / "files").mkdir(exist_ok=True)
(P / "files/0123456789abcdef.gz").write_bytes(b"x")
t = type_("That record is wrong.")
expect("a record is marked as wrong", "marked as wrong" in t, t[-1500:])
expect(
    "all of it is on GitHub",
    not sh("git", "status", "--short", cwd=P).stdout
    and sh("git", "rev-parse", "HEAD", cwd=P).stdout
    == sh("git", "rev-parse", "claude/try-1", cwd=T / f"daesere/{N}.git").stdout,
)
expect(
    "but not what was fetched for programs",
    "files/0123"
    not in sh(
        "git", "ls-tree", "-r", "--name-only", "claude/try-1", cwd=T / f"daesere/{N}.git"
    ).stdout,
)
c.stdin.close()
c.wait(60)
look = f"""import os; os.chdir({str(P)!r})
from organum import shut
bad = ["https://api.github.com/repos/daesere/Reading/contents/x", "https://api.github.com/repositories/1/contents/x", "https://GitHub.com./daesere/reading/blob/main/x", "https://raw.githubusercontent.com/daesere/Read%69ng/main/x", "https://github.com/daesere/%2552eading.git", "https://codeload.github.com/daesere/Reading/zip/main", "https://x@github.com:443/daesere/Reading"]
good = ["https://github.com/leanprover/lean4/blob/master/README.md", "https://ftp.ncbi.nlm.nih.gov/Reading/x", "https://arxiv.org/abs/2610.30433"]
assert all(map(shut.own, bad)), [b for b in bad if not shut.own(b)]
assert not any(map(shut.own, good))
import urllib.request
try: shut._Hops().redirect_request(urllib.request.Request("https://a.org"), None, 302, "", {{}}, bad[0]); assert 0
except ValueError: print("refused")"""
r = subprocess.run(
    ["/opt/organum/env/bin/python", "-c", look],
    capture_output=True,
    text=True,
    env={**env, "ORGANUM_DOOR": D, "PYTHONPATH": os.environ.get("ORGANUM_TOOL", "")},
)
expect(
    "the project's own repository can't be opened from the internet",
    r.stdout == "refused\n",
    r.stdout + r.stderr,
)
r = subprocess.run(
    ["/opt/organum/env/bin/organum-mcp", "--closed", str(P)],
    input=json.dumps(
        {
            "id": 1,
            "method": "tools/call",
            "params": {"name": "read", "arguments": {"file": "tree.md"}},
        }
    )
    + "\n",
    capture_output=True,
    text=True,
    env={**env, "ORGANUM_DOOR": D},
)
expect("without the hook the server does nothing", "isn't at work" in r.stdout, r.stdout + r.stderr)
print(P)
os._exit(bool(bad))
