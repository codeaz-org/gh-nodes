# node-kaggle

Compute node: runs a Python script as a **Kaggle kernel** (free GPU: T4×2 / P100),
polls until it completes, then pulls everything the script wrote to `/kaggle/working`
back onto the runner. This is the motionforge pattern, generalized.

**Zero-config (plus secrets):** with only `KAGGLE_USERNAME`/`KAGGLE_KEY` set, `make run` submits the bundled `examples/hello_gpu.py`, which writes `nvidia-smi -L` output — proving the whole submit→poll→pull loop and the GPU in one shot.

Same job contract as `node-modal` — swap backends without touching the pipeline.

## Usage (pipeline)

```yaml
- id: render
  uses: YOUR_ORG/node-kaggle@v1
  with:
    script: ./jobs/sd_render.py
    kernel_slug: sd-render
    datasets: "youruser/sd-models"     # inputs mount at /kaggle/input/sd-models
  env:
    KAGGLE_USERNAME: ${{ secrets.KAGGLE_USERNAME }}
    KAGGLE_KEY:      ${{ secrets.KAGGLE_KEY }}
- run: ls ${{ steps.render.outputs.output_dir }}
```

## Job contract (what your script must do)

- Read inputs from `/kaggle/input/<dataset-slug>/` (attach via the `datasets` input).
- Write every result to `/kaggle/working/` — that's what comes back as `output_dir`.
- `pip install` anything you need at the top of the script (internet is on by default).

## Limits (document-worthy)

~30 GPU-hours/week, 12h max session, T4×2/P100, GPU needs a phone-verified account.
Reusing the same `kernel_slug` versions the same kernel instead of littering new ones.

## Local testing

```bash
make test                          # dry-run: prints the full plan, no submission
cp .env.example .env               # add KAGGLE_USERNAME / KAGGLE_KEY
make run                           # real submit + poll + pull, driven from your machine
```

Local "testing" here means the submit/poll/pull logic runs on your machine while the
job still executes on Kaggle — which is exactly the part that breaks, so that's what you test.
