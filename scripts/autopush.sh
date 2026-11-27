#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

echo "Watching palettes/ — new sprites will be pushed automatically."
while inotifywait -qq -r -e close_write,create,delete,move palettes/; do
  sleep 5
  git add -A palettes
  if ! git diff --cached --quiet; then
    git commit -qm "Update palettes $(date '+%Y-%m-%d %H:%M')"
    git push -q && echo "$(date '+%H:%M') pushed — site updates in ~1 minute."
  fi
done
