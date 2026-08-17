#!/usr/bin/env bash
SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SELF_DIR/common.sh"

SCRIPT="${NODE_SCRIPT:-$SELF_DIR/examples/hello_gpu.py}"   # working default: bundled hello-gpu job
SLUG="${NODE_KERNEL_SLUG:-node-job-$(date +%s)}"
GPU="${NODE_GPU:-true}"
INTERNET="${NODE_INTERNET:-true}"
DATASETS="${NODE_DATASETS:-}"          # comma-separated kaggle dataset refs (user/dataset)
TIMEOUT_MIN="${NODE_TIMEOUT_MIN:-120}"
POLL_S="${NODE_POLL_S:-30}"

if [ "$DRY" = "1" ]; then
  log "dry-run: would push kernel '$SLUG' (gpu=$GPU, internet=$INTERNET, datasets=[$DATASETS]) with script '$SCRIPT', poll every ${POLL_S}s up to ${TIMEOUT_MIN}min, then pull outputs"
  mkdir -p "$NODE_OUT/kaggle"
  emit output_dir "$NODE_OUT/kaggle"
  exit 0
fi

[ -f "$SCRIPT" ] || { log "NODE_SCRIPT must point to a python script"; exit 1; }
[ -n "${KAGGLE_USERNAME:-}" ] && [ -n "${KAGGLE_KEY:-}" ] || { log "KAGGLE_USERNAME and KAGGLE_KEY are required"; exit 1; }

command -v kaggle >/dev/null 2>&1 || { log "installing kaggle CLI"; pipq kaggle; }

ID="${KAGGLE_USERNAME}/${SLUG}"
WORK="$(mktemp -d)"
cp "$SCRIPT" "$WORK/script.py"

DS_JSON="[]"
if [ -n "$DATASETS" ]; then
  DS_JSON="$(python3 -c 'import json,sys; print(json.dumps([d.strip() for d in sys.argv[1].split(",") if d.strip()]))' "$DATASETS")"
fi

python3 - "$WORK/kernel-metadata.json" "$ID" "$SLUG" "$GPU" "$INTERNET" "$DS_JSON" <<'PY'
import json, sys
path, kid, slug, gpu, internet, ds = sys.argv[1:7]
meta = {
  "id": kid, "title": slug, "code_file": "script.py",
  "language": "python", "kernel_type": "script", "is_private": "true",
  "enable_gpu": gpu, "enable_internet": internet,
  "dataset_sources": json.loads(ds), "competition_sources": [], "kernel_sources": []
}
open(path, "w").write(json.dumps(meta, indent=2))
PY

log "pushing kernel $ID"
kaggle kernels push -p "$WORK"

log "polling status (timeout ${TIMEOUT_MIN}min)"
DEADLINE=$(( $(date +%s) + TIMEOUT_MIN * 60 ))
while :; do
  STATUS="$(kaggle kernels status "$ID" 2>&1 || true)"
  log "$STATUS"
  case "$STATUS" in
    *complete*) break ;;
    *error*|*cancel*) log "kernel failed"; exit 1 ;;
  esac
  [ "$(date +%s)" -lt "$DEADLINE" ] || { log "timed out after ${TIMEOUT_MIN}min"; exit 1; }
  sleep "$POLL_S"
done

mkdir -p "$NODE_OUT/kaggle"
kaggle kernels output "$ID" -p "$NODE_OUT/kaggle"
emit output_dir "$NODE_OUT/kaggle"
log "done -> $NODE_OUT/kaggle"
