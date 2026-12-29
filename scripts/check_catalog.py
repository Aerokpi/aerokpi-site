#!/usr/bin/env python3
"""Confirm generated catalog pages match data/catalog-source.json."""
from __future__ import annotations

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
            product["image"],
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
    print("PASS 67 products, pages, images, buy links, sitemap, and core pages")


if __name__ == "__main__":
    main()
