#!/usr/bin/env bash
SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SELF_DIR/common.sh"

if [ "$DRY" != "1" ]; then
  python3 -c "import diffusers, torch, transformers, accelerate, safetensors, peft" 2>/dev/null \
    || { log "installing diffusers stack (torch + friends — first run downloads ~3 GB)"; \
         pipq diffusers transformers accelerate safetensors peft torch; }
fi

python3 "$SELF_DIR/run.py"
