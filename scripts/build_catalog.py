#!/usr/bin/env python3
"""Generate the AeroKPI product catalog pages from data/catalog-source.json."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "catalog-source.json"
IMAGE_SRC = Path("/tmp/site-catalog/images")
OUT_IMG = ROOT / "assets" / "img" / "products"
PRODUCTS_DIR = ROOT / "products"
GALLERY = ROOT / "data" / "gallery.json"
RETIRED = ROOT / "data" / "retired.json"

CATEGORIES = [
    ("bundles", "Bundles"),
    ("quality", "Quality & Capability"),
    ("production", "Production & Planning"),
    ("lean", "Lean & Continuous Improvement"),
    ("supplier", "Supplier Quality"),
    ("records", "Calibration, Maintenance & Records"),
    ("root-cause", "Root Cause & Problem Solving"),
    ("qms", "Audits, Training & Documents"),
    ("business", "General Business"),
]

# Short names, slugs, categories, and one-line summaries grounded in each listing.
META = {
    "vxmvpm": ("operations-quality-systems-bundle", "Operations & Quality Systems Bundle", "bundles", "Four Excel systems for monthly KPIs, SPC and Cpk, production scheduling, and supplier quality and delivery."),
    "sskmtu": ("quality-management-starter-bundle", "Quality Management Starter Bundle", "bundles", "Document control, training matrix, internal audit kit, and 8D CAPA tracker in one starter set."),
    "djfjm": ("root-cause-analysis-suite", "Root Cause Analysis Suite", "bundles", "8D CAPA tracker, NCR log, linked PFMEA and control plan, and an A3 root cause workbook."),
    "veagi": ("manufacturing-quality-kpi-scorecard", "Manufacturing & Quality KPI Scorecard", "quality", "One-page monthly review for up to 16 KPIs, with target status, year-to-date, and a 12-month heat map."),
    "xtlea": ("spc-control-chart-cpk", "SPC Control Chart & Cpk", "quality", "X-bar & R and I-MR charts with control limits, signal flags, Cp/Cpk/Pp/Ppk, and a histogram against spec limits."),
    "tynojc": ("spc-control-chart-capability", "SPC Control Chart & Capability Calculator", "quality", "X-bar R and I-MR charts with run-rule signals, Cp, Cpk, Pp, Ppk, and a histogram against specification limits."),
    "bghyf": ("free-cpk-calculator", "Free Cpk Calculator", "quality", "Paste up to 100 readings and spec limits to get Cp, Cpk, Pp, Ppk, ppm out of spec, a histogram, and a run chart."),
    "qauvc": ("oee-downtime-loss-tracker", "OEE & Downtime Loss Tracker", "quality", "Log machine shifts and stops to get OEE, the six big losses, OEE by machine, and a weekly trend."),
    "tyvdu": ("manufacturing-kpi-dashboard", "Manufacturing KPI Dashboard", "quality", "Shop-floor dashboard with OEE, production, and downtime tracking for daily operations reviews."),
    "gfpab": ("sqdc-tier-board", "SQDC Tier Board & Daily Management Scorecard", "quality", "Daily tier meeting board for eight Safety, Quality, Delivery, and Cost KPIs, with actions and a month calendar."),
    "vvspx": ("gage-rr-study", "Gage R&R Study", "quality", "Average and range MSA study with EV, AV, GRR, ndc, percent of tolerance, and an Acceptable / Marginal / Not acceptable verdict."),
    "ttdkb": ("first-article-inspection", "First Article Inspection Workbook", "quality", "Balloon characteristic log with limits, near-limit warnings, pass/fail summary, and sign-off."),
    "zjiyfw": ("pfmea-control-plan", "PFMEA and Control Plan", "quality", "Linked process FMEA with RPN and priority, plus control plan rows filled from high-priority and special-characteristic lines."),
    "pkfekc": ("customer-complaint-rma-log", "Customer Complaint & RMA Log", "quality", "Complaint and RMA tracker with response due dates, Pareto charts, and a cost dashboard."),
    "qqiamt": ("ncr-mrb-disposition-log", "NCR & MRB Disposition Log", "quality", "Nonconformance register with MRB disposition, Pareto charts, and cost of poor quality by month."),
    "qcjjve": ("layered-process-audit-tracker", "Layered Process Audit Tracker", "quality", "LPA schedule, results, and findings for supervisors, managers, and plant leadership, with a completion dashboard."),
    "sdnqzv": ("master-production-schedule", "Master Production Schedule & Job Shop Scheduler", "production", "12-week MPS grid with available-to-promise, job schedule, and work-center load for up to 20 items."),
    "kanqk": ("line-of-balance-wip-tracker", "Line of Balance & WIP Tracker", "production", "Compare completions with line-of-balance targets across up to 12 operations, and track WIP, lots, and promised deliveries."),
    "joilay": ("work-order-tracker", "Work Order Tracker & Job Traveler", "production", "Track manufacturing work orders, routing steps, current work center, late jobs, and a printable job traveler."),
    "trnlmj": ("machine-capacity-planner", "Machine Capacity Planner", "production", "12-week load versus capacity by machine or cell, with bottleneck ranking and an overtime what-if."),
    "gdcgcx": ("machine-shop-quote-calculator", "Machine Shop Quote Calculator & Job Costing", "production", "Build shop rates and quantity-break quotes, then compare estimated and actual hours and margin."),
    "lcwyh": ("engineering-change-tracker", "Engineering Change Tracker", "production", "ECR/ECO log with step dates, impact areas, affected parts, and a weekly change-board dashboard."),
    "ijhdmn": ("line-balancing-yamazumi", "Line Balancing & Yamazumi Chart", "production", "Calculate takt, assign work elements to stations, and compare current and proposed Yamazumi loading."),
    "gmfrat": ("value-stream-map-calculator", "Value Stream Map Calculator", "production", "Turn walk-the-flow notes into takt, process data boxes, lead-time ladder, and current versus future state."),
    "cbtvnm": ("kanban-sizing-two-bin", "Kanban Sizing & Two-Bin Calculator", "production", "Size pull loops from demand and lead time, including safety stock, reorder point, two-bin size, and printable cards."),
    "gruwsu": ("5s-audit-scorecard", "5S Audit Scorecard & Area Maturity Tracker", "lean", "Monthly 5S audits by area, with maturity level, weakest S, and findings tracked to owners and due dates."),
    "fyeynz": ("5s-sop-template", "5S Procedure (SOP)", "lean", "Write a 5S procedure covering Sort, Set in Order, Shine, Standardize, and Sustain, with an audit checklist."),
    "fkecu": ("5s-red-tag-template", "5S Red Tag Kit", "lean", "Log 5S red tags, print tags from the log, and post a red-tag area sign."),
    "hzzewf": ("kaizen-idea-tracker", "Kaizen Idea Tracker", "lean", "Employee suggestion log with impact/effort priority, review queue, savings, and recognition."),
    "ydbrbo": ("smed-changeover-analysis", "SMED Changeover Analysis", "lean", "Break a changeover into elements, separate internal and external work, and compare setup time before and after."),
    "sfcyfd": ("poka-yoke-error-proofing", "Poka-Yoke Error-Proofing Register", "lean", "List error-proofing devices, schedule challenge checks, and flag failed or bypassed devices."),
    "jbpto": ("kaizen-event-workbook", "Kaizen Event Workbook", "lean", "Charter, before-and-after metrics, daily log, 30-day newspaper, and report-out dashboard for a kaizen event."),
    "smgaao": ("daily-visual-management-board", "Daily Visual Management Board", "lean", "Track daily and weekly goals in an Excel workbook and review them on a printable board with a daily tracking wheel."),
    "jmzfba": ("supplier-quality-delivery-scorecard", "Supplier Quality & Delivery Scorecard", "supplier", "Monthly acceptance %, PPM, on-time delivery, A/B/C ratings, and a 12-month view for up to 30 suppliers."),
    "rlsqrf": ("supplier-audit-checklist", "Supplier Audit Checklist & Report", "supplier", "Plan supplier audits, score a 60-question checklist, print a one-page report, and track findings to closure."),
    "hahsu": ("approved-supplier-list", "Approved Supplier List & Certificate Register", "supplier", "Approved supplier list with certificate expiry, re-evaluation dates, and a PO gate that flips to HOLD when coverage lapses."),
    "gjecrq": ("vendor-scorecard-selection-matrix", "Vendor Scorecard & Supplier Selection Matrix", "supplier", "Quarterly vendor ratings on five weighted criteria, plus an RFQ comparison on landed cost, lead time, and score."),
    "qspmaz": ("supplier-quality-scorecard", "Supplier Quality Scorecard", "supplier", "Rate suppliers on on-time delivery, PPM, and SCAR response, with a quarterly trend dashboard."),
    "kqutb": ("calibration-log-gage-tracker", "Calibration Log & Gage Tracker", "records", "Gage list with last calibration, due dates, out-of-tolerance follow-up, and a status dashboard."),
    "yyrnrb": ("torque-log", "Torque Log", "records", "Fastener installation record checked against torque spec, wrench calibration, range, and inspector stamp."),
    "smjqgk": ("bolted-joint-torque-record", "Bolted Joint Torque Record", "records", "Multi-bolt joint record from the first pass through re-torque checks, with missing and out-of-tolerance flags."),
    "uobxpc": ("heat-treat-furnace-log", "Heat Treat Furnace Log", "records", "Furnace qualification, SAT/TUS, thermocouple, and load records so due-soon and must-not-run furnaces are visible."),
    "kgkfcg": ("fod-prevention-tool-control", "FOD Prevention & Tool Control", "records", "Tool crib checkout, tool register, FOD walks, and lost-tool reports in one workbook."),
    "spbfas": ("shelf-life-tracker", "Shelf Life Tracker", "records", "Prepreg out-time, adhesive and sealant expiry, and a do-not-use flag for composite material lots."),
    "yxgawn": ("preventive-maintenance-tracker", "Preventive Maintenance Tracker", "records", "PM schedule, breakdown log, MTBF, MTTR, and downtime dashboard for shops without a CMMS."),
    "itqesb": ("free-5whys-fishbone-kit", "Free 5 Whys + Fishbone Kit", "root-cause", "DEMO and BLANK 5 Whys and fishbone workbooks plus a 1-page guide for evidence-based root cause work."),
    "lnfmqj": ("a3-capa-problem-solver", "A3 + CAPA Problem Solver", "root-cause", "One-page A3 with auto-drawn fishbone, linked countermeasures, CAPA register, and before/after effectiveness check."),
    "xvuka": ("8d-capa-tracker", "8D Report + CAPA Tracker", "root-cause", "Corrective action log with containment, 8D report, effectiveness checks, and overdue flags."),
    "mgmqp": ("5-whys-template", "5 Whys Root Cause Kit", "root-cause", "Work a three-path 5 Whys analysis, track follow-up actions, and use a printable form and training deck."),
    "blsdxw": ("a3-problem-solving", "A3 Problem Solving System", "root-cause", "Run an A3 investigation with Pareto, 6M fishbone, 5 Whys, a target glidepath, and a printable A3 report."),
    "ohgdd": ("fishbone-diagram", "Fishbone Diagram Template", "root-cause", "Editable Ishikawa cause-and-effect diagram using the 6M categories for root cause discussions."),
    "pktpjh": ("risk-opportunity-register", "Risk & Opportunity Register", "root-cause", "Score risks and opportunities, plan responses, and review a 5x5 heat map of current, inherent, and residual scores."),
    "sxrny": ("internal-audit-schedule", "Internal Audit Schedule & Checklist Kit", "qms", "Risk-based audit plan, process checklist, findings log, and audit report for the year's internal audits."),
    "iqyzvp": ("internal-audit-schedule-lite", "Internal Audit Schedule Lite", "qms", "Simple QMS audit planner for scheduling and documenting internal audits against clause lists."),
    "snamxq": ("training-skills-matrix", "Training & Skills Matrix", "qms", "Skills matrix, coverage gaps, certificate expiry, and training records for quality teams."),
    "hcjkv": ("training-matrix-lite", "Training Matrix Lite", "qms", "Employee training tracker and skills matrix for small teams, including retraining deadlines."),
    "gtauky": ("document-control-register", "Document Control Register", "qms", "Master list of procedures and forms with revision history, review dates, and a distribution matrix."),
    "ffsgdy": ("trades-cleaning-bookkeeping", "Trades & Cleaning Business Bookkeeping", "business", "Jobs, invoices, expenses, 12-month P&L, tax set-aside, and profit per job for a trade or cleaning business."),
    "jhhngd": ("maker-small-shop-business-hub", "Maker & Small-Shop Business Hub", "business", "Materials, bill of materials, product cost, orders, stock, and profit in one connected workbook."),
    "cmfsr": ("multi-platform-seller-pl", "Multi-Platform Seller P&L Tracker", "business", "Combine Etsy, Gumroad, and Shopify sales and fees into a monthly P&L with net profit and margin."),
    "hffbk": ("crm-small-business", "CRM & Operations Tracker", "business", "Track leads, customer follow-ups, and daily activity, with pipeline and booked revenue on the dashboard."),
    "mfftu": ("team-capacity-planner", "Team Capacity Planner", "business", "Plan each person's workload, utilization, remaining capacity, overload, and labor cost."),
    "pmigbh": ("team-kpi-okr-dashboard", "Team KPI & OKR Dashboard", "business", "Track team goals and sub-goals with owners, start and target values, current results, and progress by team, status, and owner."),
    "vdamt": ("quarterly-okr-planner", "Quarterly OKR Planner", "business", "Plan quarterly objectives and key results, then log weekly values and confidence scores."),
    "ypuwha": ("ceo-dashboard", "CEO Dashboard", "business", "Review finance, people, customers, and operations in one executive view with monthly results and targets."),
    "vwdus": ("goal-tracker", "Goal Tracker", "business", "Personal milestone and goal dashboard with monthly planning and progress tracking."),
    "qqfjwy": ("project-management-dashboard", "Project Management Dashboard", "business", "Task tracker with budget, timeline, overdue items, and a simple project dashboard."),
    "pqychs": ("department-team-performance-scorecard", "Department & Team Performance Scorecard", "quality", "Weekly review for up to six departments, with weighted KPI scores, a twelve-week performance map, and follow-up actions."),
    "rqefb": ("attribute-control-chart-defect-tracker", "Attribute Control Chart & Defect Tracker", "quality", "Log inspections and defect counts, then review p, np, c, or u charts and follow up on control signals."),
    "hmezc": ("manufacturing-purchase-order-receiving-tracker", "Manufacturing Purchase Order & Receiving Tracker", "supplier", "Log purchase order lines and receipts, separate accepted from rejected quantities, and review outstanding orders by supplier."),
}

REQUIRED_SLUGS = {
    "qauvc": "oee-downtime-loss-tracker",
    "hahsu": "approved-supplier-list",
    "veagi": "manufacturing-quality-kpi-scorecard",
    "kqutb": "calibration-log-gage-tracker",
}


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def price_label(price: float) -> str:
    if float(price) == 0:
        return "Free"
    if float(price).is_integer():
        return f"${int(price)}"
    return f"${price:.2f}"


def sanitize(text: str) -> str:
    text = text.replace("\u2014", " — ").replace("\u2013", "–")
    replacements = [
        (r"ISO 9001 or AS9100 Style", "ISO 9001-style or AS9100-style"),
        (r"ISO 9001 / AS9100-style", "ISO 9001-style / AS9100-style"),
        (r"ISO / AS9100 quality systems", "ISO 9001-style / AS9100-style quality systems"),
        (r"ISO / AS9100 environments", "ISO 9001-style / AS9100-style environments"),
        (r"ISO 9001, and AS9100 environments", "ISO 9001-style and AS9100-style environments"),
        (r"AS9100D or ISO 9001", "AS9100-style or ISO 9001-style"),
        (r"AS9100D Quality Management Systems", "AS9100-style quality management systems"),
        (r"AS9100D aerospace suppliers", "aerospace suppliers using AS9100-style systems"),
        (r"all AS9100D clauses", "AS9100-style clause lists"),
        (r"ISO-style", "ISO 9001-style"),
        (r"NADCAP-Style", "NADCAP-style"),
        (r"\bcertified\b", "documented"),
    ]
    for pattern, repl in replacements:
        text = re.sub(pattern, repl, text, flags=re.I)
    return re.sub(r"\s+", " ", text).strip()


def extract_includes(description: str) -> list[str]:
    text = sanitize(description)
    items: list[str] = []
    markers = [
        "What's included",
        "WHAT'S INSIDE",
        "WHAT YOU GET",
        "WHAT'S INCLUDED",
        "INCLUDED:",
        "What This Template Does",
        "What This Dashboard Does",
        "What This Dashboard Enables",
        "What This Enables",
    ]
    chunk = text
    for marker in markers:
        idx = text.lower().find(marker.lower())
        if idx != -1:
            chunk = text[idx + len(marker) :]
            break
    parts = re.split(r"(?:•|\u2022| - |\n)", chunk)
    for part in parts:
        part = part.strip(" -:;")
        low = part.lower()
        skip = ("ai disclosure", "instant download", "how to use", "reduced audit", "audit-friendly", "audit friendly", "move from", "you don't need", "you don’t need")
        if 18 <= len(part) <= 180 and not low.startswith(skip) and "audit risk" not in low:
            items.append(part)
        if len(items) >= 6:
            break
    if len(items) < 3:
        sentences = re.split(r"(?<=[.!?])\s+", text)
        for sentence in sentences:
            sentence = sentence.strip()
            if 30 <= len(sentence) <= 200:
                items.append(sentence)
            if len(items) >= 4:
                break
    # de-dupe while preserving order
    seen = set()
    clean = []
    for item in items:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            clean.append(item)
    return clean[:6]


def header(current: str = "") -> str:
    def nav(href: str, label: str, key: str) -> str:
        cur = ' aria-current="page"' if current == key else ""
        return f'<a href="{href}"{cur}>{label}</a>'

    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap bar">
    <a class="brand" href="/"><img src="/assets/img/logo-lockup.webp" width="168" height="46" alt="AeroKPI"></a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
    <nav class="site-nav" id="site-nav" aria-label="Primary">
      {nav("/", "Home", "home")}
      {nav("/products/", "Products", "products")}
      {nav("/#calculators", "Free Calculators", "calc")}
      {nav("/services/", "Custom Builds", "services")}
      {nav("/about/", "About", "about")}
      {nav("/contact/", "Contact", "contact")}
      <a class="nav-cta" href="/contact/">Request Custom Build</a>
    </nav>
  </div>
</header>"""


