#!/usr/bin/env bash
# Publish every nodes/* directory as its own GitHub repo (requires gh CLI, logged in).
#   ./tools/publish.sh YOUR_ORG ../nodes
set -euo pipefail
OWNER="${1:?usage: publish.sh <owner> <nodes-dir>}"
NODES_DIR="${2:?usage: publish.sh <owner> <nodes-dir>}"

for dir in "$NODES_DIR"/node-*/; do
  name="$(basename "$dir")"
  echo "==> $OWNER/$name"
  ( cd "$dir"
    [ -d .git ] || { git init -q -b main; git add -A; git commit -qm "initial: $name"; }
    gh repo view "$OWNER/$name" >/dev/null 2>&1 \
      || gh repo create "$OWNER/$name" --public --source . --push
    git tag -f v1 && git push -f origin main v1
  )
done
echo "Done. Now set repo secrets (gh secret set KAGGLE_KEY -R $OWNER/node-kaggle ...) and update nodes.list."
