#!/usr/bin/env bash
SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SELF_DIR/common.sh"

TEXT="${NODE_TEXT:-}"
if [ -z "$TEXT" ] && [ -n "${NODE_TEXT_FILE:-}" ]; then TEXT="$(cat "$NODE_TEXT_FILE")"; fi
if [ -z "$TEXT" ]; then TEXT="Hello. This is the default voice of the node library, speaking so you know everything works."; log "no text given — using the built-in default"; fi
VOICE="${NODE_VOICE:-en_US-amy-medium}"
MP3="${NODE_MP3:-false}"

if [ "$DRY" = "1" ]; then
  log "dry-run: would synthesize ${#TEXT} chars with piper voice '$VOICE' (mp3=$MP3)"
  : > "$NODE_OUT/speech.wav"
  emit audio_file "$NODE_OUT/speech.wav"
  exit 0
fi
command -v piper >/dev/null 2>&1 || { log "installing piper-tts"; pipq piper-tts; }

CACHE="${PIPER_CACHE:-$HOME/.cache/piper}"
mkdir -p "$CACHE"
[ -f "$CACHE/$VOICE.onnx" ] || { log "downloading voice $VOICE"; python3 -m piper.download_voices "$VOICE" --data-dir "$CACHE"; }
log "synthesizing with voice $VOICE"
printf '%s' "$TEXT" | piper \
  --model "$VOICE" \
  --data-dir "$CACHE" \
  --output_file "$NODE_OUT/speech.wav"

OUT_FILE="$NODE_OUT/speech.wav"
if [ "$MP3" = "true" ] && command -v ffmpeg >/dev/null 2>&1; then
  ffmpeg -y -loglevel error -i "$NODE_OUT/speech.wav" "$NODE_OUT/speech.mp3"
  OUT_FILE="$NODE_OUT/speech.mp3"
fi
emit audio_file "$OUT_FILE"
log "done -> $OUT_FILE"
