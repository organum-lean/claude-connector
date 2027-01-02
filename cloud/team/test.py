"""A separate AI for each paper: the real Claude Code with its own sub-agents, a script in place of the AIs, made-up papers. ORGANUM_TOOL can name a local copy of organum-tool."""

import json
import os
import re
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

kit, D, N, bad = Path(__file__).resolve().parent.parent, "mcp__door__", "Lamps", 0
T = Path(tempfile.mkdtemp())
AT = "https://raw.githubusercontent.com/organum-lean/claude-connector/main/closed/try/"


def expect(label, ok, said=""):
    global bad
    print("ok  " if ok else "FAILED", label, "" if ok else str(said)[-700:], flush=True)
    bad |= not ok


def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True)


(T / "daesere").mkdir()
sh("git", "init", "-q", "--bare", str(T / f"daesere/{N}.git"))
P = T / N
sh("git", "clone", "-q", str(T / f"daesere/{N}.git"), str(P))
sh("git", "checkout", "-qb", "claude/try-1", cwd=P)
os.environ |= {"NAME": N, "TEAM": "1"}
r = sh(
    "bash", str(kit / "make.sh"), str(P), "", "Tryout", str(kit.parent / "closed/try/visits.csv")
)
expect(
    "the repository is filled",
    r.returncode == 0 and (P / f"{N}/Team.lean").exists(),
    r.stdout + r.stderr,
)
visits = next(f.name for f in (P / "data/originals").glob("*.csv"))
sh("git", "add", "-A", cwd=P)
sh("git", "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "start", cwd=P)
lean = lambda imports, body: (
    "import Organum.Core\n"
    + "".join(f"import {N}.{i}\n" for i in imports)
    + f"\n/-! Made up. -/\n\nnamespace Organum.{N}\n\n{body}\nend Organum.{N}\n"
)
FIRST = lean(
    ["Task", "Data.Entry"],
    """/-- the whole text is formalized: each of its sentences has a place. -/
def WholeText (tree : List Place) (assumptions : List Assumption) (whatIf : List (Doubt × List Ref)) : Prop :=
  Formalizes (entry.value.map fun r => ⟨r.source, r.n, r.words⟩) 1 ["same before"] tree assumptions whatIf
""",
)
HANDED = lean(
    ["Task", "Data.Tank"],
    """/-- the share of frogs in the dark half of the tank. -/
def darkShare : Rat := 26 / 30

/-- the share is above one half. `World` is that share. -/
def above : Argument where
  World := Rat
  found w := w = darkShare
  assumed _ := True
  so w := 1 / 2 < w
  otherwise _ := True
  needed := false

namespace Deep
/-- more than half of the frogs sat in the dark. -/
def Above : Prop := above.Holds
end Deep
""",
)


def ask(uses=""):
    return lean(
        ["Task", "Data.Ponds", "Handed"],
        """/-- how many rows were counted. The tank's share, `darkShare`, comes from the other paper. -/
def rows_ : Question where
  Table := List PondsRow
  Reply := Nat
  asks t r := r = t.length ∧ 0 < darkShare
  right := [([⟨"a", 1⟩], (1 : Nat)), ([], (0 : Nat))]
  wrong := [([⟨"a", 1⟩], (2 : Nat)), ([], (1 : Nat))]
  ifTrue := ([⟨"a", 1⟩], (1 : Nat))
  ifFalse := ([], (0 : Nat))
  real := ponds.value

/-- `answer` is the number of counts. -/
def Rows (answer : Nat) : Prop := rows_.Answered answer
"""
        + uses,
    )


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
agent = lambda prompt, **k: (
    "Agent",
    {"description": "one paper", "prompt": prompt, "subagent_type": "paper", **k},
)
kept = lambda challenge: next(
    f.stem
    for f in (P / N / "Answers").glob("Try*.lean")
    if re.search(rf"theorem answer : {challenge}\b", f.read_text())
)


def tree(extra=""):
    t = lambda n, end, more="": (
        f"  {{ sentence := nth words {n}, depth := 0, ending := {end}{more} }},\n"
    )
    return (
        "\n".join(
            f"import {N}.{i}"
            for i in (
                "First",
                "Ask",
                "Handed",
                "Data.Tank",
                "Answers." + kept("Rows"),
                "Answers." + kept("Above"),
            )
        )
        + """

def words : List Sentence := entry.value.map fun r => ⟨r.source, r.n, r.words⟩
def cited : List Sentence := tank.value.map fun r => ⟨r.source, r.n, r.words⟩
def tree : List Place := [
"""
        + t(1, '.noClaim "a title"')
        + t(2, ".tested rows_ (120 : Nat)", ', says := "120 counts"')
        + t(3, '.cannot "not asked here"')
        + t(4, '.cannot "not asked here"')
        + t(5, ".follows", ', needs := [("Tank", 3)], rank := 2')
        + "".join(t(n, '.noClaim "left out in this try"') for n in (6, 7, 8, 9))
        + f"""  {{ sentence := nth cited 2, depth := 1, ending := .printed "no table is given" }},
  {{ sentence := nth cited 3, depth := 1, ending := .derived above, says := "more than half", needs := [("Tank", 2)], rank := 1 }}{extra}]

theorem answer : WholeText tree [⟨"same before", "The ponds held equally many frogs before."⟩] [(.assumption "same before", []), (.sentence ("Tank", 2), [("Text", 5), ("Tank", 2), ("Tank", 3)])] := by
  refine ⟨by decide +kernel, ?_⟩; unfold tree
  repeat (first | exact trivial | refine ⟨trivial, ?_⟩ | refine ⟨Answers.{kept("Rows")}.answer, ?_⟩ | refine ⟨Answers.{kept("Above")}.answer, ?_⟩)
"""
    )


saved = lambda name: f"the file {name}"
READ_SO = (
    "It asks how many rows were counted, assumes nothing, and leaves out which ponds they are from."
)
check = agent("CHECK", subagent_type="checker")
CERTIFY = lambda n: (D + "certify", dict(name=n, asks=READ_SO))
CHECK = [
    [
        (D + "check", {}),
        (D + "draft", dict(module="Ask", text="x")),
        (D + "begin", {"paper": "Text"}),
        (D + "read", {"file": f"{N}/Ask.lean"}),
        (D + "read", {"file": "data/ponds.csv"}),
        (
            D + "object",
            dict(
                name="Rows",
                why="The words do not say that each count is one row of the table, so say that.",
            ),
        ),
        "Rows is not right.",
    ],
    [(D + "check", {}), CERTIFY("Rows"), CERTIFY("Above"), "Above is right."],
    [(D + "check", {}), CERTIFY("Rows"), "Rows is right now."],
]
rounds = 0
LEAD = [
    ("Bash", {"command": "ls", "description": "x"}),
    (D + "open", {"address": AT + "text.html"}),
    agent("PAPER Text\nREAD"),
    (D + "paper", dict(name="Text", address=AT + "text.html", why="the text itself")),
    (
        D + "paper",
        dict(
            name="Again", address=AT.replace("https://raw", "http://raw") + "text.html", why="twice"
        ),
    ),
    agent("Work on Text"),
    agent("PAPER Text\nREAD", model="haiku"),
    ("Agent", {"description": "x", "prompt": "PAPER Text\nx", "subagent_type": "general-purpose"}),
    (D + "begin", {"paper": "Text"}),
    agent("PAPER Text\nREAD"),
    (D + "read", {"file": "data/entry.csv"}),
    (D + "draft", dict(module="First", text=FIRST)),
    "I stop here.",
    "PAGES",
    (D + "paper", dict(name="Tank", address=AT + "cited.txt", why="sentence 5 rests on it")),
    (
        D + "paper",
        dict(
            name="Tank", address=AT + "cited.txt", why="sentence 5 rests on it", needed_by=["Text"]
        ),
    ),
    (D + "rests_on", dict(paper="Tank", on="Text", why="x")),
    agent("PAPER Tank\nREAD"),
    [agent("PAPER Tank\nQUESTIONS"), agent("PAPER Text\nWAIT")],
    agent("PAPER Text\nEARLY"),
    agent("PAPER Tank\nHAND"),
    agent("PAPER Text\nQUESTIONS"),
    (D + "draft", dict(module="Mine", text=ask())),
    method("Mine"),
    (D + "ready", dict(questions=["Rows", "Above"])),
    agent("PAPER Text\nAGAIN"),
    (D + "ready", dict(questions=["Rows", "Above"])),
    (D + "certify", dict(name="Rows", asks=READ_SO)),
    "Please decide.",
    agent("CHECK\nAll is right.", subagent_type="checker"),
    check,
    check,
    agent("PAPER Text\nREPAIR"),
    (D + "ready", dict(questions=["Rows", "Above"])),
    check,
    (D + "answer", dict(challenge="Rows", text="x")),
    agent("PAPER Tank\nANSWERS"),
    agent("PAPER Text\nANSWERS"),
    (D + "finish", {}),
    lambda: (D + "answer", dict(challenge="WholeText", text=tree())),
    (D + "cannot", dict(why="w" * 199 + " and more")),
    (D + "finish", {}),
    "Done.",
]
ANSWER = lambda c, n, m, u: (
    D + "answer",
    dict(
        challenge=c,
        text=f"import {N}.{m}\n"
        + f"open Organum.{N}.Deep\n" * (c == "Above")
        + f"\ntheorem answer : {c}{n} := by\n  {u}\n",
    ),
)
WORK = {
    ("Text", "READ"): [
        (D + "read", {"file": "organum.toml"}),
        (D + "begin", {"paper": "Nowhere"}),
        (D + "begin", {"paper": "Text"}),
        (D + "begin", {"paper": "Text"}),
        ("Bash", {"command": "ls", "description": "x"}),
        agent("PAPER Text\nx"),
        (D + "open", {"address": AT + "text.html"}),
        lambda: (D + "sentences", dict(file=name_of("text"), name="entry", source="anything")),
        "entry is the record.",
    ],
    ("Tank", "READ"): [
        (D + "begin", {"paper": "Tank"}),
        (D + "open", {"address": AT + "text.html"}),
        (D + "read", {"file": "data/entry.csv"}),
        (D + "open", {"address": AT + "cited.txt"}),
        lambda: (D + "sentences", dict(file=name_of("cited"), name="tank", source="x")),
        "tank is the record.",
    ],
    ("Tank", "QUESTIONS"): [
        (D + "begin", {"paper": "Tank"}),
        method("Above"),
        (D + "draft", dict(module="Handed", text=HANDED)),
        (D + "definitions", {}),
        (D + "draft", dict(module="Handed", text=HANDED)),
        (D + "ready", dict(questions=["Above"])),
        "darkShare is handed on.",
    ],
    ("Tank", "HAND"): [
        (D + "begin", {"paper": "Tank"}),
        (D + "hand_on", {"names": ["rows_"]}),
        (D + "hand_on", {"names": ["darkShare"]}),
        "handed on",
    ],
    ("Text", "EARLY"): [(D + "begin", {"paper": "Text"}), method("Rows"), "too early"],
    ("Text", "WAIT"): [
        (D + "begin", {"paper": "Text"}),
        (
            D + "record",
            dict(
                file=visits,
                name="ponds",
                about="one count",
                columns=["pond", "evening"],
                as_names=["pond", "evening"],
            ),
        ),
        "done",
    ],
    ("Text", "QUESTIONS"): [
        (D + "begin", {"paper": "Text"}),
        (D + "read", {"file": "data/tank.csv"}),
        (D + "read", {"file": f"{N}/Handed.lean"}),
        (D + "definitions", {"words": "frogs"}),
        method("Rows"),
        method("Above"),
        (D + "draft", dict(module="Handed", text=HANDED)),
        (D + "draft", dict(module="Ask", text=ask("def many := tank.value.length\n"))),
        (
            D + "draft",
            dict(
                module="Ask", text=ask().replace("/-- `answer` is the number of counts. -/\n", "")
            ),
        ),
        "Rows is ready.",
    ],
    ("Text", "AGAIN"): [
        (D + "begin", {"paper": "Text"}),
        (D + "definitions", {}),
        (
            D + "draft",
            dict(
                module="Twin",
                text=lean(
                    ["Task"],
                    "/-- the share of frogs in the dark half of a tank. -/\ndef darkPart : Rat := 26 / 30\n",
                ),
            ),
        ),
        (D + "draft", dict(module="Ask", text=ask())),
        "Its words are there now.",
    ],
    ("Text", "REPAIR"): [
        (D + "begin", {"paper": "Text"}),
        CERTIFY("Rows"),
        (D + "definitions", {}),
        (
            D + "draft",
            dict(
                module="Ask",
                text=ask().replace(
                    "is the number of counts.", "is the number of counts, each a row of the table."
                ),
            ),
        ),
        "Said so.",
    ],
    ("Tank", "ANSWERS"): [
        (D + "begin", {"paper": "Tank"}),
        ANSWER("Rows", " 120", "Ask", "decide +kernel"),
        ANSWER(
            "Above",
            "",
            "Handed",
            "unfold Above Argument.Holds above darkShare; exact ⟨fun w h _ => by subst h; decide +kernel, fun _ _ _ => trivial, ⟨26 / 30, rfl, trivial⟩, fun w h => by subst h; decide +kernel⟩",
        ),
        "answered",
    ],
    ("Text", "ANSWERS"): [
        (D + "begin", {"paper": "Text"}),
        ANSWER(
            "Rows",
            " 120",
            "Ask",
            "unfold Rows Question.Answered Question.tried rows_ darkShare; decide +kernel",
        ),
        "answered",
    ],
}
opened, told, heard, tools, lock = {}, [], {}, {}, threading.Lock()


def name_of(what):
    return opened[what]


def content(m):
    return (
        m["content"] if isinstance(m["content"], list) else [{"type": "text", "text": m["content"]}]
    )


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
        ms, x = b.get("messages", []), "ready"
        if b.get("tools"):
            with lock:
                texts = [
                    c.get("text", "")
                    if c["type"] == "text"
                    else json.dumps(c.get("content"), ensure_ascii=False)
                    for m in ms
                    if m["role"] != "assistant"
                    for c in content(m)
                    if c["type"] in ("text", "tool_result")
                ]
                worker = "You work on one paper, and on nothing else" in json.dumps(b.get("system"))
                key = (
                    next(
                        (m.groups() for t in texts if (m := re.search(r"PAPER (\w+)\n(\w+)", t))),
                        None,
                    )
                    if worker
                    else None
                )
                judge = "You check questions that other AIs wrote" in json.dumps(b.get("system"))
                if judge:
                    global rounds
                    rounds += not any(m["role"] == "assistant" for m in ms)
                    key = "CHECK", rounds
                plan = CHECK[rounds - 1] if judge else WORK[key] if worker else LEAD
                if worker or judge:
                    heard[key] = texts
                else:
                    told[:] = texts
                tools[worker or judge] = [t["name"] for t in b["tools"]]
                for t in texts:
                    for w, mark in (
                        ("text", "Night lamps and frogs"),
                        ("cited", "Frogs and light in a tank"),
                    ):
                        if (m := re.search(r"saved as (\w+\.\w+)", t)) and mark in t:
                            opened[w] = m[1]
                x = plan[min(sum(m["role"] == "assistant" for m in ms), len(plan) - 1)]
                x = x() if callable(x) else x
        bl = [x] if isinstance(x, (str, tuple)) else x
        ev = [
            (
                "message_start",
                {
                    "message": {
                        "id": "m" + os.urandom(4).hex(),
                        "type": "message",
                        "role": "assistant",
                        "model": b.get("model", "x"),
                        "content": [],
                        "stop_reason": None,
                        "stop_sequence": None,
                        "usage": {"input_tokens": 1, "output_tokens": 1},
                    }
                },
            )
        ]
        for i, y in enumerate(bl):
            t = isinstance(y, str)
            ev += [
                (
                    "content_block_start",
                    {
                        "index": i,
                        "content_block": {"type": "text", "text": ""}
                        if t
                        else {
                            "type": "tool_use",
                            "id": "toolu_" + os.urandom(8).hex(),
                            "name": y[0],
                            "input": {},
                        },
                    },
                ),
                (
                    "content_block_delta",
                    {
                        "index": i,
                        "delta": {"type": "text_delta", "text": y}
                        if t
                        else {"type": "input_json_delta", "partial_json": json.dumps(y[1])},
                    },
                ),
                ("content_block_stop", {"index": i}),
            ]
        ev += [
            (
                "message_delta",
                {
                    "delta": {
                        "stop_reason": "end_turn" if isinstance(x, str) else "tool_use",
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


code = lambda n: re.search(rf"yes {n} (\d{{6}})", (P / f"to-certify/{n}.md").read_text())[1]
made = lambda: (
    sorted(f.stem for f in (P / "to-certify").glob("*.md")) if (P / "to-certify").exists() else []
)
w = lambda *k: "\n".join(heard.get(k, []))
print(P, flush=True)
t = type_("/whole Formalize this text.")
expect(
    "the lead can neither open a paper nor pass for a worker",
    t.count("the lead does none of the work") == 2,
    t,
)
expect(
    "a paper has to be named before a worker starts, and only once",
    t.count("a name that you gave with") == 2 and "Text is there already" in t,
    t,
)
expect(
    "no other kind of AI and no other model can be started",
    "only workers for a paper" in t and "without model" in t,
    t,
)
expect(
    "a worker does nothing before it says its paper, and has only one",
    "begin with `begin`" in w("Text", "READ")
    and "named no paper Nowhere" in w("Text", "READ")
    and "one paper only" in w("Text", "READ"),
    w("Text", "READ"),
)
expect(
    "and has no other tools",
    not [
        x
        for x in tools[True]
        if not x.startswith(D)
        and x not in ("DeferredToolPlaceholder", "ToolSearch", "SubagentHandback")
    ],
    tools[True],
)
expect(
    "it cuts the text, under the name of its paper",
    "9 sentences" in w("Text", "READ") and "Text,1," in (P / "data/entry.csv").read_text(),
    w("Text", "READ")[-1500:],
)
expect(
    "two pages wait: the task, and one worker for each paper",
    made() == ["OneWorkerEach", "WholeText"],
    (made(), t[-2500:]),
)
t = type_(f"yes WholeText {code('WholeText')}\nyes OneWorkerEach {code('OneWorkerEach')}")
expect(
    "a worker can't open or read another's paper",
    "has workers of its own" in w("Tank", "READ")
    and "is a record of Text" in w("Tank", "READ")
    and "is a record of Tank" in w("Text", "QUESTIONS"),
    w("Tank", "READ") + w("Text", "QUESTIONS"),
)
expect(
    "a paper says what rests on it, and never in a circle",
    "say in needed_by" in t and "neither can come first" in t,
    t,
)
expect(
    "no question is planned before the paper below has handed on its result",
    "nothing was handed on there yet" in w("Text", "EARLY")
    and "has the name rows_" in w("Tank", "HAND")
    and "Tank (has handed on" in w("Text", "QUESTIONS"),
    w("Text", "EARLY") + w("Tank", "HAND"),
)
expect(
    "a worker looks at the definitions before it writes one",
    "look at the definitions that are there" in w("Tank", "QUESTIONS")
    and "darkShare (Tank" in w("Text", "QUESTIONS"),
    w("Tank", "QUESTIONS") + w("Text", "QUESTIONS"),
)
expect(
    "and hears when it defines something twice",
    "`darkPart` in Twin and `darkShare` in Handed (Tank) seem to be the same" in w("Text", "AGAIN"),
    w("Text", "AGAIN"),
)
expect(
    "so does the checker", "PERHAPS DEFINED TWICE: darkPart" in w("CHECK", 1), w("CHECK", 1)[:3000]
)
expect(
    "but reads the Lean that it hands on",
    "def darkShare" in w("Text", "QUESTIONS"),
    w("Text", "QUESTIONS"),
)
expect(
    "nor use its records, names and modules",
    all(
        x in w("Text", "QUESTIONS")
        for x in (
            "tank belongs to another paper",
            "belongs to a question of Tank",
            "the module Handed belongs to Tank",
        )
    ),
    w("Text", "QUESTIONS"),
)
expect(
    "what it hands on goes into the next question",
    "Lean accepts the text" in w("Text", "QUESTIONS"),
    w("Text", "QUESTIONS")[-1500:],
)
expect(
    "a worker can't hand in the list",
    "that is for the lead" in w("Tank", "QUESTIONS"),
    w("Tank", "QUESTIONS"),
)
expect(
    "the lead writes no question",
    "so a worker of that paper writes it" in t and t.count("the lead does none of the work") == 3,
    t[-3000:],
)
expect(
    "a question without words of its own is refused",
    "no words stand directly above Rows" in t,
    t[-2500:],
)
expect(
    "the person is asked for no question, and the lead is sent on to a checker",
    made() == [] and "wait for a checker" in t,
    (made(), t[-2500:]),
)
expect(
    "neither the lead nor a worker certifies",
    all("that is for a checker" in x for x in (t, w("Text", "REPAIR"))),
    t[-2500:],
)
expect("the lead tells a checker nothing", "the word CHECK and nothing else" in t, t[-2500:])
one, two, three = (w("CHECK", i) for i in (1, 2, 3))
expect(
    "a checker gets the person's words and the questions",
    "/whole Formalize this text." in one and "WAITING FOR YOU: Rows, Above" in one,
    one,
)
expect(
    "it writes nothing, takes no paper, and sees no hidden value",
    one.count("a checker only reads") == 2 and "def Rows" in one and "hidden until" in one,
    one,
)
expect(
    "a second one gets the objection, and cannot certify what stayed as it was",
    "each count is one row" in two
    and "nothing of it was written anew" in two
    and "Above is certified by you" in two,
    two,
)
expect(
    "the worker that repairs it gets the objection from the software",
    "A CHECKER OBJECTED to Rows" in w("Text", "REPAIR")
    and "each count is one row" in w("Text", "REPAIR"),
    w("Text", "REPAIR"),
)
expect("once it is repaired, a third one certifies it", "Rows is certified by you" in three, three)
expect(
    "only workers of a paper answer its questions",
    "a worker of Text answers Rows" in t
    and "Rows isn't a question of Tank" in w("Tank", "ANSWERS"),
    t[-2000:] + w("Tank", "ANSWERS"),
)
expect(
    "they do",
    all("✓ accepted" in w(x, "ANSWERS") for x in ("Tank", "Text")),
    w("Tank", "ANSWERS")[-1500:] + w("Text", "ANSWERS")[-1500:],
)
expect(
    "nothing is proved about workers before there is a tree",
    "no tree was accepted yet" in t,
    t[-3000:],
)
expect(
    "the tree says who certified",
    "which did none of the work" in (P / "tree.md").read_text()
    and "by no person" in (P / "tree.md").read_text(),
    t[-1500:],
)
expect("the tree is accepted", "The tree is in tree.html" in t, t[-3500:])
expect(
    "Lean proves that each paper had workers of its own",
    "OneWorkerEach holds" in t and "- Text: 7 worker(s)" in t and "- Tank: 4 worker(s)" in t,
    t[-3000:],
)
log = (
    json.loads((P / "trace/claude-code-log.json").read_text())
    if (P / "trace/claude-code-log.json").exists()
    else {}
)
expect("Claude Code's own log agrees", log.get("said") == [], log)
notes = [json.loads(f.read_text()) for f in (P / "trace/workers").glob("*.json")]
expect(
    "what was said to each worker, and what it reported, is kept",
    len(notes) == 14
    and all(
        n["told"].startswith(f"PAPER {n['paper']}" if "checker" not in n["paper"] else "CHECK")
        and n["reported"]
        for n in notes
    ),
    notes,
)
c.stdin.close()
c.wait(60)
V.shutdown()
print("FAILED" if bad else "all fine")
os._exit(bool(bad))