FOOTER = """<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="/"><img src="/assets/img/logo-lockup.webp" width="168" height="46" alt="AeroKPI"></a>
        <p>Manufacturing, quality, and Lean Excel systems for teams that need clean working files, not another messy spreadsheet.</p>
        <p>Matt Clark · <a href="mailto:mclark@aerokpi.com">mclark@aerokpi.com</a><br>General: <a href="mailto:info@aerokpi.com">info@aerokpi.com</a></p>
      </div>
      <div>
        <h2>Explore</h2>
        <ul>
          <li><a href="/products/">Products</a></li>
          <li><a href="/#calculators">Free Calculators</a></li>
          <li><a href="/services/">Custom Builds</a></li>
          <li><a href="/about/">About</a></li>
          <li><a href="/contact/">Contact</a></li>
        </ul>
      </div>
      <div>
        <h2>Stores</h2>
        <ul>
          <li><a href="https://aerokpi.gumroad.com/" rel="noopener">Gumroad</a></li>
          <li><a href="https://www.etsy.com/shop/AeroKPI" rel="noopener">Etsy</a></li>
        </ul>
      </div>
    </div>
    <p class="disclaimer">AeroKPI templates and consulting support AS9100-style and ISO 9001-style quality systems. They do not provide certification or guarantee compliance with any standard. Independent tools; not affiliated with or endorsed by SAE International, IAQG, ISO, or AIAG.</p>
  </div>
</footer>"""


