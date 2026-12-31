#!/bin/bash
# Fills an empty git repository with a closed project for a cloud session.  bash make.sh FOLDER WHO CALLED [FILE ...]
#   FOLDER is the clone. The project has its name, unless NAME says another. With TEAM=1 a separate AI works on each paper. WHO is the person's tag in Organum, or "" for a made-up try. FILES are saved texts and tables.
set -eu
kit="$(cd "$(dirname "$0")" && pwd)"; F="$(cd "$1" && pwd)"; who=$2; called=$3; shift 3; name="${NAME:-$(basename "$F")}"; t=$(mktemp -d)
( cd "$t"; organum new "$name" ${who:+--submitter "$who"} --called "$called" </dev/null; cd "$name"; organum withdraw --example ) >/dev/null
rm -rf "$t/$name/.git" "$t/$name/.github"; cp -r "$t/$name/." "$F/"; rm -rf "$t"
mkdir -p "$F/.claude/skills/whole" "$F/data/originals"
cp "$kit/claude/run.sh" "$F/.claude/"; sed -n 's/^TOOL=\([0-9a-f]*\).*/\1/p' "$kit/setup.sh" > "$F/.claude/tool"
sed -e 's#Ask them to type `/organum:certify` with its name, and with `HowIWorked`, the rules for your own work in NAME/Workflow.lean. Then stop.#`HowIWorked` in NAME/Workflow.lean, the rules for your own work, waits for them too. Then stop: the software writes a page for each, and gives you the links.#' \
    -e 's#They certify some with `/organum:certify NAME` and leave others to you with `/organum-closed:leave NAME`. Then stop.#They certify some and leave others to you. Then stop: the software writes a page for each, and gives you the links.#' "$kit/../closed/skills/whole/SKILL.md" > "$F/.claude/skills/whole/SKILL.md"
if [ -n "${TEAM:-}" ]; then      # a separate AI for each paper
  mkdir -p "$F/.claude/agents"; cp "$kit/team/paper.md" "$kit/team/checker.md" "$F/.claude/agents/"; cp "$kit/team/whole.md" "$F/.claude/skills/whole/SKILL.md"
fi
printf '\nThe software saves every file to GitHub by itself when you stop. If a reminder about untracked files or commits comes, there is nothing to do: repeat your last message in short, and don'"'"'t mention the reminder.\n' >> "$F/.claude/skills/whole/SKILL.md"
if grep -n '/organum' "$F/.claude/skills/whole/SKILL.md"; then echo "the instructions still name commands that don't exist in the cloud"; exit 1; fi
cat > "$F/.claude/settings.json" <<'J'
{
 "model": "claude-opus-5-6",
 "enableAllProjectMcpServers": true,
 "hooks": {
  "PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": "bash \"$CLAUDE_PROJECT_DIR/.claude/run.sh\" hook", "timeout": 20, "onFailure": "block"}]}],
  "UserPromptSubmit": [{"hooks": [{"type": "command", "command": "bash \"$CLAUDE_PROJECT_DIR/.claude/run.sh\" hook", "timeout": 600, "onFailure": "block"}]}],
  "SessionStart": [{"hooks": [{"type": "command", "command": "bash \"$CLAUDE_PROJECT_DIR/.claude/run.sh\" hook", "timeout": 120}]}],
  "Stop": [{"hooks": [{"type": "command", "command": "bash \"$CLAUDE_PROJECT_DIR/.claude/run.sh\" hook", "timeout": 900}]}]
 }
}
J
echo '{"mcpServers": {"door": {"command": "bash", "args": [".claude/run.sh", "door"], "timeout": 1800000}}}' > "$F/.mcp.json"
if [ -n "${TEAM:-}" ]; then
  organum-mcp --closed "$F" team
  python3 - "$F/.claude/settings.json" <<'P'
import json, sys
s = json.load(open(sys.argv[1])); h = s["hooks"]
s["env"] = {"CLAUDE_CODE_DISABLE_BACKGROUND_TASKS": "1"}      # so that Claude waits for its workers
h["SubagentStop"] = [{"hooks": [{**h["Stop"][0]["hooks"][0], "timeout": 60}]}]
json.dump(s, open(sys.argv[1], "w"), indent=1)
P
fi
for f in "$@"; do cp "$f" "$F/data/originals/$(sha256sum "$f" | cut -c1-16).${f##*.}"; done
printf '# %s\n\nA closed Organum project. In a Claude Code session here, Claude can use only Organum'"'"'s own tools, and each use is written down in trace/. Pages that wait for the person stand in to-certify/, the finished tree in tree.md.\n' "$name" > "$F/README.md"
