#!/usr/bin/env python3
"""Confirm generated catalog pages match data/catalog-source.json."""
from __future__ import annotations

import html as html_lib
import json
import re
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:8080"
SOURCE = json.loads((ROOT / "data" / "catalog-source.json").read_text())
PRODUCTS = json.loads((ROOT / "data" / "products.json").read_text())

REQUIRED = {
    "qauvc": "oee-downtime-loss-tracker",
    "hahsu": "approved-supplier-list",
    "veagi": "manufacturing-quality-kpi-scorecard",
    "kqutb": "calibration-log-gage-tracker",
}


def fetch(path: str) -> str:
    with urllib.request.urlopen(BASE + path, timeout=15) as resp:
        if resp.status != 200:
            raise SystemExit(f"{path} status {resp.status}")
        return resp.read().decode("utf-8", "replace")


def html_escape(value: str) -> str:
    return html_lib.escape(value, quote=True)


def price_label(price: float) -> str:
    if float(price) == 0:
        return "Free"
    if float(price).is_integer():
        return f"${int(price)}"
    return f"${price:.2f}"


def main() -> None:
    errors = []
    if len(SOURCE) != 67 or len(PRODUCTS) != 67:
        errors.append(f"counts source={len(SOURCE)} products={len(PRODUCTS)}")

    by_id = {p["id"]: p for p in PRODUCTS}
    index = fetch("/products/")
    cards = re.findall(r'class="card catalog-card" data-id="([^"]+)"', index)
    if len(cards) != 67 or len(set(cards)) != 67:
        errors.append(f"index catalog cards {len(cards)} unique {len(set(cards))}")

    for item in SOURCE:
        product = by_id.get(item["id"])
        if not product:
            errors.append(f"missing product {item['id']}")
            continue
        if product["buy_url"] != item["long_url"]:
            errors.append(f"buy url mismatch {item['id']}")
        if product["price"] != item["live_price"]:
            errors.append(f"price mismatch {item['id']}")
        if item["id"] in REQUIRED and product["slug"] != REQUIRED[item["id"]]:
            errors.append(f"required slug {item['id']}")
        if item["long_url"] not in index:
            errors.append(f"index missing buy link {item['id']}")
        if price_label(item["live_price"]) not in index:
            errors.append(f"index missing price {item['id']}")
        page_path = f"/products/{product['slug']}/"
        page = fetch(page_path)
        for needle in [
            item["long_url"],
            price_label(item["live_price"]),
            f"https://aerokpi.com/products/{product['slug']}/",
            f"/assets/img/products/{item['id']}-og.jpg",
        ]:
            if needle not in page and needle.replace("https://aerokpi.com", "") not in page:
                errors.append(f"{page_path} missing {needle}")
        if f"<title>" not in page or 'rel="canonical"' not in page or 'property="og:image"' not in page:
            errors.append(f"{page_path} missing seo tags")
        for asset in [product["image"], f"/assets/img/products/{item['id']}-og.jpg"]:
            try:
                fetch(asset)
            except Exception as exc:
                errors.append(f"image {asset}: {exc}")

    # internal links from products index and a sample of pages
    hrefs = set(re.findall(r'(?:href|src)="(/[^"]+)"', index))
    for product in PRODUCTS:
        hrefs.add(f"/products/{product['slug']}/")
    missing = []
    for href in sorted(hrefs):
        path = href.split("#")[0]
        if not path:
            continue
        try:
            urllib.request.urlopen(BASE + path, timeout=15).read(20)
        except Exception as exc:
            missing.append(f"{path} {exc}")
    if missing:
        errors.append("broken internal: " + "; ".join(missing[:12]))

    # calculators still up
    for path in [
        "/cpk-calculator/",
        "/oee-calculator/",
        "/fmea-rpn-action-priority-calculator/",
        "/kanban-two-bin-calculator/",
        "/dpmo-sigma-level-calculator/",
        "/",
        "/services/",
        "/contact/",
    ]:
        fetch(path)

    gallery = json.loads((ROOT / "data" / "gallery.json").read_text())
    source_gallery = json.loads((ROOT / "data" / "gallery-source.json").read_text())
    if len(gallery) != 67 or len(source_gallery) != 67:
        errors.append("gallery product count")
    gallery_by_id = {item["id"]: item["images"] for item in gallery}
    source_by_id = {item["id"]: item["images"] for item in source_gallery}
    image_total = 0
    for item in SOURCE:
        product = by_id[item["id"]]
        images = gallery_by_id.get(item["id"], [])
        expected = source_by_id.get(item["id"], [])
        if len(images) != len(expected):
            errors.append(f"gallery count {item['id']}")
        page = fetch(f"/products/{product['slug']}/")
        for image, src_item in zip(images, expected):
            image_total += 1
            stem = Path(src_item["file"]).name.replace(".jpg", "")
            if image["id"] != stem:
                errors.append(f"gallery order {item['id']} {stem}")
            if image["src"] not in page:
                errors.append(f"{product['slug']} missing {image['src']}")
            if len(images) > 1 and image["thumb"] not in page:
                errors.append(f"{product['slug']} missing {image['thumb']}")
            for asset in (image["src"], image["thumb"]):
                try:
                    fetch(asset)
                except Exception as exc:
                    errors.append(f"gallery image {asset}: {exc}")
            if image["alt"] not in page and html_escape(image["alt"]) not in page:
                errors.append(f"{product['slug']} missing alt for {stem}")
        if len(images) == 1 and ("gallery-thumbs" in page or "gallery-controls" in page):
            errors.append(f"{product['slug']} single image has gallery controls")
        if len(images) > 1 and "gallery-thumbs" not in page:
            errors.append(f"{product['slug']} missing thumbnails")
    if image_total != 227:
        errors.append(f"gallery image total {image_total}")

    sitemap = (ROOT / "sitemap.xml").read_text()
    for product in PRODUCTS:
        loc = f"https://aerokpi.com/products/{product['slug']}/"
        if loc not in sitemap:
            errors.append(f"sitemap missing {loc}")

    if errors:
        print("FAIL")
        for err in errors:
            print(" -", err)
        raise SystemExit(1)
    print("PASS 67 products, pages, images, buy links, sitemap, galleries, and core pages")


if __name__ == "__main__":
    main()