def page_shell(title: str, description: str, canonical: str, og_image: str, body: str, extra_js: str = "") -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; font-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AeroKPI">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(og_image)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{esc(og_image)}">
<meta name="theme-color" content="#0A162B">
<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body class="site">
{header("products")}
{body}
{FOOTER}
<script src="/assets/js/site.js"></script>
{extra_js}
</body>
</html>
"""


def optimize_images(product_id: str) -> tuple[str, str]:
    src = IMAGE_SRC / f"{product_id}.jpg"
    if not src.exists():
        raise FileNotFoundError(src)
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGB")
    cover = im.copy()
    cover.thumbnail((1000, 1000), Image.Resampling.LANCZOS)
    webp = OUT_IMG / f"{product_id}.webp"
    cover.save(webp, "WEBP", quality=74, method=6)
    og = im.copy()
    og.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
    jpg = OUT_IMG / f"{product_id}-og.jpg"
    og.save(jpg, "JPEG", quality=82, optimize=True)
    return f"/assets/img/products/{product_id}.webp", f"https://aerokpi.com/assets/img/products/{product_id}-og.jpg"


def gallery_html(product: dict, gallery: dict) -> str:
    images = gallery.get(product["id"], [])
    if not images:
        return f'<figure class="frame product-cover"><img src="{esc(product["image"])}" width="1000" height="1000" alt="{esc(product["name"])} cover"></figure>'
    first = images[0]
    figures = []
    thumbs = []
    for i, image in enumerate(images):
        lazy = "" if i == 0 else ' loading="lazy"'
        figures.append(
            f'<figure class="gallery-slide{" is-active" if i == 0 else ""}" id="gallery-{esc(product["id"])}-{i+1}">'
            f'<a class="gallery-open" href="{esc(image["src"])}">'
            f'<img src="{esc(image["src"])}" width="{image["width"]}" height="{image["height"]}" alt="{esc(image["alt"])}"{lazy}>'
            f"</a></figure>"
        )
        if len(images) > 1:
            thumbs.append(
                f'<li><a class="gallery-thumb{" is-active" if i == 0 else ""}" href="#gallery-{esc(product["id"])}-{i+1}" data-index="{i}">'
                f'<img src="{esc(image["thumb"])}" width="280" height="{max(1, round(280 * image["height"] / image["width"]))}" alt="" loading="lazy">'
                f'<span class="sr">Show image {i+1}: {esc(image["alt"])}</span></a></li>'
            )
    controls = ""
    thumb_list = ""
    if len(images) > 1:
        controls = (
            '<div class="gallery-controls">'
            '<button type="button" class="gallery-prev" aria-label="Previous image">Previous</button>'
            f'<p class="gallery-status" aria-live="polite">1 / {len(images)}</p>'
            '<button type="button" class="gallery-next" aria-label="Next image">Next</button>'
            "</div>"
        )
        thumb_list = f'<ul class="gallery-thumbs">{"".join(thumbs)}</ul>'
    return (
        f'<div class="gallery{" gallery-single" if len(images) == 1 else ""}" data-gallery>'
        f'<div class="gallery-stage">{"".join(figures)}</div>'
        f"{controls}{thumb_list}</div>"
    )


def etsy_link(product: dict, klass: str) -> str:
    url = product.get("etsy_url")
    if not url:
        return ""
    return f'<a class="{klass}" href="{esc(url)}" rel="noopener">Buy on Etsy</a>'


def card_html(product: dict, lazy: bool = True, catalog: bool = True) -> str:
    loading = ' loading="lazy"' if lazy else ""
    klass = "card catalog-card" if catalog else "card"
    data = f' data-id="{esc(product["id"])}" data-category="{esc(product["category"])}" data-search="{esc((product["name"] + " " + product["blurb"] + " " + product["live_title"]).lower())}"' if catalog else f' data-id="{esc(product["id"])}"'
    return f"""<article class="{klass}"{data}>
  <a class="thumb" href="/products/{esc(product['slug'])}/"><img src="{esc(product['image'])}" width="800" height="800" alt="{esc(product['name'])} cover"{loading}></a>
  <div class="card-body">
    <div class="meta"><span class="tag">{esc(product['category_label'])}</span><span class="price">{esc(product['price_label'])}</span></div>
    <h3><a href="/products/{esc(product['slug'])}/">{esc(product['name'])}</a></h3>
    <p>{esc(product['blurb'])}</p>
    <div class="card-actions">
      <a class="btn btn-navy" href="/products/{esc(product['slug'])}/">View details</a>
      <a class="btn btn-primary buy-link" href="{esc(product['buy_url'])}" rel="noopener">Buy on Gumroad</a>
      {etsy_link(product, "btn btn-ghost")}
    </div>
  </div>
