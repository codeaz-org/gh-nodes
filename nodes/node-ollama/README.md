# node-ollama

Runs a prompt against an [Ollama](https://ollama.com) model **on the runner itself** (CPU).
Kind: `local-runtime`. No secrets, no external APIs.

**Zero-config:** `make run` with no `.env` generates a haiku with `llama3.2:3b`. Every inference input has a working default.

## Usage (pipeline)

```yaml
- id: script
  uses: YOUR_ORG/node-ollama@v1
  with:
    model: qwen2.5:3b
    prompt: "Write a 60-second video script about the ocean."
- run: cat ${{ steps.script.outputs.text_file }}
```

## Inputs

| input | default | notes |
|---|---|---|
| `model` | `llama3.2:3b` | any Ollama tag; CPU-viable list below |
| `prompt` / `prompt_file` | — | one of the two is required |
| `system` | — | system prompt |
| `format` | — | set `json` to force valid JSON output |
| `ollama_url` | `http://localhost:11434` | point at an already-running server |

## Outputs

`text_file` — path to the generated text (also in `node-out/outputs.env`).

## CPU-viable models (4 vCPU / 16 GB runner)

`llama3.2:1b`, `llama3.2:3b`, `qwen2.5:3b`, `gemma2:2b`, `phi4-mini` are comfortable.
`qwen2.5:7b-instruct-q4_K_M`, `mistral:7b-instruct-q4_K_M` work but are slow (~2–4 tok/s).
Always cache `~/.ollama/models` (the action does this) — pulls otherwise dominate run time.

## Local testing

```bash
make test                      # dry-run, no network
cp .env.example .env           # then edit
make run                       # real run; installs/starts ollama if needed
```

If you already run Ollama on your machine, set `NODE_OLLAMA_URL=http://localhost:11434`
in `.env` and the node will reuse it (no install, models already pulled).
