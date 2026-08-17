# node-tts

Text-to-speech on the runner using [Piper](https://github.com/rhasspy/piper). CPU-only and fast.
Kind: `local-runtime`. No secrets.

**Zero-config:** `make run` with no `.env` speaks a built-in sentence with the default voice. Every inference input has a working default.

## Usage (pipeline)

```yaml
- id: voice
  uses: YOUR_ORG/node-tts@v1
  with:
    text_file: ${{ steps.script.outputs.text_file }}
    voice: en_US-amy-medium
    mp3: "true"
```

## Inputs

| input | default | notes |
|---|---|---|
| `text` / `text_file` | — | one required |
| `voice` | `en_US-amy-medium` | any voice from `rhasspy/piper-voices` (auto-downloaded, cached) |
| `mp3` | `false` | transcode via ffmpeg (preinstalled on GitHub runners) |

## Outputs

`audio_file` — path to `speech.wav` (or `speech.mp3`).

## Local testing

```bash
make test          # dry-run
cp .env.example .env
make run           # installs piper-tts via pip, downloads the voice once, synthesizes
afplay node-out/speech.wav   # macOS; use aplay/mpv on linux
```
