#!/usr/bin/env python3
"""node-civitai: local image generation.

Runs Stable Diffusion via `diffusers` on the local machine. Optional Civitai
version ids can supply a Checkpoint (used as the base) and/or LoRAs (layered
on top of the base). With no Civitai ids, falls back to a small HF base model.
"""
import json, os, pathlib, re, sys, urllib.request

API = "https://civitai.com/api/v1/model-versions/{}"
UA = "Mozilla/5.0 (compatible; node-civitai/1.0)"
DEFAULT_BASE = "stable-diffusion-v1-5/stable-diffusion-v1-5"

def log(msg): print(f"[node-civitai] {msg}", file=sys.stderr)

def fetch_json(url, token):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    if token: req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def download(url, dest_dir, token):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    if token: req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=7200) as r:
        cd = r.headers.get("Content-Disposition", "")
        m = re.search(r'filename="?([^\";]+)"?', cd)
        name = m.group(1) if m else url.rstrip("/").split("/")[-1].split("?")[0]
        dest = dest_dir / name
        if dest.exists() and dest.stat().st_size > 0:
            log(f"reusing cached {name}"); return dest
        with open(dest, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
    return dest

def main():
    out = pathlib.Path(os.environ.get("NODE_OUT", "./node-out"))
    models_dir = out / "models"; models_dir.mkdir(parents=True, exist_ok=True)

    prompt = os.environ.get("NODE_PROMPT") or "a serene mountain lake at dawn, ultra detailed, cinematic lighting"
    negative = os.environ.get("NODE_NEGATIVE_PROMPT", "")
    base = os.environ.get("NODE_BASE_MODEL", DEFAULT_BASE)
    steps = int(os.environ.get("NODE_STEPS", "20"))
    width = int(os.environ.get("NODE_WIDTH", "512"))
    height = int(os.environ.get("NODE_HEIGHT", "512"))
    seed = os.environ.get("NODE_SEED")
    raw = os.environ.get("NODE_VERSION_IDS", "").strip()
    ids = [i.strip() for i in raw.split(",") if i.strip()]
    token = os.environ.get("CIVITAI_TOKEN", "")
    dry = os.environ.get("NODE_DRY_RUN", "0") == "1"

    if dry:
        log(f"dry-run: would generate '{prompt[:40]}...' base={base} loras/ckpts={ids or 'none'}")
        img = out / "image.png"; img.write_bytes(b"")
        with open(out / "outputs.env", "a") as f: f.write(f"image_file={img}\n")
        return

    # Fetch optional Civitai assets; dispatch by model.type.
    ckpt_path = None
    lora_paths = []
    for vid in ids:
        log(f"fetching Civitai version {vid}")
        meta = fetch_json(API.format(vid), token)
        mtype = (meta.get("model") or {}).get("type", "")
        files = meta.get("files") or []
        primary = next((f for f in files if f.get("primary")), files[0] if files else None)
        if not primary:
            log(f"version {vid} has no files, skipping"); continue
        log(f"downloading {primary['name']} ({primary.get('sizeKB', 0)/1024:.0f} MB, type={mtype})")
        dest = download(primary["downloadUrl"], models_dir, token)
        if mtype == "Checkpoint":
            ckpt_path = dest
        elif mtype == "LORA":
            lora_paths.append(dest)
        else:
            log(f"unsupported type '{mtype}' — ignored")

    import torch
    from diffusers import StableDiffusionPipeline

    if torch.cuda.is_available():
        device, dtype = "cuda", torch.float16
    elif torch.backends.mps.is_available():
        device, dtype = "mps", torch.float16
    else:
        device, dtype = "cpu", torch.float32
    log(f"device={device} dtype={dtype}")

    if ckpt_path:
        log(f"loading pipeline from Civitai checkpoint {ckpt_path.name}")
        pipe = StableDiffusionPipeline.from_single_file(str(ckpt_path), torch_dtype=dtype)
    else:
        log(f"loading pipeline from HF base {base}")
        pipe = StableDiffusionPipeline.from_pretrained(base, torch_dtype=dtype)
    pipe = pipe.to(device)
    # ponytail: disable safety checker — this is a user-run node, not a public endpoint
    pipe.safety_checker = None

    for i, lp in enumerate(lora_paths):
        log(f"loading LoRA {lp.name}")
        pipe.load_lora_weights(str(lp.parent), weight_name=lp.name, adapter_name=f"lora_{i}")

    kwargs = {"num_inference_steps": steps, "width": width, "height": height}
    if negative: kwargs["negative_prompt"] = negative
    if seed: kwargs["generator"] = torch.Generator(device=device).manual_seed(int(seed))

    log(f"generating: '{prompt[:60]}...' steps={steps} {width}x{height}")
    image = pipe(prompt, **kwargs).images[0]
    img_path = out / "image.png"
    image.save(img_path)

    for line in (f"image_file={img_path}",):
        with open(out / "outputs.env", "a") as f: f.write(line + "\n")
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as f: f.write(line + "\n")
    log(f"done -> {img_path}")

if __name__ == "__main__":
    main()
