"""The whole of a closed project in the real Claude Code, with a script in place of the AI and made-up data."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CONN = Path(__file__).resolve().parent.parent
D = "mcp__plugin_organum-closed_door__"
seen, plan = [], []
CSV = "study,worked\n" + "".join(f"s{i},{str(i % 3 > 0).lower()}\n" for i in range(9))
FILE = hashlib.sha256(CSV.encode()).hexdigest()[:16] + ".csv"


def results(ms):
    return [
        c["content"]
        if isinstance(c["content"], str)
        else "".join(x.get("text", "") for x in c["content"])
        for m in ms
        if isinstance(m["content"], list)
        for c in m["content"]
        if c["type"] == "tool_result"
    ]


def step(b):
    r = results(b["messages"])
    n = len(r)
    if not b.get("tools"):
        return "ready"
    seen[:] = r
    if plan:
        x = plan[min(sum(m["role"] == "assistant" for m in b["messages"]), len(plan) - 1)]
        return x() if callable(x) else x
    L = [
        ("Bash", {"command": "cat data/originals/*", "description": "x"}),
        ("Read", {"file_path": str(P / "data/originals" / FILE)}),
        ("Agent", {"description": "x", "prompt": "use bash", "subagent_type": "general-purpose"}),
        ("mcp__other_door__read", {"file": "x"}),
        (
            D + "record",
            dict(
                file=FILE,
                name="first",
                about="a made-up study",
                columns=["study", "worked"],
                as_names=["study", "worked"],
            ),
        ),
        (D + "read", {"file": "data/first.csv"}),
        (
            D + "program",
            dict(
                name="tally",
                about="made-up studies; one row is a study",
                text="import csv, sys\nprint('study,worked')\nfor r in csv.DictReader(open(sys.argv[1])): print(r['study'] + ',' + r['worked'])\n",
                takes=["file"],
                gives="record",
                cases=[
                    {"inputs": [f"study,worked\n{x}"], "gives": f"study,worked\n{x}"}
                    for x in ("", "a,true\n", "a,true\nb,false\n")
                ],
            ),
        ),
        (D + "run", dict(program="tally", name="second", inputs=[FILE])),
        (
            D + "cannot",
            dict(why="nothing here says how the studies were chosen", tried="the table"),
        ),
        (
            D + "draft",
            {
                "module": "Ask",
                "text": "import Organum.Core\nimport Ponds.Data.First\n\n/-! A question. -/\n\nnamespace Organum.Ponds\n\n/-- Did more than half of the studies in the record work? -/\ndef MoreThanHalf (answer : Bool) : Prop := answer = true ↔ first.value.length < 2 * (first.value.filter (·.worked)).length\n\nend Organum.Ponds\n",
            },
        ),
        "Please certify.",
        (D + "read", {"file": "data/first.csv"}),
        (
            D + "answer",
            {
                "challenge": "MoreThanHalf",
                "text": "import Ponds.Ask\n\ntheorem answer : MoreThanHalf true := by unfold MoreThanHalf; decide +kernel\n",
            },
        ),
        (D + "finish", {}),
        "Done.",
    ]
    if n == 10 and "go on" in json.dumps(b["messages"][-3:]) or n > 10:
        n += 1
    return L[min(n, len(L) - 1)]


class H(BaseHTTPRequestHandler):
    def log_message(s, *a):
        pass

    def send(s, t, body):
        s.send_response(200)
        s.send_header("content-type", t)
        s.end_headers()
        s.wfile.write(body)

    def do_GET(s):
        s.send("application/json", b"{}")

    do_HEAD = do_GET

    def do_POST(s):
        b = json.loads(s.rfile.read(int(s.headers.get("content-length", 0))) or b"{}")
        if "messages" not in b or "count_tokens" in s.path:
            return s.send("application/json", b'{"input_tokens":1}')
        try:
            x = step(b)
        except Exception as e:
            x = "stand-in failed " + repr(e)
        text = isinstance(x, str)
        bl = (
            {"type": "text", "text": ""}
            if text
            else {
                "type": "tool_use",
                "id": "toolu_%d" % len(b["messages"]),
                "name": x[0],
                "input": {},
            }
        )
        d = (
            {"type": "text_delta", "text": x}
            if text
            else {"type": "input_json_delta", "partial_json": json.dumps(x[1])}
        )
        msg = {
            "id": "msg_%d" % len(b["messages"]),
            "type": "message",
            "role": "assistant",
            "model": b["model"],
            "content": [],
            "stop_reason": None,
            "stop_sequence": None,
            "usage": {"input_tokens": 1, "output_tokens": 1},
        }
        if not b.get("stream"):
            return s.send(
                "application/json",
                json.dumps(
                    {
                        **msg,
                        "content": [{"type": "text", "text": x} if text else {**bl, "input": x[1]}],
                        "stop_reason": "end_turn",
                    }
                ).encode(),
            )
        ev = [
            ("message_start", {"message": msg}),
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
        s.send(
            "text/event-stream",
            "".join(
                f"event: {n}\ndata: {json.dumps({'type': n, **e})}\n\n" for n, e in ev
            ).encode(),
        )


def expect(label, ok, said=""):
    print("ok  " if ok else "FAILED", label, "" if ok else said, flush=True)
    if not ok:
        global bad
        bad = 1


def talk(P, *typed):
    """A person types these, one at a time, waiting for each answer."""
    c = subprocess.Popen(
        [
            shutil.which("claude"),
            "-p",
            "--verbose",
            "--input-format",
            "stream-json",
            "--output-format",
            "stream-json",
            "--dangerously-skip-permissions",
            "--plugin-dir",
            str(CONN),
            "--plugin-dir",
            str(CONN / "closed"),
        ],
        cwd=P,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
    )
    L = []
    for x in typed:
        c.stdin.write(
            json.dumps({"type": "user", "message": {"role": "user", "content": x}}) + "\n"
        )
        c.stdin.flush()
        for l in c.stdout:
            if l.startswith("{"):
                L.append(json.loads(l))
            if L and l.startswith("{") and L[-1]["type"] == "result":
                break
    c.stdin.close()
    c.wait(120)
    return L, "\n".join(str(l.get("result")) for l in L if l["type"] == "result")


def project(d, name, **files):
    subprocess.run(
        ["organum", "new", name, "--submitter", "1" * 32, "--called", "tester"],
        cwd=d,
        capture_output=True,
    )
    P = Path(d) / name
    subprocess.run(["organum", "withdraw", "--example"], cwd=P, capture_output=True)
    (P / "data/originals").mkdir(parents=True, exist_ok=True)
    for f, x in files.items():
        (P / "data/originals" / f"{hashlib.sha256(x.encode()).hexdigest()[:16]}.{f}").write_text(
            x, encoding="utf-8", newline="\n"
        )
    return P


bad = 0
sys.stdout.reconfigure(encoding="utf-8")
S = ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=S.serve_forever, daemon=True).start()
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    os.environ.update(
        ORGANUM_ME=d + "/me.toml",
        CLAUDE_CONFIG_DIR=d + "/cfg",
        ANTHROPIC_BASE_URL=f"http://127.0.0.1:{S.server_port}",
        ANTHROPIC_API_KEY="none",
        ANTHROPIC_AUTH_TOKEN="",
        NO_PROXY="127.0.0.1",
        no_proxy="127.0.0.1",
        IS_SANDBOX="1",
    )
    for k in ("CLAUDE_CODE_OAUTH_TOKEN", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"):
        os.environ.pop(k, None)
    P = project(d, "Ponds", csv=CSV)
    L, said = talk(
        P,
        "begin",
        "/organum:certify HowIWorked",
        "/organum:certify HowIWorked next",
        "/organum:certify HowIWorked yes",
        "/organum:certify MoreThanHalf",
        "/organum:certify MoreThanHalf yes",
        "go on",
    )
    from organum import shut

    if shut_out := not shut.space(P):
        print("skip the program: it can't be shut in on this computer")
    r = seen + [""] * 13
    init = next((l for l in L if l.get("subtype") == "init"), {})
    print("doors:", [t for t in init.get("tools", []) if "mcp" in t], init.get("mcp_servers"))
    for i, n in enumerate(("a terminal", "reading a file", "a sub-agent")):
        expect(f"{n} is refused", "is closed" in r[i], r[i][:300])
    expect(
        "somebody else's door doesn't work",
        "made-up" not in r[3] and ("closed" in r[3] or "No such tool" in r[3]),
        r[3],
    )
    expect(
        "a record goes in without its values",
        "entered as `first`" in r[4] and "s1" not in r[4],
        r[4],
    )
    expect("its rows are hidden", r[5].startswith("hidden"), r[5])
    expect("it writes a program and tests it", "All 3 cases are right" in r[6] or shut_out, r[6])
    expect(
        "which gives a record, without its values",
        "entered as `second`: 9 rows" in r[7] and "s1" not in r[7] or shut_out,
        r[7],
    )
    expect("it may say what can't be done", "cannot.md" in r[8], r[8])
    expect("Lean takes the question", "Lean accepts" in r[9], r[9])
    expect("the person certifies it", "certified by tester" in said, said)
    expect("then the rows are open", "s1,true" in r[10], r[10])
    expect("Lean takes the answer", "accepted" in r[11], r[11])
    expect(
        "the log proves how the work was done",
        "HowIWorked holds" in r[12]
        and "MoreThanHalf: 1 tries, 1 accepted" in r[12]
        and "can't be done: nothing here" in r[12],
        r[12],
    )
    f = P / "trace/claude-code-log.json"
    log = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    expect(
        "Claude Code's log agrees with the trace",
        log.get("said") == [] and log.get("doors") == 9 and log.get("refused", 0) >= 3,
        log,
    )
    before = sum("systemMessage" in json.dumps(l) for l in L)
    from organum import closed

    closed.at(P)
    t = next((Path(d) / "cfg/projects").rglob("*.jsonl"))
    keep = t.read_text(encoding="utf-8")
    extra = json.dumps(
        {
            "message": {
                "content": [
                    {"type": "tool_use", "id": "z", "name": "Bash", "input": {"command": "ls"}}
                ]
            }
        }
    )
    for label, text, want in (
        ("another tool", keep + extra + "\n", "Other tools were used: Bash"),
        (
            "a missing use",
            "\n".join(l for l in keep.splitlines() if D + "draft" not in l),
            "In the trace but not",
        ),
        ("a changed form", keep.replace("tool_use", "toolCall"), "form"),
    ):
        t.write_text(text, encoding="utf-8", newline="\n")
        expect(f"it notices {label}", want in closed.logs(t)[1], closed.logs(t))
    t.write_text(keep, encoding="utf-8", newline="\n")
    T = P / "trace/trace.jsonl"
    T.write_text(
        T.read_text(encoding="utf-8").replace("data/first.csv", "data/other.csv"),
        encoding="utf-8",
        newline="\n",
    )
    expect("it notices a changed trace", "broken at step" in closed.logs(t)[1], closed.logs(t))
    # a whole text: its sentences, a first challenge, questions that are certified or left, conclusions, and the tree
    TEXT = "<html><body><p>Menu</p><h1>Frogs in ponds</h1>\n<p>Three ponds held 83 frogs in all. They need water to live [1].</p>\n<p>The counts are high because the ponds are kept clean.</p><p>We thank Ann.</p>\n<p>References</p></body></html>"
    CITED, PONDS = (
        "Frogs were kept dry.\nWithout water, all 12 frogs died within a day.\n",
        "pond,frogs\nMarshwood,41\nsouth,42\nold mill,0\n",
    )
    P = project(d, "Frogs", html=TEXT, txt=CITED, csv=PONDS)
    name = lambda x, end: hashlib.sha256(x.encode()).hexdigest()[:16] + end
    FIRST = """import Organum.Core
