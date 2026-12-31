#!/bin/bash
# Starts Organum's hook or its server. If anything is missing, every tool of Claude stays refused.
export ORGANUM_DOOR=mcp__door__ ORGANUM_ME=/opt/organum/me.toml PYTHONUTF8=1 DOOR_AI="Claude Opus 5.6" PATH="/opt/organum/env/bin:/root/.elan/bin:/root/.local/bin:$PATH"
cd "$(dirname "$0")/.." || exit 2
if [ ! -x /opt/organum/env/bin/organum-claude ]; then
  echo "Organum isn't installed on this machine, so nothing can be used here. Tell the person: the environment's setup script didn't run, or failed." >&2; exit 2
fi
[ -d .lake ] || cp -r /opt/organum/Seed/.lake . 2>/dev/null
[ -f lake-manifest.json ] || cp /opt/organum/Seed/lake-manifest.json . 2>/dev/null
case "$1" in hook) exec organum-claude --connector 3;; door) exec organum-mcp --closed "$PWD";; esac
