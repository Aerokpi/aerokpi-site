#!/usr/bin/env python3
"""Optimize gallery images and write data/gallery.json from source data plus alt text."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "gallery-source.json"
ALTS = ROOT / "data" / "gallery-alts.json"
RETIRED = ROOT / "data" / "retired.json"
IMAGE_SRC = Path("/tmp/gallery-src/gallery")
OUT = ROOT / "assets" / "img" / "gallery"


def fit(im: Image.Image, max_w: int) -> Image.Image:
    if im.width <= max_w:
        return im
    h = round(im.height * max_w / im.width)
    return im.resize((max_w, h), Image.Resampling.LANCZOS)


def main() -> None:
    source = json.loads(SOURCE.read_text())
    alts = json.loads(ALTS.read_text())
    retired = set()
    if RETIRED.exists():
        retired = {item["id"] for item in json.loads(RETIRED.read_text()).get("retired", [])}
    source = [product for product in source if product["id"] not in retired]
    OUT.mkdir(parents=True, exist_ok=True)
    out = []
    for product in source:
        images = []
        for item in product["images"]:
            name = Path(item["file"]).name
            src = IMAGE_SRC / name
            if not src.exists():
                raise SystemExit(f"missing {src}")
            if name not in alts:
                raise SystemExit(f"missing alt for {name}")
            im = Image.open(src).convert("RGB")
            full = fit(im, 1400)
            thumb = fit(im, 280)
            stem = Path(name).stem
            full_path = OUT / f"{stem}.webp"
            thumb_path = OUT / f"{stem}-thumb.webp"
            full.save(full_path, "WEBP", quality=74, method=6)
            thumb.save(thumb_path, "WEBP", quality=70, method=6)
            images.append({
                "id": stem,
                "src": f"/assets/img/gallery/{stem}.webp",
                "thumb": f"/assets/img/gallery/{stem}-thumb.webp",
                "width": full.width,
                "height": full.height,
                "alt": alts[name],
            })
        out.append({"id": product["id"], "images": images})
    (ROOT / "data" / "gallery.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"prepared {sum(len(p['images']) for p in out)} images for {len(out)} products")


if __name__ == "__main__":
    main()