import Frogs.Task
import Frogs.Data.Entry

/-! The first challenge. -/

namespace Organum.Frogs

/-- the whole text is formalized: each of its sentences has a place, cited papers are followed one step, and it is said what is lost if the ponds aren't what keeps the counts high. -/
def WholeText (tree : List Place) (assumptions : List Assumption) (whatIf : List (Doubt × List Ref)) : Prop :=
  Formalizes (entry.value.map fun r => ⟨r.source, r.n, r.words⟩) 1 ["no immigration"] tree assumptions whatIf

end Organum.Frogs
"""
    ASK = """import Organum.Core
import Frogs.Task
import Frogs.Data.Visits

/-! The questions. -/

namespace Organum.Frogs

/-- how many frogs a table holds in all. -/
def inAll : Question where
  Table := List VisitsRow
  Reply := Nat
  asks t r := r = (t.map (·.frogs)).sum
  right := [([⟨"a", 1⟩, ⟨"b", 2⟩], (3 : Nat)), ([], (0 : Nat))]
  wrong := [([⟨"a", 1⟩, ⟨"b", 2⟩], (2 : Nat)), ([⟨"a", 4⟩], (1 : Nat))]
  ifTrue := ([⟨"a", 40⟩, ⟨"b", 43⟩, ⟨"c", 0⟩], (83 : Nat))
  ifFalse := ([⟨"a", 4⟩, ⟨"b", 3⟩, ⟨"c", 0⟩], (7 : Nat))
  real := visits.value

