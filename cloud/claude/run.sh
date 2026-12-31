#!/bin/bash
# Starts Organum's hook or its server. If anything is missing, every tool of Claude stays refused.
export ORGANUM_DOOR=mcp__door__ ORGANUM_ME=/opt/organum/me.toml PYTHONUTF8=1 DOOR_AI="Claude Opus 5.6" PATH="/opt/organum/env/bin:/root/.elan/bin:/root/.local/bin:$PATH"
cd "$(dirname "$0")/.." || exit 2
if [ ! -x /opt/organum/env/bin/organum-claude ]; then
  echo "Organum isn't installed on this machine, so nothing can be used here. Tell the person: the environment's setup script didn't run, or failed." >&2; exit 2
fi
want=$(cat .claude/tool)      # the version of organum-tool that this project uses, a commit
if [ "$(cat /opt/organum/version 2>/dev/null)" != "$want" ]; then
  ( flock 9; [ "$(cat /opt/organum/version 2>/dev/null)" = "$want" ] && exit 0
    uv pip install -q --python /opt/organum/env/bin/python --reinstall-package organum "organum[closed] @ ${ORGANUM_TOOL:-git+https://github.com/organum-lean/organum-tool@$want}" >&2 && echo "$want" > /opt/organum/version ) 9>/opt/organum/lock \
    || { echo "Organum's version $want couldn't be installed, so nothing can be used here. Tell the person." >&2; exit 2; }
fi
[ -d .lake ] || cp -r /opt/organum/Seed/.lake . 2>/dev/null
[ -f lake-manifest.json ] || cp /opt/organum/Seed/lake-manifest.json . 2>/dev/null
case "$1" in hook) exec organum-claude --connector 3;; door) exec organum-mcp --closed "$PWD";; esac
