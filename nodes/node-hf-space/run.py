#!/usr/bin/env python3
"""node-hf-space: call any public Gradio Space as a free API via gradio_client."""
import json, os, pathlib, shutil, sys

def log(msg): print(f"[node-hf-space] {msg}", file=sys.stderr)

def main():
    out = pathlib.Path(os.environ.get("NODE_OUT", "./node-out"))
    out.mkdir(parents=True, exist_ok=True)
    # Working defaults: transcribe a public sample clip with Whisper.
    # Spaces can change their API — if the default breaks, update it here and in node.json.
    DEFAULT_SPACE = "hf-audio/whisper-large-v3"
    DEFAULT_ARGS = '["https://github.com/gradio-app/gradio/raw/main/test/test_files/audio_sample.wav", "transcribe"]'
    space = os.environ.get("NODE_SPACE", "") or DEFAULT_SPACE
    api_name = os.environ.get("NODE_API_NAME", "/predict")
    args = json.loads(os.environ.get("NODE_ARGS", "") or DEFAULT_ARGS)
    if not os.environ.get("NODE_SPACE"):
        log(f"no space given — using the built-in default ({DEFAULT_SPACE})")
    token = os.environ.get("HF_TOKEN") or None
    dry = os.environ.get("NODE_DRY_RUN", "0") == "1"

    if dry:
        log(f"dry-run: would call Space '{space or '<space>'}' api_name='{api_name}' "
            f"with {len(args)} args, hf_token={'yes' if token else 'no'}")
        (out / "result.json").write_text(json.dumps({"dry_run": True}))
        _emit(out, "result_file", str(out / "result.json"))
        return

    from gradio_client import Client  # installed by entrypoint
    try:
        from gradio_client import handle_file
    except ImportError:
        handle_file = None

    # Gradio file-typed params need handle_file() wrapping. Heuristic: any URL arg
    # ending in a media extension gets wrapped; override with NODE_FILE_ARGS="0,2".
    MEDIA = (".wav", ".mp3", ".flac", ".ogg", ".m4a", ".webm",
             ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".mov", ".avi")
    forced = {int(i) for i in os.environ.get("NODE_FILE_ARGS", "").split(",") if i.strip()}
    if handle_file:
        args = [handle_file(a) if isinstance(a, str)
                and (i in forced or (a.startswith("http") and a.lower().endswith(MEDIA)))
                else a for i, a in enumerate(args)]
    log(f"connecting to Space {space}")
    client = Client(space, hf_token=token)
    log(f"calling {api_name} with {len(args)} args")
    result = client.predict(*args, api_name=api_name)

    files = []
    def collect(v):
        if isinstance(v, (list, tuple)):
            for x in v: collect(x)
        elif isinstance(v, dict):
            for x in v.values(): collect(x)
        elif isinstance(v, str) and os.path.isfile(v):
            dest = out / pathlib.Path(v).name
            shutil.copy(v, dest)
            files.append(str(dest))
    collect(result)

    (out / "result.json").write_text(json.dumps(
        {"space": space, "api_name": api_name, "result": repr(result), "files": files}, indent=2))
    _emit(out, "result_file", str(out / "result.json"))
    if files:
        _emit(out, "first_file", files[0])
    log(f"done: {len(files)} file(s) collected")

def _emit(out, key, value):
    line = f"{key}={value}\n"
    with open(out / "outputs.env", "a") as f: f.write(line)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f: f.write(line)

if __name__ == "__main__":
    main()
