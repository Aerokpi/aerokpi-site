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
SOURCE_ALL = json.loads((ROOT / "data" / "catalog-source.json").read_text())
RETIRED = json.loads((ROOT / "data" / "retired.json").read_text()).get("retired", [])
RETIRED_IDS = {item["id"] for item in RETIRED}
SOURCE = [item for item in SOURCE_ALL if item["id"] not in RETIRED_IDS]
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
    if len(SOURCE) != 70 or len(PRODUCTS) != 70:
        errors.append(f"counts source={len(SOURCE)} products={len(PRODUCTS)}")

    by_id = {p["id"]: p for p in PRODUCTS}
    index = fetch("/products/")
    cards = re.findall(r'class="card catalog-card" data-id="([^"]+)"', index)
    if len(cards) != 70 or len(set(cards)) != 70:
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
    gallery = [item for item in gallery if item["id"] not in RETIRED_IDS]
    source_gallery = [item for item in source_gallery if item["id"] not in RETIRED_IDS]
    if len(gallery) != 70 or len(source_gallery) != 70:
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
    expected_images = sum(len(item["images"]) for item in source_gallery)
    if image_total != expected_images:
        errors.append(f"gallery image total {image_total}")

    published = []
    for path in [ROOT / "products", ROOT / "sitemap.xml", ROOT / "index.html"]:
        if path.is_file():
            published.append(path.read_text())
        else:
            for file in path.rglob("*"):
                if file.suffix in {".html", ".xml", ".json", ".js"}:
                    published.append(file.read_text(errors="ignore"))
    blob = "\n".join(published)
    retired_needles = []
    source_by_all = {item["id"]: item for item in SOURCE_ALL}
    for item in RETIRED:
        retired_needles.extend([item["id"], item["slug"], source_by_all[item["id"]]["long_url"]])
        redirect = fetch(f"/products/{item['slug']}/")
        if "noindex" not in redirect or "/products/" not in redirect:
            errors.append(f"retired url {item['slug']} is not a noindex catalog redirect")
        if f"https://aerokpi.com/products/{item['slug']}/" in (ROOT / "sitemap.xml").read_text():
            errors.append(f"sitemap still lists retired {item['slug']}")
        for asset in list((ROOT / "assets" / "img" / "products").glob(f"{item['id']}*")) + list((ROOT / "assets" / "img" / "gallery").glob(f"{item['id']}-*")):
            errors.append(f"retired image still published: {asset.name}")
    for needle in retired_needles:
        # Redirect pages may keep the old slug in the file path only; the published HTML/sitemap/index must not offer the product.
        hits = []
        for file in list((ROOT / "products").rglob("*.html")) + [ROOT / "sitemap.xml", ROOT / "index.html", ROOT / "products" / "index.html"]:
            text = file.read_text()
            if needle in text and "noindex" not in text:
                hits.append(str(file.relative_to(ROOT)))
        if hits:
            errors.append(f"retired reference {needle} in {hits[:4]}")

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
    print("PASS 70 products, pages, images, buy links, sitemap, galleries, and core pages")


if __name__ == "__main__":
    main()
