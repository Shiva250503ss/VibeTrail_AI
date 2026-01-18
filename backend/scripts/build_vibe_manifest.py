#!/usr/bin/env python3
import os, json
BASE = os.path.join(os.path.dirname(__file__), "..", "assets", "vibes")
PUBLIC_PREFIX = "/assets/vibes"

def list_imgs(p):
    exts = {".jpg",".jpeg",".png",".webp"}
    return [f for f in os.listdir(p) if os.path.splitext(f)[1].lower() in exts]

def main():
    manifest = {}
    for vibe_id in os.listdir(BASE):
        path = os.path.join(BASE, vibe_id)
        if not os.path.isdir(path):
            continue
        files = sorted(list_imgs(path))[:12]
        manifest[vibe_id] = [
            {
              "url": f"{PUBLIC_PREFIX}/{vibe_id}/{fn}",
              "alt_text": f"{vibe_id} image",
              "description": f"{vibe_id} style image"
            } for fn in files
        ]
    out = os.path.join(BASE, "manifest.json")
    with open(out, "w") as f: json.dump(manifest, f, indent=2)
    print(f"Wrote {out}")

if __name__ == "__main__":
    main()