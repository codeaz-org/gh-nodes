#!/usr/bin/env python3
"""Pull node.json + README.md from every repo in nodes.list.

Writes docs/nodes/<name>.md and merges manifests into registry.json.
Run by .github/workflows/sync.yml (cron + manual dispatch).
"""
import datetime, json, pathlib, sys, urllib.error, urllib.request

RAW = "https://raw.githubusercontent.com/{slug}/main/{path}"
ROOT = pathlib.Path(__file__).resolve().parents[1]

def fetch(slug, path):
    try:
        with urllib.request.urlopen(RAW.format(slug=slug, path=path), timeout=30) as r:
            return r.read().decode()
    except urllib.error.HTTPError as e:
        print(f"  !! {slug}/{path}: HTTP {e.code}", file=sys.stderr)
        return None

def main():
    slugs = [l.strip() for l in (ROOT / "nodes.list").read_text().splitlines()
             if l.strip() and not l.startswith("#")]
    registry = {"generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "nodes": []}
    docs_dir = ROOT / "docs" / "nodes"; docs_dir.mkdir(parents=True, exist_ok=True)

    for slug in slugs:
        print(f"syncing {slug}")
        manifest_raw = fetch(slug, "node.json")
        readme = fetch(slug, "README.md")
        if not manifest_raw:
            continue
        manifest = json.loads(manifest_raw)
        manifest["repo"] = f"https://github.com/{slug}"
        manifest["uses"] = f"{slug}@v1"
        registry["nodes"].append(manifest)
        if readme:
            header = f"<!-- AUTO-SYNCED from {slug} — edit there, not here -->\n\n"
            (docs_dir / f"{manifest['name']}.md").write_text(header + readme)

    (ROOT / "registry.json").write_text(json.dumps(registry, indent=2))
    print(f"registry.json: {len(registry['nodes'])} nodes")

if __name__ == "__main__":
    main()
