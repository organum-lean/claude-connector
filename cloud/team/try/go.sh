#!/bin/bash
# The try with three made-up papers, in a folder of its own: ~/organum-team. Nothing else on this computer is changed.   bash go.sh install | try
set -u
kit="$(cd "$(dirname "$0")" && pwd)"; conn="$(cd "$kit/../../.." && pwd)"
export ORGANUM_HOME="$HOME/organum-team"; export PATH="$ORGANUM_HOME/env/bin:$HOME/.elan/bin:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin" PYTHONUTF8=1 ORGANUM_ME="$ORGANUM_HOME/me.toml"
stop() { printf '\n✗ %s\n' "$1"; exit 1; }
for c in uv lake git claude bwrap; do command -v $c >/dev/null || stop "$c is missing in this Linux."; done
want=$(sed -n 's/^TOOL=\([0-9a-f]*\).*/\1/p' "$conn/cloud/setup.sh"); mkdir -p "$ORGANUM_HOME"; cd "$ORGANUM_HOME" || exit 1
if [ "$(cat version 2>/dev/null)" != "$want" ]; then
  uv venv -q --clear --python 3.13 env && uv pip install -q --python env/bin/python "organum[closed] @ ${ORGANUM_TOOL:-git+https://github.com/organum-lean/organum-tool@$want}" && echo "$want" > version || stop "The organum tool couldn't be installed."
fi
[ -d Seed/.lake/build ] || { rm -rf Seed; organum new Seed --called Setup </dev/null > seed.log 2>&1; ( cd Seed && lake build Organum ) > lake.log 2>&1 || { tail -5 lake.log; stop "Lean's library couldn't be built."; }; }
echo "Installed: tool $want, connector $(git -C "$conn" rev-parse HEAD). $(claude --version)."
[ "${1:-}" = install ] && exit 0
[ "${1:-}" = try ] || stop "say install or try"
n=Team$(date +%H%M%S); mkdir -p tries/daesere; git init -q --bare "tries/daesere/$n.git"; git clone -q "tries/daesere/$n.git" "tries/$n" 2>/dev/null; cd "tries/$n" || exit 1
git checkout -qb claude/try; TEAM=1 NAME=$n bash "$conn/cloud/make.sh" . "" Tryout || stop "The project couldn't be made."
git add -A; git -c user.name=try -c user.email=try@try commit -qm start
exec python3 "$kit/try.py" "${MODEL:-claude-opus-5-6}" 2>&1 | tee "$ORGANUM_HOME/tries/$n.txt"
