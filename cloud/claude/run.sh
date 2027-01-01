#!/bin/bash
# Starts Organum's hook or its server. If anything is missing, every tool of Claude stays refused.
O="${ORGANUM_HOME:-/opt/organum}"      # where it is installed; another place only for tries
export ORGANUM_DOOR=mcp__door__ ORGANUM_ME="$O/me.toml" PYTHONUTF8=1 DOOR_AI="Claude Opus 5.6" PATH="$O/env/bin:$HOME/.elan/bin:/root/.elan/bin:/root/.local/bin:$PATH"
cd "$(dirname "$0")/.." || exit 2
if [ ! -x $O/env/bin/organum-claude ]; then
  echo "Organum isn't installed on this machine, so nothing can be used here. Tell the person: the environment's setup script didn't run, or failed." >&2; exit 2
fi
want=$(cat .claude/tool)      # the version of organum-tool that this project uses, a commit
if [ "$(cat $O/version 2>/dev/null)" != "$want" ]; then
  ( flock 9; [ "$(cat $O/version 2>/dev/null)" = "$want" ] && exit 0
    uv pip install -q --python $O/env/bin/python --reinstall-package organum "organum[closed] @ ${ORGANUM_TOOL:-git+https://github.com/organum-lean/organum-tool@$want}" >&2 && echo "$want" > $O/version ) 9>$O/lock \
    || { echo "Organum's version $want couldn't be installed, so nothing can be used here. Tell the person." >&2; exit 2; }
fi
[ -d .lake ] || cp -r $O/Seed/.lake . 2>/dev/null
[ -f lake-manifest.json ] || cp $O/Seed/lake-manifest.json . 2>/dev/null
case "$1" in hook) exec organum-claude --connector 3;; door) exec organum-mcp --closed "$PWD";; esac