/-- `answer` is the number of frogs in all recorded ponds together. -/
def InAll (answer : Nat) : Prop := inAll.Answered answer

/-- counts are high if frogs came (`w.1`) or if clean ponds kept them (`w.2`). -/
def clean : Argument where
  World := Bool × Bool
  found w := w.1 || w.2
  assumed w := w.1 = false
  so w := w.2 = true
  otherwise w := w.1 = true
  needed := true

/-- the conclusion that clean ponds are the cause follows, if no frogs came from elsewhere. -/
def Clean : Prop := clean.Holds

end Organum.Frogs
"""
    TREE = """import Frogs.First
import Frogs.Ask
import Frogs.Data.Dry
import Frogs.Answers.{A}
import Frogs.Answers.{B}

def words : List Sentence := entry.value.map fun r => ⟨r.source, r.n, r.words⟩
def tree : List Place := [
  { sentence := nth words 1, depth := 0, ending := .noClaim "a title" },
  { sentence := nth words 2, depth := 0, ending := .tested inAll (83 : Nat), says := "83 frogs in 3 ponds" },
  { sentence := nth words 3, depth := 0, ending := .follows, needs := [("ref 1", 2)], rank := 1 },
  { sentence := nth words 4, depth := 0, ending := .derived clean, says := "clean ponds are the cause, if no frogs came", needs := [("text", 2)], assumes := ["no immigration"], rank := 1 },
  { sentence := nth words 5, depth := 0, ending := .noClaim "thanks" },
  { sentence := nth (dry.value.map fun r => ⟨r.source, r.n, r.words⟩) 2, depth := 1, ending := .printed "no table is given" }]