</article>"""


def retired_entries() -> list[dict]:
    if not RETIRED.exists():
        return []
    return json.loads(RETIRED.read_text()).get("retired", [])


def write_retired_redirect(slug: str) -> None:
    dest = PRODUCTS_DIR / slug
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "index.html").write_text("""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="refresh" content="0; url=/products/">
<link rel="canonical" href="https://aerokpi.com/products/">
<title>Catalog | AeroKPI</title>
</head>
<body>
<p><a href="/products/">This template is not currently listed. View the catalog.</a></p>
</body>
</html>
""")


def build() -> None:
    source = json.loads(SOURCE.read_text())
    if len(source) != 70:
        raise SystemExit(f"expected 70 listings, found {len(source)}")
    missing = [item["id"] for item in source if item["id"] not in META]
    extra = [pid for pid in META if pid not in {item["id"] for item in source}]
    if missing or extra:
        raise SystemExit(f"meta mismatch missing={missing} extra={extra}")

    retired = retired_entries()
    retired_ids = {item["id"] for item in retired}
    source = [item for item in source if item["id"] not in retired_ids]

    products = []
    for item in source:
        slug, name, category, blurb = META[item["id"]]
        if item["id"] in REQUIRED_SLUGS and slug != REQUIRED_SLUGS[item["id"]]:
            raise SystemExit(f"required slug mismatch for {item['id']}")
        image, og_image = optimize_images(item["id"])
        category_label = dict(CATEGORIES)[category]
        products.append({
            "id": item["id"],
            "slug": slug,
            "name": name,
            "category": category,
            "category_label": category_label,
            "blurb": blurb,
            "price": item["live_price"],
            "price_label": price_label(item["live_price"]),
            "buy_url": item["long_url"],
            "etsy_url": item.get("etsy_url", ""),
            "live_title": item["live_title"],
            "image": image,
            "og_image": og_image,
            "includes": extract_includes(item["description"]),
            "description": sanitize(item["description"]),
        })

    slugs = [p["slug"] for p in products]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("duplicate slugs")

    by_cat = {key: [] for key, _ in CATEGORIES}
    for product in products:
        by_cat[product["category"]].append(product)

    featured = next(p for p in products if p["id"] == "vxmvpm")
    freebies = [p for p in products if p["price"] == 0]

    jump = "".join(f'<a href="#cat-{key}">{esc(label)}</a>' for key, label in CATEGORIES)
    chips = '<button type="button" class="chip is-active" data-filter="all">All</button>' + "".join(
        f'<button type="button" class="chip" data-filter="{key}">{esc(label)}</button>' for key, label in CATEGORIES
    )

    sections = []
    lazy = False
    for key, label in CATEGORIES:
        cards = "\n".join(card_html(p, lazy=lazy or i > 2) for i, p in enumerate(by_cat[key]))
        lazy = True
        sections.append(f"""<section class="catalog-section" id="cat-{key}" data-category="{key}">
  <div class="section-head"><div><p class="eyebrow">{esc(label)}</p><h2>{esc(label)}</h2></div><p>{len(by_cat[key])} templates</p></div>
  <div class="grid-3 catalog-grid">{cards}</div>
