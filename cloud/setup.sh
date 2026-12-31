#!/bin/bash
# The setup script of the cloud environment: puts Organum's tool, Lean and a built library in /opt/organum. Runs once, as root.
set -eu
TOOL=47ea915f29512e1c45bc7a3b81ce1aa5435d20f8      # the commit of organum-tool
D=/opt/organum; export HOME=/root PATH="/root/.elan/bin:/root/.local/bin:$PATH" ORGANUM_ME=$D/me.toml
mkdir -p $D; cd $D
( command -v bwrap >/dev/null || { apt-get update -q; apt-get install -yq bubblewrap; } ) > apt.log 2>&1 &
( command -v lake >/dev/null || curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none ) > elan.log 2>&1 &
( command -v uv >/dev/null || pip install -q uv; uv venv -q --python 3.13 env; uv pip install -q --python env/bin/python "organum[closed] @ ${ORGANUM_TOOL:-git+https://github.com/organum-lean/organum-tool@$TOOL}" ) > tool.log 2>&1 &
wait
[ -x env/bin/organum-claude ] || { cat tool.log; exit 1; }
echo "$TOOL" > version      # run.sh compares it with the version that the project uses
export PATH=$D/env/bin:$PATH
[ -d Seed ] || organum new Seed --called Setup </dev/null > seed.log 2>&1
cd Seed; lake build Organum > ../lake.log 2>&1 || { tail -20 ../lake.log; exit 1; }
bwrap --ro-bind / / --unshare-net true && echo "Organum is ready in $D. Programs can be shut in."
