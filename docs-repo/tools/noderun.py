#!/usr/bin/env python3
"""noderun — run a node pipeline locally, no GitHub involved.

    pip install pyyaml
    python tools/noderun.py pipeline.yml [--dry]

Pipeline format (see cookbook/*.local.yml):

    steps:
      - id: script
        node: ../nodes/node-ollama        # path to a node checkout
        with:
          model: qwen2.5:3b
          prompt: "write a haiku"
      - id: voice
        node: ../nodes/node-tts
        with:
          text_file: ${steps.script.outputs.text_file}

Rules mirrored from CI: input `foo` -> env NODE_FOO; each step gets its own
NODE_OUT under runs/<timestamp>/<id>/; outputs are read from outputs.env.
Secrets come from your shell env or a .env next to the pipeline file.
"""
import os, pathlib, re, subprocess, sys, time

try:
    import yaml
except ImportError:
    sys.exit("pyyaml required: pip install pyyaml")

REF = re.compile(r"\$\{steps\.([\w-]+)\.outputs\.([\w-]+)\}")

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    if not args:
        sys.exit(__doc__)
    pipeline_path = pathlib.Path(args[0]).resolve()
    pipe = yaml.safe_load(pipeline_path.read_text())

    env_file = pipeline_path.parent / ".env"
    base_env = dict(os.environ)
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                base_env.setdefault(k, v)

    run_dir = pathlib.Path("runs") / time.strftime("%Y%m%d-%H%M%S")
    outputs = {}

    for step in pipe["steps"]:
        sid = step["id"]
        node = (pipeline_path.parent / step["node"]).resolve()
        entry = node / "entrypoint.sh"
        if not entry.exists():
            sys.exit(f"[{sid}] no entrypoint.sh in {node}")

        env = dict(base_env)
        for k, v in (step.get("with") or {}).items():
            env["NODE_" + k.upper()] = REF.sub(
                lambda m: outputs[m.group(1)][m.group(2)], str(v))
        step_out = (run_dir / sid).resolve()
        step_out.mkdir(parents=True, exist_ok=True)
        env["NODE_OUT"] = str(step_out)
        if dry:
            env["NODE_DRY_RUN"] = "1"

        print(f"==> {sid} ({node.name}){' [dry]' if dry else ''}")
        subprocess.run(["bash", str(entry)], env=env, check=True)

        o = {}
        oe = step_out / "outputs.env"
        if oe.exists():
            for line in oe.read_text().splitlines():
                if "=" in line:
                    k, v = line.split("=", 1)
                    o[k] = v
        outputs[sid] = o
        for k, v in o.items():
            print(f"    {k} = {v}")

    print(f"\npipeline complete -> {run_dir}")

if __name__ == "__main__":
    main()
