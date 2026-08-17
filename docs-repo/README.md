# nodes — the documentation & registry repo

One repo that documents every node in the library. Node docs are **never edited here** —
each node repo owns its `README.md` + `node.json`, and the sync workflow pulls them in,
so docs can't drift from the nodes.

## What lives here

| path | what |
|---|---|
| `docs/nodes/*.md` | auto-synced copy of every node's README (do not edit) |
| `registry.json` | auto-generated merge of every node's `node.json` — the machine-readable entry point an AI reads to compose pipelines |
| `nodes.list` | the list of node repos to sync (this you DO edit) |
| `schema/node.schema.json` | what a valid `node.json` looks like |
| `cookbook/` | working example pipelines (GitHub workflow + local versions) |
| `tools/noderun.py` | local pipeline runner |
| `tools/publish.sh` | push each node dir to its own GitHub repo |

## Node taxonomy

| kind | nodes | interface shape |
|---|---|---|
| `local-runtime` | node-ollama, node-tts | params → files, runs on the runner itself |
| `api` | node-pollinations, node-hf-space | params → files, remote free API |
| `provisioning` | node-civitai | ids → normalized model bundle (feeds compute nodes) |
| `compute` | node-kaggle, node-modal | **shared job contract**: script + input_dir → output_dir |

The compute contract is the composability keystone: `civitai → kaggle` and
`civitai → modal` are the same pipeline with one `uses:` line changed.

## Conventions (all nodes follow these)

1. `action.yml` is a thin wrapper — **all logic lives in `entrypoint.sh`**, so local runs
   and CI runs are literally the same code path.
2. Input `foo` maps to env var `NODE_FOO`. Secrets keep their canonical names:
   `KAGGLE_USERNAME`, `KAGGLE_KEY`, `MODAL_TOKEN_ID`, `MODAL_TOKEN_SECRET`,
   `CIVITAI_TOKEN`, `HF_TOKEN`, `POLLINATIONS_TOKEN`.
3. Every node writes outputs under `$NODE_OUT` (default `./node-out/`) and records
   key=value pairs in **both** `$GITHUB_OUTPUT` (CI) and `node-out/outputs.env` (local runner).
4. Outputs are always **file/dir paths**, never inline content (no size limits, easy chaining).
5. Every node supports `NODE_DRY_RUN=1` (`make test`): validates wiring and prints the full
   plan with zero network calls and zero credentials.
6. Every node ships `.env.example`, a `Makefile` (`test` / `run` / `clean`), and a smoke workflow.
7. **Every inference input has a working default.** `make run` with no `.env` produces real
   output on every node (compute nodes still need their platform secrets). Each node is its
   own living demo — a new node isn't done until the zero-config run works.

## Local testing — per node and per pipeline

```bash
# one node
cd node-tts && make test            # dry-run
cp .env.example .env && make run    # real run

# a whole pipeline, no GitHub involved
pip install pyyaml
python tools/noderun.py cookbook/story-to-audio.local.yml
```

For full workflow-YAML fidelity (step outputs, composite actions), use
[nektos/act](https://github.com/nektos/act): `act -W .github/workflows/pipeline.yml --secret-file .secrets`.
Note act's cache behaves differently and some contexts are stubbed — use it for wiring checks,
`make run` for node logic, and a real push for final verification.

## Adding a node

1. Copy any existing node repo as a template (they're all the same shape).
2. Implement `entrypoint.sh` (+ optional `run.py`), keep `action.yml` thin.
3. Fill `node.json` honestly — **limits and quotas included**; that's the point of this library.
4. Add the repo slug to `nodes.list` here. The sync workflow does the rest.
