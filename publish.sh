#!/bin/sh
# Rebuild the page from the vault note and push it if it changed.
# Run every 10 minutes by cv-publish.timer; `./publish.sh now` skips the wait.
set -eu
cd "$(dirname "$0")"
note="$HOME/knowledge_graph/trabajo/cv.md"

# Still being edited: leave it for the next run
if [ "${1:-}" != now ] && [ -n "$(find "$note" -mmin -5)" ]; then exit 0; fi

python3 build.py "$note" index.html.new
mv index.html.new index.html
if [ -n "$(git status --porcelain -- index.html)" ]; then
  git add index.html
  git commit -q -m "Update CV" -- index.html
fi
# Also retries a push that failed earlier
if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main)" ]; then
  git push -q origin main
fi
