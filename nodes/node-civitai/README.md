# node-civitai

Local image generation with [Stable Diffusion](https://huggingface.co/docs/diffusers) via `diffusers`.
Optionally uses [Civitai](https://civitai.com) checkpoints as the base and LoRAs on top.

**Zero-config:** `make run` with no `.env` generates a 512×512 landscape from the built-in prompt using HF SD 1.5. First run downloads ~4 GB of model weights (cached under `~/.cache/huggingface/`) plus the torch/diffusers stack.

## Inputs

| env var | default | notes |
|---|---|---|
| `NODE_PROMPT` | scenic landscape | text prompt |
| `NODE_NEGATIVE_PROMPT` | (empty) | negative prompt |
| `NODE_VERSION_IDS` | (empty) | Civitai version ids, comma-separated. Checkpoint → base, LORA → layered |
| `NODE_BASE_MODEL` | `stable-diffusion-v1-5/stable-diffusion-v1-5` | HF repo used when no Civitai checkpoint |
| `NODE_STEPS` / `NODE_WIDTH` / `NODE_HEIGHT` / `NODE_SEED` | `20` / `512` / `512` / random | sampler config |
| `CIVITAI_TOKEN` | (empty) | required for gated Civitai models |

## Output

`node-out/image.png` — plus `image_file=` written to `outputs.env` / `$GITHUB_OUTPUT`.

## Local

```bash
make test                     # dry-run: no downloads, no torch install
make run                      # real run
make run CLEAN=1              # no external cache for this node (see Makefile)
make run CLEAN_OUT=1          # wipe node-out first
```

## Where do I find a Civitai version id?

On any model page, each version's download URL looks like
`civitai.com/api/download/models/128713` — that number is the version id.

## GPU

`diffusers` auto-selects CUDA → MPS → CPU. CPU works, but expect ~1 min per image at 512×512, 20 steps.
