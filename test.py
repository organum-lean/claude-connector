"""Tries this connector in the real Claude Code, in a throwaway project. Needs `organum` and `claude`; no account, since nothing here reaches the model."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(*args, cwd, **more):
    return subprocess.run(
        [shutil.which(args[0]) or args[0], *args[1:]],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        **more,
    )


def expect(label, said, *texts):
    missing = [t for t in texts if t not in said]
    if missing:
        sys.exit(f"FAILED {label}: no {missing} in\n{said}")
    print("ok  ", label, flush=True)


def typed(plugin, *lines, cwd):
    """What the person sees after typing these lines, and how often Claude was asked anything."""
    out = run(
        "claude",
        "-p",
        "--verbose",
        "--input-format",
        "stream-json",
        "--output-format",
        "stream-json",
        "--plugin-dir",
        str(plugin),
        cwd=cwd,
        input="".join(
            json.dumps({"type": "user", "message": {"role": "user", "content": l}}) + "\n"
            for l in lines
        ),
    )
    results = [
        r
        for r in map(json.loads, (l for l in out.stdout.splitlines() if l.startswith("{")))
        if r["type"] == "result"
    ]
    return "\n".join(str(r.get("result")) for r in results) + out.stderr, sum(
        r["num_turns"] for r in results
    )


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    expect(
        "the files have the form Claude Code wants",
        (lambda r: r.stdout + r.stderr)(run("claude", "plugin", "validate", str(HERE), cwd=d)),
        "Validation passed",
    )
    run("organum", "new", "Ponds", "--submitter", "1" * 32, "--called", "tester", cwd=d)
    P = Path(d) / "Ponds"
    claims = P / "Ponds" / "Claims.lean"
    claims.write_text(
        claims.read_text(encoding="utf-8").replace(
            "end Organum.Ponds",
            """/-- Name a pond where at least 4 frogs were heard at some visit. -/
def LivelyPond (pond : String) : Prop := ∃ r ∈ counts.value, r.pond = pond ∧ 4 ≤ r.frogs

end Organum.Ponds""",
        ),
        encoding="utf-8",
        newline="\n",
    )
    said, turns = typed(HERE, "/organum:certify", "/organum:certify yes", cwd=P)
    expect("the person reads the Lean", said, "def LivelyPond", "certify yes")
    kept = P / "challenges" / "LivelyPond.json"
    expect("and certifies it", kept.read_text(encoding="utf-8") if kept.exists() else "", "tester")
    expect("Claude hears of it only after the yes", str(turns), "1")

    newer = Path(d) / "newer"
    shutil.copytree(HERE, newer, ignore=shutil.ignore_patterns(".git"))
    hooks = newer / "hooks" / "hooks.json"
    hooks.write_text(
        hooks.read_text(encoding="utf-8").replace('"--connector", "1"', '"--connector", "999"'),
        encoding="utf-8",
    )
    said, _ = typed(newer, "/organum:certify LivelyPond", cwd=P)
    expect("a tool that is too old says so", said, "the organum tool is older than its connector")
print("all passed")
