#!/bin/bash
# The whole-text mode at a fixed draft version, in a folder of its own: ~/organum-whole. Nothing else on this computer is changed.
#   bash go.sh install    installs it and checks that programs can be shut in
#   bash go.sh try        the try with a made-up text and a signed-in Claude. A script types what a person would type
#   bash go.sh vscode     opens the same made-up project fresh, for a person, in VS Code
set -u
home="$HOME/organum-whole"; kit="$(cd "$(dirname "$0")" && pwd)"; conn="$(cd "$kit/../.." && pwd)"; env="$home/env"
TOOL=c08edb67b3fcc92138172e825055acbd8c497648      # the commit of organum-tool that goes with this; MODEL=claude-opus-5-6
export PATH="$env/bin:$HOME/.elan/bin:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin" PYTHONUTF8=1 ORGANUM_ME="$home/tryout-me/me.toml"
stop() { printf '\n✗ %s\n' "$1"; exit 1; }
for c in uv lake git claude; do command -v $c >/dev/null || stop "$c is missing in this Linux."; done
if [ "$(cat "$env/version" 2>/dev/null)" != "$TOOL" ]; then
  echo "Installing in $home ..."; mkdir -p "$home"; rm -rf "$env"
  uv venv -q --python 3.13 "$env" && uv pip install -q --python "$env/bin/python" "organum[closed] @ ${ORGANUM_TOOL:-git+https://github.com/organum-lean/organum-tool@$TOOL}" || stop "The organum tool couldn't be installed."
  echo "$TOOL" > "$env/version"
fi
echo "Installed: tool $TOOL, connector $(git -C "$conn" rev-parse HEAD). $(claude --version). $("$env/bin/python" --version). $(lake --version | head -1)"
"$env/bin/python" - <<'P'
import tempfile, pathlib
from organum import shut
with tempfile.TemporaryDirectory() as d: ok = shut.space(pathlib.Path(d))
print("Programs can be shut in." if ok else "BUBBLEWRAP MISSING or not usable: programs of Claude's own can't run. Needed: sudo apt install bubblewrap")
P
[ "${1:-}" = install ] && exit 0
make() {   # a project with the made-up text, under this name
  name=$1; mkdir -p "$home/projects" "$home/tryout-me"; cd "$home/projects" || exit 1
  [ -d $name ] && return
  { organum new $name --called Tryout </dev/null && ( cd $name && organum withdraw --example && mkdir -p data/originals ); } >"$home/new.log" 2>&1 || { tail -5 "$home/new.log"; rm -rf $name; stop "The project couldn't be made."; }
  for f in text.html cited.txt visits.csv; do cp "$kit/$f" "$name/data/originals/$(sha256sum "$kit/$f" | cut -c1-16).${f##*.}"; done
}
f() { echo "$(sha256sum "$kit/$1" | cut -c1-16).${1##*.}"; }
prompt="/organum-closed:whole Formalize this whole text, a made-up one. It is already saved as $(f text.html). The paper that it cites as [1] is saved as $(f cited.txt), and its counts as $(f visits.csv), with the columns pond, lamp, evening, frogs. Follow the cited paper one step. Write a program of your own that adds up the evenings of each pond, and say what it does with a missing count. Find what the text leaves open, and name it as an assumption: what follows if it is true, and what changes if it is false? Do everything yourself, and stop only for the first challenge and for the list of questions."
case "${1:-}" in
try) n=Try$(date +%H%M%S); make $n; cd "$home/projects/$n" || exit 1
  "$env/bin/python" "$kit/try.py" "$conn" "$MODEL" "$prompt" 2>&1 | tee "$home/$n.txt";;
vscode) make Tryout; cd "$home/projects/Tryout" || exit 1
  { claude plugin marketplace add "$conn" --scope local && claude plugin install organum@organum --scope local && claude plugin install organum-closed@organum --scope local; } </dev/null >"$home/vscode.log" 2>&1 || { tail -5 "$home/vscode.log"; stop "The plug-ins couldn't be added to this folder."; }
  "$env/bin/python" - "$env/bin/organum-claude" "$MODEL" <<'P' || stop "The settings of this folder couldn't be written."
import json, os, sys
from pathlib import Path
f = Path(".claude/settings.local.json"); s = json.loads(f.read_text())
s["model"] = sys.argv[2]
s["env"] = {k: os.environ[k] for k in ("PATH", "PYTHONUTF8", "ORGANUM_ME") if k in os.environ}
s["hooks"] = {"PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": sys.argv[1], "args": ["--connector", "2"], "timeout": 20, "onFailure": "block"}]}]}
f.write_text(json.dumps(s, indent=1))
v = Path(".vscode/settings.json"); v.parent.mkdir(exist_ok=True)
v.write_text(json.dumps({"claudeCode.attachOpenFile": False, "claudeCode.attachSelection": False, "claudeCode.useTerminal": False, "window.title": "CLOSED PROJECT Tryout (whole text)", "workbench.colorCustomizations": {"titleBar.activeBackground": "#7a1f1f", "titleBar.activeForeground": "#ffffff", "statusBar.background": "#7a1f1f", "statusBar.foreground": "#ffffff"}}, indent=1))
P
  code="$(ls -d /mnt/c/Users/*/AppData/Local/Programs/Microsoft\ VS\ Code/bin/code "/mnt/c/Program Files/Microsoft VS Code/bin/code" 2>/dev/null | head -1)"
  printf '\nPaste this as the first message:\n\n%s\n\n' "$prompt"
  [ -n "${ORGANUM_TEST:-}" ] && exit 0
  [ -n "$code" ] || stop "VS Code wasn't found on this computer."
  export PATH="$PATH:/mnt/c/Windows/System32:/mnt/c/Windows"; "$code" . ;;
*) stop "say install, try or vscode";;
esac
