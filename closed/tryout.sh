#!/usr/bin/env bash
# A closed project with a made-up table, to try whether everything works:  bash tryout.sh
set -euo pipefail
to=${1:-$HOME/Closed}
[ -e "$to" ] && { echo "$to exists already. Nothing was changed."; exit 1; }
mkdir -p "$(dirname "$to")"; cd "$(dirname "$to")"
organum new "$(basename "$to")" "${@:2}"
cd "$to"; organum withdraw --example; mkdir -p data/originals
t=$(mktemp); { echo "study,finished,worked"; for i in $(seq 1 40); do echo "made up $i,$([ $((i % 5)) = 0 ] && echo false || echo true),$([ $((i % 3)) = 0 ] && echo true || echo false)"; done; } > "$t"
f=$(sha256sum "$t" | cut -c1-16).csv; mv "$t" "data/originals/$f"; chmod 644 "data/originals/$f"
echo; echo "✓ Ready in $to. The saved table is $f"
