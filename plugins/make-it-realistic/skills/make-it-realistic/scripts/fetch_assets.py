#!/usr/bin/env python3
"""Search and download CC0 textures, models and HDRIs from Poly Haven.

  python fetch_assets.py search textures grass
  python fetch_assets.py search models rock
  python fetch_assets.py get <asset_id> --res 1k --out public/assets

Ask the user before downloading: name the assets and their size (shown first).
A product that uses this API should credit "Powered by Poly Haven".
"""
import argparse, hashlib, json, os, sys, urllib.request

API = os.environ.get("POLYHAVEN_API", "https://api.polyhaven.com")
AGENT = "make-it-realistic/1.0 (https://github.com/iMegz/MakeItRealistic)"
MAPS = ("Diffuse", "nor_gl", "Rough", "AO", "Displacement")


def read(url):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def search(kind, words, limit):
    assets = json.loads(read(f"{API}/assets?type={kind}"))
    hits = []
    for key, a in assets.items():
        text = " ".join([key, a.get("name", ""), a.get("category", "") or "", *a.get("tags", [])]).lower()
        if all(w.lower() in text for w in words):
            hits.append((a.get("download_count", 0), key, a.get("name", key)))
    for _, key, name in sorted(hits, reverse=True)[:limit]:
        print(f"{key:40s} {name}")
    if not hits:
        print("No match. Try one broader word.")


def pick(node, res, formats):
    """node is {resolution: {format: file}}. Take the asked resolution, else the smallest."""
    if not node:
        return None
    level = node.get(res) or node[sorted(node, key=lambda k: int(k.rstrip("k")))[0]]
    return next((level[f] for f in formats if f in level), None)


def plan(files, res):
    """Return [(relative_path, file_info)] for one asset of any type."""
    name = lambda f: f["url"].split("?")[0].rsplit("/", 1)[-1]
    if "hdri" in files:
        f = pick(files["hdri"], res, ("hdr", "exr"))
        return [(name(f), f)]
    model = pick(files.get("gltf"), res, ("gltf",))
    if model and "Diffuse" not in files:  # textures also offer gltf, but want plain maps
        return [(name(model), model)] + list(model.get("include", {}).items())
    out = [pick(files.get(m), res, ("jpg", "png")) for m in MAPS]
    out = [(name(f), f) for f in out if f]
    if not out and model:
        return [(name(model), model)] + list(model.get("include", {}).items())
    return out


def get(asset, res, out, yes):
    items = plan(json.loads(read(f"{API}/files/{asset}")), res)
    if not items:
        sys.exit("Nothing downloadable found for " + asset)
    root = os.path.realpath(os.path.join(out, asset))
    for rel, f in items:
        print(f"  {rel}  {f.get('size', 0) / 1e6:.1f} MB")
    print(f"Total {sum(f.get('size', 0) for _, f in items) / 1e6:.1f} MB into {root}")
    if not yes:
        print("Nothing downloaded. Run again with --yes once the user agrees.")
        return
    for rel, f in items:
        path = os.path.realpath(os.path.join(root, rel))
        if os.path.commonpath([root, path]) != root:
            sys.exit("Refusing a path outside the asset folder: " + rel)
        data = read(f["url"])
        if f.get("md5") and hashlib.md5(data).hexdigest() != f["md5"]:
            sys.exit("Checksum mismatch: " + rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as h:
            h.write(data)
    print("Done. Source: Poly Haven (CC0).")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("kind", choices=["textures", "models", "hdris"])
    s.add_argument("words", nargs="+")
    s.add_argument("--limit", type=int, default=12)
    g = sub.add_parser("get")
    g.add_argument("asset")
    g.add_argument("--res", default="1k")
    g.add_argument("--out", default="assets")
    g.add_argument("--yes", action="store_true")
    a = p.parse_args()
    search(a.kind, a.words, a.limit) if a.cmd == "search" else get(a.asset, a.res, a.out, a.yes)


if __name__ == "__main__":
    main()