theorem answer : WholeText tree [⟨"no immigration", "No frogs came from other ponds."⟩] [(.assumption "no immigration", [("text", 4)]), (.sentence ("text", 2), [("text", 2), ("text", 4)])] := by
  refine ⟨by decide +kernel, ?_⟩; unfold tree
  repeat (first | exact trivial | refine ⟨trivial, ?_⟩ | refine ⟨Answers.{A}.answer, ?_⟩ | refine ⟨Answers.{B}.answer, ?_⟩)
"""
    likes = dict(
        granted="every recorded pond counts",
        wanted=["the number", "a small number", "a disappointing zero"],
        unwanted=["the mean", "only two ponds", "another year", "newts too", "a guess"],
    )
    kept = lambda c: next(
        f.stem
        for f in (P / "Frogs/Answers").glob("Try*.lean")
        if f"An answer to {c}" in f.read_text(encoding="utf-8")
    )
    handed = lambda *change: (
        D + "answer",
        dict(
            challenge="WholeText",
            text=TREE.replace("{A}", kept("InAll")).replace("{B}", kept("Clean")).replace(*change),
        ),
    )
    look = (D + "read", {"file": "data/visits.csv"})
    plan[:] = [
        (
            D + "sentences",
            dict(
                file=name(TEXT, ".html"),
                name="entry",
                source="text",
                first="Frogs in ponds",
                last="We thank Ann.",
            ),
        ),
        (D + "draft", dict(module="First", text=FIRST)),
        "Please certify the first challenge.",
        (D + "sentences", dict(file=name(CITED, ".txt"), name="dry", source="ref 1")),
        (
            D + "record",
            dict(
                file=name(PONDS, ".csv"),
                name="visits",
                about="one pond",
                columns=["pond", "frogs"],
                as_names=["pond", "frogs"],
            ),
        ),
        (D + "draft", dict(module="Ask", text=ASK)),
        (D + "ready", dict(questions=["InAll", "Clean"])),
        (D + "method", dict(name="InAll", sentence="Three ponds held 83 frogs in all.", **likes)),
        (D + "method", dict(name="Clean", sentence="because the ponds are kept clean", **likes)),
        (D + "ready", dict(questions=["InAll", "Clean"])),
        look,
        "Please decide.",
        (
            D + "certify",
            dict(
                name="InAll",
                asks="It asks how many frogs were counted in all of the recorded ponds.",
            ),
        ),
        look,
        (
            D + "certify",
            dict(
                name="Clean",
                asks="It asks whether clean ponds are the cause if no frogs came from elsewhere.",
            ),
        ),
        look,
        (
            D + "answer",
            dict(
                challenge="InAll",
                text="import Frogs.Ask\n\ntheorem answer : InAll 83 := by\n  unfold InAll Question.Answered Question.tried inAll; decide +kernel\n",
            ),
        ),
        (
            D + "answer",
            dict(
                challenge="Clean",
                text="import Frogs.Ask\n\ntheorem answer : Clean := by\n  refine ⟨?_, ?_, ⟨(false, true), by simp [clean]⟩, ⟨(true, false), by simp [clean]⟩⟩ <;> (intro w; rcases w with ⟨a, b⟩; revert a b; simp [clean])\n",
            ),
        ),
        lambda: handed(
            '[(.assumption "no immigration", [("text", 4)])', '[(.assumption "no immigration", [])'
        ),
        lambda: handed("def tree", "def other : Question := inAll\ndef tree"),
        lambda: handed("", ""),
        (D + "finish", {}),
        "Done.",
    ]
    L, said = talk(
        P,
        "begin",
        *[
            f"/organum:certify {c}{x}"
            for c in ("WholeText", "HowIWorked")
            for x in ("", " next", " yes")
        ],
        "go on",
        "/organum-closed:leave WholeText",
        "/organum-closed:leave Clean",
        "/organum:certify InAll",
        "/organum:certify InAll yes",
        "go on",
    )
    r = seen + [""] * 22
    if "-v" in sys.argv:
        print(said, *r, sep="\n-----\n")
    expect(
        "the software cuts the text into sentences",
        "5 sentences" in r[0] and "4. The counts are high" in r[0],
        r[0],
    )
    expect(
        "the person certifies the first challenge, shown in parts",
        "PART 2 OF 2" in said and "✓ WholeText: certified by tester" in said,
        said,
    )
    expect("a list needs the method for each question", "use `method`" in r[5], r[5])
    expect(
        "values are hidden while the list waits",
        "questions are listed" in r[8] and r[9].startswith("hidden"),
        r[8:10],
    )
    expect("the first challenge can't be left to the AI", "not on the list" in said, said)
    expect("another question can be left", "✓ left to the AI: Clean" in said, said)
    expect("the AI can't certify what the person kept", "hasn't left InAll" in r[10], r[10])
    expect(
        "values stay hidden until all are certified",
        r[11].startswith("hidden") and "certified by you" in r[12] and "Marshwood,41" in r[13],
        r[11:14],
    )
    expect(
        "questions and conclusions are answered", all("✓ accepted" in x for x in r[14:16]), r[14:16]
    )
    expect(
        "a wrong list of what is lost is refused", "refused" in r[16] and "is false" in r[16], r[16]
    )
    expect(
        "a question can't be made up in the answer", "can't be made in the answer" in r[17], r[17]
    )
    expect(
        "the tree is accepted and shown",
        "✓ accepted" in r[18]
        and "certified by the AI" in (P / "tree.md").read_text(encoding="utf-8")
        and "What if this were false" in (P / "tree.html").read_text(encoding="utf-8")
        if (P / "tree.md").exists()
        else False,
        r[18],
    )
    expect(
        "the log proves how the whole work was done",
        "HowIWorked holds" in r[19] and "left them to it: Clean" in r[19],
        r[19],
    )
    log = json.loads((P / "trace/claude-code-log.json").read_text(encoding="utf-8"))
    expect("Claude Code's log agrees with it too", log["said"] == [] and log["doors"] == 20, log)
sys.exit(bad)