</section>""")

    free_cards = "\n".join(card_html(p, lazy=True, catalog=False) for p in freebies)
    index_body = f"""<main id="main">
  <section class="hero">
    <div class="wrap">
      <p class="eyebrow">Products</p>
      <h1>The full AeroKPI catalog</h1>
      <p class="lead">{len(products)} ready-to-use templates for manufacturing, quality, Lean, and small-business teams. Read the details here, then buy on Gumroad.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap">
      <article class="flagship">
        <div>
          <p class="eyebrow">Flagship offer</p>
          <h2>{esc(featured['name'])}</h2>
          <p class="price">{esc(featured['price_label'])}</p>
          <p>{esc(featured['blurb'])}</p>
          <div class="actions">
            <a class="btn btn-primary buy-link" href="{esc(featured['buy_url'])}" rel="noopener">Buy on Gumroad</a>
            <a class="btn btn-glass" href="/products/{esc(featured['slug'])}/">View bundle details</a>
          </div>
        </div>
        <div class="visuals">
          <figure class="frame"><img src="{esc(featured['image'])}" width="1000" height="1000" alt="{esc(featured['name'])} cover"></figure>
        </div>
      </article>
    </div>
  </section>
  <section class="section alt">
    <div class="wrap">
      <div class="section-head"><div><p class="eyebrow">Free downloads</p><h2>Start with a free kit</h2></div></div>
      <div class="grid-2">{free_cards}</div>
    </div>
  </section>
  <section class="section">
    <div class="wrap">
      <div class="catalog-toolbar">
        <label class="sr" for="catalog-search">Search templates</label>
        <input id="catalog-search" type="search" placeholder="Search templates" autocomplete="off">
        <div class="chip-row" role="group" aria-label="Filter by category">{chips}</div>
        <nav class="jump-row" aria-label="Jump to category">{jump}</nav>
        <p class="note" id="catalog-count">Showing {len(products)} templates</p>
      </div>
      {''.join(sections)}
      <div class="actions">
        <a class="btn btn-ghost" href="https://aerokpi.gumroad.com/" rel="noopener">Full Gumroad storefront</a>
        <a class="btn btn-ghost" href="https://www.etsy.com/shop/AeroKPI" rel="noopener">Full Etsy storefront</a>
      </div>
    </div>
  </section>
