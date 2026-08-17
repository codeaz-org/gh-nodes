#!/usr/bin/env bash
SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SELF_DIR/common.sh"
if [ "$DRY" != "1" ]; then
  python3 -c "import gradio_client" 2>/dev/null || { log "installing gradio_client"; pipq gradio_client; }
fi
python3 "$SELF_DIR/run.py"
