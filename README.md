# gh-nodes starter kit

A library of composable AI "nodes" where **each node is a GitHub Action** (its own repo),
pipelines are plain workflows chaining `uses:` steps, and every node also runs locally
with the exact same code path.

```
nodes/
  node-ollama/         local-runtime  prompt -> text (CPU ollama on the runner)
  node-tts/            local-runtime  text -> wav/mp3 (piper)
  node-pollinations/   api            prompt -> image/text (flux free & unlimited)
  node-civitai/        provisioning   version ids -> model bundle (feeds compute nodes)
  node-kaggle/         compute        script -> output dir (free GPU, motionforge pattern)
  node-modal/          compute        script -> output dir (serverless GPU, same contract)
  node-hf-space/       api            call any public Gradio Space as a free API
docs-repo/             documentation + registry.json + local runner + cookbook
```

## Quick start

```bash
# 1. Test any node with zero credentials
cd nodes/node-pollinations && make test

# 2. Real local run
cp .env.example .env && make run

# 3. Whole pipeline locally
cd ../../docs-repo
pip install pyyaml
python tools/noderun.py cookbook/story-to-audio.local.yml --dry   # wiring check
python tools/noderun.py cookbook/story-to-audio.local.yml         # real run

# 4. Publish (requires gh CLI)
./tools/publish.sh YOUR_ORG ../nodes
# then: create the docs repo from docs-repo/, edit nodes.list, run the sync workflow
```

## The one convention that makes local testing free

`action.yml` never contains logic — it only maps inputs to `NODE_*` env vars and calls
`entrypoint.sh`. Local run, `make test` dry-run, noderun pipelines, and CI all execute
the identical script. See docs-repo/README.md for all conventions and the node taxonomy.