</main>"""

    PRODUCTS_DIR.mkdir(exist_ok=True)
    (PRODUCTS_DIR / "index.html").write_text(page_shell(
        "Excel Templates for Manufacturing and Quality | AeroKPI",
        f"Browse all {len(products)} AeroKPI templates for manufacturing, quality, Lean, and small-business teams. See covers, prices, and Gumroad buy links.",
        "https://aerokpi.com/products/",
        "https://aerokpi.com/assets/og.png",
        index_body,
        '<script src="/assets/js/catalog.js"></script>',
    ))

    gallery = {}
    if GALLERY.exists():
        gallery = {item["id"]: item["images"] for item in json.loads(GALLERY.read_text())}

    for product in products:
        related = [p for p in products if p["category"] == product["category"] and p["id"] != product["id"]][:4]
        related_html = "\n".join(card_html(p, lazy=True) for p in related)
        includes = "".join(f"<li>{esc(item)}</li>" for item in product["includes"])
        body = f"""<main id="main">
  <section class="hero">
    <div class="wrap">
      <p class="eyebrow">{esc(product['category_label'])}</p>
      <h1>{esc(product['name'])}</h1>
      <p class="lead">{esc(product['blurb'])}</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap product-detail">
      {gallery_html(product, gallery)}
      <div class="product-buy card plain">
        <p class="price product-price">{esc(product['price_label'])}</p>
        <p>{esc(product['blurb'])}</p>
        <div class="actions">
          <a class="btn btn-primary buy-link" href="{esc(product['buy_url'])}" rel="noopener">{"Get it free on Gumroad" if product["price"] == 0 else "Buy on Gumroad"}</a>
          {etsy_link(product, "btn btn-ghost")}
          <a class="btn btn-ghost" href="/products/">Back to catalog</a>
        </div>
        <p class="note">Digital download from the AeroKPI Gumroad listing. Open that page for the exact file list and compatibility notes.</p>
      </div>
    </div>
  </section>
  <section class="section alt">
    <div class="wrap prose">
      <h2>What it includes</h2>
      <ul>{includes}</ul>
      <p>{esc(product['blurb'])}</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap">
      <div class="section-head"><div><p class="eyebrow">Related templates</p><h2>More in {esc(product['category_label'])}</h2></div></div>
      <div class="grid-2">{related_html}</div>
    </div>
  </section>
