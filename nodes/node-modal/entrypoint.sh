#!/usr/bin/env bash
SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SELF_DIR/common.sh"

SCRIPT="${NODE_SCRIPT:-$SELF_DIR/examples/hello_gpu.py}"   # working default: bundled hello-gpu job
GPU="${NODE_GPU:-T4}"
PIP="${NODE_PIP:-}"
INPUT_DIR="${NODE_INPUT_DIR:-}"
TIMEOUT_S="${NODE_TIMEOUT_S:-3600}"

if [ "$DRY" = "1" ]; then
  log "dry-run: would run '$SCRIPT' on Modal gpu=$GPU, pip=[$PIP], input_dir='$INPUT_DIR', timeout=${TIMEOUT_S}s"
  mkdir -p "$NODE_OUT/modal"
  emit output_dir "$NODE_OUT/modal"
  exit 0
fi

[ -f "$SCRIPT" ] || { log "NODE_SCRIPT must point to a python script defining main(input_dir, output_dir)"; exit 1; }
[ -n "${MODAL_TOKEN_ID:-}" ] && [ -n "${MODAL_TOKEN_SECRET:-}" ] || { log "MODAL_TOKEN_ID and MODAL_TOKEN_SECRET are required"; exit 1; }

command -v modal >/dev/null 2>&1 || { log "installing modal"; pipq modal; }

export NODE_SCRIPT="$SCRIPT" NODE_GPU="$GPU" NODE_PIP="$PIP" NODE_INPUT_DIR="$INPUT_DIR" NODE_TIMEOUT_S="$TIMEOUT_S" NODE_OUT
log "running on Modal (gpu=$GPU)"
modal run "$SELF_DIR/modal_wrapper.py"
emit output_dir "$NODE_OUT/modal"
log "done -> $NODE_OUT/modal"
