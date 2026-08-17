# node-hf-space

Calls any **public Gradio Space** on HuggingFace as a free API via
[`gradio_client`](https://www.gradio.app/docs/python-client) — this is remote
*execution* on the Space's hardware (including ZeroGPU Spaces), not model pulling.
Thousands of ready-made endpoints: whisper, TTS, upscalers, background removal, image gen.

**Zero-config:** `make run` with no `.env` transcribes a public sample clip via `hf-audio/whisper-large-v3`. URL args ending in media extensions are auto-wrapped with `handle_file`; force-wrap others with `file_args: "0,2"`. If the default Space changes its API, update the default in `run.py`.

## Usage (pipeline)

```yaml
- id: transcript
  uses: YOUR_ORG/node-hf-space@v1
  with:
    space: hf-audio/whisper-large-v3
    api_name: /predict
    args: '["https://example.com/audio.mp3", "transcribe"]'
    hf_token: ${{ secrets.HF_TOKEN }}       # optional: better ZeroGPU quota
```

## Discovering a Space's API

```python
from gradio_client import Client
Client("hf-audio/whisper-large-v3").view_api()
```
That prints every `api_name` and its argument list — copy into `args` as a JSON array.

## Outputs

- `result_file` — `result.json` with the raw result and every returned file collected into `node-out/`
- `first_file` — the first returned file, for easy chaining into the next node

## Local testing

```bash
make test                    # dry-run
cp .env.example .env
make run && cat node-out/result.json
```

Caveat worth documenting per-pipeline: Spaces can change or remove their API at any
time — pin known-good Spaces in your docs repo cookbook.
