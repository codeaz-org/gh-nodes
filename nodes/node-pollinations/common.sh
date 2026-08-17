#!/usr/bin/env bash
# Shared node conventions. Identical in every node repo (nodes are standalone).
set -euo pipefail

# Local mode: load .env if present (never committed; see .env.example)
if [ -f .env ]; then set -a; . ./.env; set +a; fi

NODE_OUT="${NODE_OUT:-./node-out}"
mkdir -p "$NODE_OUT"
: > "$NODE_OUT/outputs.env"

DRY="${NODE_DRY_RUN:-0}"

log() { echo "[node] $*" >&2; }

# emit <key> <value> -> written to node-out/outputs.env (local runner)
# and to $GITHUB_OUTPUT when running inside GitHub Actions.
emit() {
  printf '%s=%s\n' "$1" "$2" >> "$NODE_OUT/outputs.env"
  if [ -n "${GITHUB_OUTPUT:-}" ]; then printf '%s=%s\n' "$1" "$2" >> "$GITHUB_OUTPUT"; fi
}

# pip install that works on GitHub runners AND locked-down local pythons
pipq() { pip3 install -q "$@" 2>/dev/null || pip3 install -q --break-system-packages "$@"; }
