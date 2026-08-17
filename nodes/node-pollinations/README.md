# node-pollinations

Image / text generation via [pollinations.ai](https://pollinations.ai). Pure API node — nothing
runs on the runner. Flux image generation is free and unlimited; anonymous usage is rate-limited
(~1 req/15s), and a **free** registered token (seed tier, auth.pollinations.ai) lifts that to ~1 req/5s.
Heavier models (turbo, kontext, gpt-image, video) are metered via Pollen credits on `gen.pollinations.ai`.

**Zero-config:** `make run` with no `.env` renders the default prompt with free Flux. Every inference input has a working default.

## Usage (pipeline)

```yaml
- id: frame
  uses: YOUR_ORG/node-pollinations@v1
  with:
    prompt: "isometric watercolor city at dusk"
    model: flux
    width: "1280"
    height: "720"
    token: ${{ secrets.POLLINATIONS_TOKEN }}   # optional
```

## Inputs / outputs

`type` (image|text), `prompt` (required), `model` (default `flux`), `width`, `height`, `seed`, `token`.
Outputs: `image_file` or `text_file`.

Note: identical prompt+seed can be served from Pollinations' cache — vary the seed for variations.

## Local testing

```bash
make test                    # dry-run
cp .env.example .env
make run && open node-out/image.jpg
```