</main>"""
        dest = PRODUCTS_DIR / product["slug"]
        dest.mkdir(parents=True, exist_ok=True)
        title = f"{product['name']} | AeroKPI"
        desc = f"{product['blurb']} {product['price_label']} from AeroKPI."
        (dest / "index.html").write_text(page_shell(title, desc, f"https://aerokpi.com/products/{product['slug']}/", product["og_image"], body, '<script src="/assets/js/catalog.js"></script>\n<script src="/assets/js/gallery.js"></script>'))

    # sitemap
    urls = [
        ("https://aerokpi.com/", "1.0"),
        ("https://aerokpi.com/products/", "0.9"),
        ("https://aerokpi.com/services/", "0.9"),
        ("https://aerokpi.com/about/", "0.6"),
        ("https://aerokpi.com/contact/", "0.6"),
        ("https://aerokpi.com/cpk-calculator/", "0.8"),
        ("https://aerokpi.com/oee-calculator/", "0.8"),
        ("https://aerokpi.com/fmea-rpn-action-priority-calculator/", "0.8"),
        ("https://aerokpi.com/kanban-two-bin-calculator/", "0.8"),
        ("https://aerokpi.com/dpmo-sigma-level-calculator/", "0.8"),
    ]
    urls += [(f"https://aerokpi.com/products/{p['slug']}/", "0.7") for p in products]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, pri in urls:
        lines.append(f'  <url><loc>{loc}</loc><lastmod>2026-12-29</lastmod><changefreq>monthly</changefreq><priority>{pri}</priority></url>')
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n")

    for item in retired:
        write_retired_redirect(item["slug"])
        for folder, pattern in (
            (ROOT / "assets" / "img" / "products", f"{item['id']}*"),
            (ROOT / "assets" / "img" / "gallery", f"{item['id']}-*"),
        ):
            for path in folder.glob(pattern):
                path.unlink()

    (ROOT / "data" / "products.json").write_text(json.dumps(products, indent=2) + "\n")
    print(f"built {len(products)} products")


if __name__ == "__main__":
    build()
