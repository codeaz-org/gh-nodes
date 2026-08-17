#!/usr/bin/env bash
SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SELF_DIR/common.sh"

MODEL="${NODE_MODEL:-llama3.2:3b}"
URL="${NODE_OLLAMA_URL:-http://localhost:11434}"
SYSTEM="${NODE_SYSTEM:-}"
FORMAT="${NODE_FORMAT:-}"        # set to "json" to force JSON output
PROMPT="${NODE_PROMPT:-}"
if [ -z "$PROMPT" ] && [ -n "${NODE_PROMPT_FILE:-}" ]; then PROMPT="$(cat "$NODE_PROMPT_FILE")"; fi
# Working default: every inference input must have one (zero-config `make run`)
if [ -z "$PROMPT" ]; then PROMPT="Write a haiku about a library of connected machines."; log "no prompt given — using the built-in default"; fi

if [ "$DRY" = "1" ]; then
  log "dry-run: would ensure server at $URL, pull '$MODEL', generate from prompt (${#PROMPT} chars)"
  printf 'dry-run output\n' > "$NODE_OUT/text.txt"
  emit text_file "$NODE_OUT/text.txt"
  exit 0
fi
# Ensure a server is reachable (install + start only when targeting localhost)
if ! curl -sf "$URL/api/tags" >/dev/null 2>&1; then
  case "$URL" in
    http://localhost*|http://127.0.0.1*)
      if ! command -v ollama >/dev/null 2>&1; then
        log "installing ollama"
        curl -fsSL https://ollama.com/install.sh | sh
      fi
      log "starting ollama server"
      (ollama serve >/dev/null 2>&1 &)
      for _ in $(seq 1 30); do
        curl -sf "$URL/api/tags" >/dev/null 2>&1 && break
        sleep 1
      done
      ;;
    *) log "no ollama server reachable at $URL"; exit 1 ;;
  esac
fi

log "pulling $MODEL (cached pulls are instant)"
python3 - "$URL" "$MODEL" <<'PY'
import json, sys, urllib.request
url, model = sys.argv[1:3]
req = urllib.request.Request(url + "/api/pull",
    data=json.dumps({"name": model}).encode(),
    headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=3600) as r:
    for line in r:
        pass  # drain the pull stream
PY

log "generating"
export _NODE_PROMPT="$PROMPT"
python3 - "$URL" "$MODEL" "$SYSTEM" "$FORMAT" "$NODE_OUT/text.txt" <<'PY'
import json, os, sys, urllib.request
url, model, system, fmt, out = sys.argv[1:6]
body = {"model": model, "prompt": os.environ["_NODE_PROMPT"], "stream": False}
if system: body["system"] = system
if fmt:    body["format"] = fmt
req = urllib.request.Request(url + "/api/generate",
    data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json"})
resp = json.load(urllib.request.urlopen(req, timeout=3600))
with open(out, "w") as f:
    f.write(resp["response"])
print(f"wrote {len(resp['response'])} chars to {out}", file=sys.stderr)
PY
emit text_file "$NODE_OUT/text.txt"
log "done"
