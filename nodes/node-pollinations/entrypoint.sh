#!/usr/bin/env bash
SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SELF_DIR/common.sh"

TYPE="${NODE_TYPE:-image}"          # image | text
PROMPT="${NODE_PROMPT:-}"
if [ -z "$PROMPT" ]; then PROMPT="a tiny robot watering a bonsai tree, studio light"; fi
MODEL="${NODE_MODEL:-flux}"
WIDTH="${NODE_WIDTH:-1024}"
HEIGHT="${NODE_HEIGHT:-1024}"
SEED="${NODE_SEED:-$RANDOM}"
TOKEN="${POLLINATIONS_TOKEN:-}"     # optional: registered (seed) tier = better rate limits

if [ "$DRY" = "1" ]; then
  log "dry-run: would call pollinations $TYPE api, model=$MODEL, prompt (${#PROMPT} chars), ${WIDTH}x${HEIGHT}, seed=$SEED, token=$([ -n "$TOKEN" ] && echo yes || echo no)"
  if [ "$TYPE" = "image" ]; then : > "$NODE_OUT/image.jpg"; emit image_file "$NODE_OUT/image.jpg"
  else : > "$NODE_OUT/text.txt"; emit text_file "$NODE_OUT/text.txt"; fi
  exit 0
fi
ENC="$(python3 -c 'import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1], safe=""))' "$PROMPT")"

if [ "$TYPE" = "image" ]; then
  URL="https://image.pollinations.ai/prompt/${ENC}?width=${WIDTH}&height=${HEIGHT}&model=${MODEL}&seed=${SEED}&nologo=true"
  [ -n "$TOKEN" ] && URL="${URL}&token=${TOKEN}"
  DEST="$NODE_OUT/image.jpg"; KEY="image_file"
else
  URL="https://text.pollinations.ai/${ENC}?model=${MODEL}&seed=${SEED}"
  [ -n "$TOKEN" ] && URL="${URL}&token=${TOKEN}"
  DEST="$NODE_OUT/text.txt"; KEY="text_file"
fi

# Anonymous tier is ~1 request / 15s: retry with a matching backoff.
ok=0
for attempt in 1 2 3 4; do
  log "request attempt $attempt"
  if curl -sfL --max-time 300 -o "$DEST" "$URL"; then ok=1; break; fi
  sleep 16
done
[ "$ok" = "1" ] || { log "pollinations request failed after 4 attempts"; exit 1; }
[ -s "$DEST" ] || { log "empty response"; exit 1; }
emit "$KEY" "$DEST"
log "done -> $DEST"
