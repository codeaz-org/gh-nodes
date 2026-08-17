# node-modal

Compute node: runs a Python job on [Modal](https://modal.com) serverless GPU.
**Identical job contract to `node-kaggle`** — your script defines
`main(input_dir, output_dir)`, inputs are shipped up, outputs come back.
Swap Kaggle↔Modal by changing one `uses:` line.

**Zero-config (plus secrets):** with only `MODAL_TOKEN_ID`/`MODAL_TOKEN_SECRET` set, `make run` executes the bundled `examples/hello_gpu.py` on a T4 and brings back `nvidia-smi -L` output.

## Usage (pipeline)

```yaml
- id: render
  uses: YOUR_ORG/node-modal@v1
  with:
    script: ./jobs/sd_render.py
    gpu: A10G
    pip: "torch,diffusers,transformers,accelerate,safetensors"
    input_dir: ${{ steps.model.outputs.models_dir }}   # e.g. from node-civitai
  env:
    MODAL_TOKEN_ID:     ${{ secrets.MODAL_TOKEN_ID }}
    MODAL_TOKEN_SECRET: ${{ secrets.MODAL_TOKEN_SECRET }}
```

## Job contract

```python
def main(input_dir: str, output_dir: str) -> None:
    # read from input_dir, write results to output_dir — that's it
    ...
```

## Notes

- GPU types: `T4`, `L4`, `A10G`, `A100`, `H100`. Free monthly credits on the starter
  plan cover a lot of short jobs; check modal.com/pricing for the current amount.
- Files travel in-memory through the function call — fine for scripts + a few hundred MB.
  For multi-GB checkpoints, mount a `modal.Volume` in your script instead and pass paths.

## Local testing

```bash
make test                          # dry-run: full plan, nothing submitted
cp .env.example .env               # add MODAL_TOKEN_ID / MODAL_TOKEN_SECRET
make run                           # real remote run driven from your machine
```

Like node-kaggle, "local" means the submission/transfer logic runs on your machine
while compute happens on Modal — the wiring is what you're testing.
