"""Static Modal wrapper implementing the compute-node contract.

The user script must define:  main(input_dir: str, output_dir: str) -> None
Everything written to output_dir comes back to the runner under node-out/modal/.
Configured entirely via env vars (read at import time by `modal run`).
"""
import os
import pathlib

import modal

DEPS = [d.strip() for d in os.environ.get("NODE_PIP", "").split(",") if d.strip()]
GPU = os.environ.get("NODE_GPU", "T4")
TIMEOUT_S = int(os.environ.get("NODE_TIMEOUT_S", "3600"))

app = modal.App("node-modal-job")
image = modal.Image.debian_slim(python_version="3.11")
if DEPS:
    image = image.pip_install(*DEPS)


@app.function(gpu=GPU, image=image, timeout=TIMEOUT_S)
def run_remote(files: dict) -> dict:
    import importlib.util
    import pathlib
    import tempfile

    root = pathlib.Path(tempfile.mkdtemp())
    inp, out = root / "in", root / "out"
    inp.mkdir(); out.mkdir()

    script = files.pop("__script__.py")
    for rel, data in files.items():
        p = inp / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    sp = root / "user_script.py"
    sp.write_bytes(script)
    spec = importlib.util.spec_from_file_location("user_script", sp)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.main(str(inp), str(out))

    return {str(p.relative_to(out)): p.read_bytes() for p in out.rglob("*") if p.is_file()}


@app.local_entrypoint()
def entry():
    files = {"__script__.py": pathlib.Path(os.environ["NODE_SCRIPT"]).read_bytes()}
    ind = os.environ.get("NODE_INPUT_DIR", "")
    if ind:
        base = pathlib.Path(ind)
        for p in base.rglob("*"):
            if p.is_file():
                files[str(p.relative_to(base))] = p.read_bytes()

    result = run_remote.remote(files)

    outdir = pathlib.Path(os.environ.get("NODE_OUT", "./node-out")) / "modal"
    for rel, data in result.items():
        t = outdir / rel
        t.parent.mkdir(parents=True, exist_ok=True)
        t.write_bytes(data)
    print(f"wrote {len(result)} files to {outdir}")
