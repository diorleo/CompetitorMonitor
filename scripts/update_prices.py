#!/usr/bin/env python3
"""
Price update script for MOZA Competitor Price Monitor.
Fetch verified live USD prices from accessible official brand websites.

Features:
- Public catalog and structured-offer collection; optional authorized BrowserAct
- No public-source access restriction bypass
- Site-specific price parsers (Shopify, Logitech, Fanatec, Thrustmaster)
- Retry with exponential backoff on 429 rate limits
- Sale price detection (prefers current sale price over original)
- Intelligent product matching against existing data/prices.js
- Dry-run mode to preview changes before applying
- Scraper run log for audit trail

Usage:
    python scripts/update_prices.py                # Full update (all brands)
    python scripts/update_prices.py --dry-run      # Preview only
    python scripts/update_prices.py --brand MOZA   # Single brand
    python scripts/update_prices.py --sequential   # One at a time (avoids 429)
"""

import json
import math
import shutil
import tempfile
from collections import defaultdict
import os
import re
import subprocess
import sys
import time
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from typing import Any
from http.cookiejar import CookieJar
from urllib.parse import urlsplit, urljoin
from html.parser import HTMLParser
from urllib.request import build_opener, HTTPCookieProcessor, Request

# ── Paths ──────────────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRICES_JS_PATH = os.path.join(PROJECT_ROOT, "data", "prices.js")
SCRAPER_LOG_PATH = os.path.join(PROJECT_ROOT, "data", "scraper_log.json")
STEALTH_TIMEOUT = 60     # seconds per stealth-extract call
RETRY_DELAY_BASE = 8     # base seconds for 429 backoff
MAX_RETRIES = 3          # max retry attempts per URL

# ── Brand scraping config ──────────────────────────────────────────────
# Each brand: list of URLs to scrape (can have multiple category pages)
# parser: strategy name
BRAND_CONFIGS: dict[str, dict] = {
    "MOZA": {
        "urls": [
            "https://us.mozaracing.com/collections/all",
        ],
        "parser": "shopify",
    },
    "Fanatec": {
        "urls": [
            "https://www.fanatec.com/us/en/c/sim-racing-bundles",
            "https://www.fanatec.com/us/en/c/wheel-bases",
            "https://www.fanatec.com/us/en/c/steering-wheels",
            "https://www.fanatec.com/us/en/c/pedals",
            "https://www.fanatec.com/us/en/c/add-ons",
        ],
        "parser": "fanatec",
        "public_strategy": "jsonld",
    },
    "Simagic": {
        "urls": [
            "https://simagic.com/collections/all",
        ],
        "parser": "shopify",
    },
    "Logitech": {
        "urls": [
            "https://www.logitechg.com/en-us/products/driving.html",
        ],
        "parser": "logitech",
        "public_strategy": "jsonld",
    },
    "Thrustmaster": {
        # NOTE: eshop.thrustmaster.com is blocked by reCAPTCHA.
        # Prices must be updated manually or via a different scraping approach.
        "urls": [],
        "parser": "generic",
    },
    "PXN": {
        "urls": [
            "https://us.e-pxn.com/collections/all",
        ],
        "parser": "shopify",
    },
    "Thermaltake": {
        "urls": [
            "https://thermaltakeusa.com/collections/all",
        ],
        "parser": "shopify",
    },
    "Honeycomb": {
        "urls": [
            "https://flyhoneycomb.com/collections/all",
        ],
        "parser": "shopify",
    },
    "Asetek": {
        # Product links from the official US storefront; each provides a
        # single explicit in-stock USD Offer, not the global product overview.
        "urls": [
            "https://www.asetek.com/simsports/us/product/initium-direct-drive-wheelbase-us/",
            "https://www.asetek.com/simsports/us/product/initium-pedal-set/",
            "https://www.asetek.com/simsports/us/product/initium-steering-wheel-pc/",
            "https://www.asetek.com/simsports/us/product/initium-racing-bundle-us-pc/",
            "https://www.asetek.com/simsports/us/product/initium-wheelbase-boost-kit-8nm/",
            "https://www.asetek.com/simsports/us/product/la-prima-formula-steering-wheel-initium-direct-drive-wheelbase-us-bundle/",
        ],
        "parser": "generic",
        "public_strategy": "jsonld",
    },
    "VKB": {
        "urls": [
            "https://vkbsimcontrollers.com/collections/all",
        ],
        "parser": "shopify",
    },
    "Virpil": {
        "urls": [
            "https://us.virpil-controls.com/products/warbrd-d-base",
            "https://us.virpil-controls.com/products/mongoost-50cm3-base",
            "https://us.virpil-controls.com/products/constellation-alpha-prime-r",
            "https://us.virpil-controls.com/products/constellation-alpha-prime-l",
            "https://us.virpil-controls.com/products/vpc-vmax-prime-throttle",
            "https://us.virpil-controls.com/products/cdt-vmax-throttle",
        ],
        "parser": "generic",
        "public_strategy": "jsonld",
    },
    "Winwing": {
        "urls": [
            "https://winwingsim.com/collections/all",
        ],
        "parser": "shopify",
    },
}

# Navigation/section keywords to skip during heading-based parsing
SKIP_HEADING_KEYWORDS = [
    "menu", "footer", "cart", "search", "account", "sign in", "create account",
    "policy", "shipping", "contact", "about", "blog", "collection", "featured",
    "new arrivals", "categories", "newsletter", "follow", "social", "currency",
    "language", "price", "filter", "sort by", "subscribe", "information",
    "customer", "support", "quick links", "shop by", "trending", "home",
    "company", "returns", "terms", "privacy", "cookies", "settings",
    "gaming mice", "keyboard", "headset", "webcam", "speaker", "accessories",
    "software", "discover", "build your", "shop", "region", "compare",
    "learn more", "buy now", "add to cart", "out of stock", "notify me",
    "free shipping", "easy returns", "buy now pay later", "all filters",
    "showing", "products", "gift with", "sale", "best seller",
    "features & availability", "driving style",
    "steering wheel & pedal", "cockpit bundles", "racing wheels",
    "shop now", "configurator", "forum", "skip to content",
    "play now pay later", "trueforce technology", "legal trademark",
    "subscribe to", "build your ultimate", "sim racing wheels,",
]


def _skip_heading(name: str) -> bool:
    """Check if a heading looks like navigation, not a product."""
    nl = name.strip().lower()
    if len(nl) < 4:
        return True
    return any(kw in nl for kw in SKIP_HEADING_KEYWORDS)


# ── Helpers ────────────────────────────────────────────────────────────

def read_prices_js() -> str:
    with open(PRICES_JS_PATH, "r", encoding="utf-8") as f:
        return f.read()


def atomic_write(path: str, content: str) -> None:
    """Never leave a half-written JavaScript or audit file."""
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def write_prices_js(content: str) -> None:
    atomic_write(PRICES_JS_PATH, content)


def parse_js_products(content: str) -> list[dict]:
    """Parse RACING_PRODUCTS + FLIGHT_PRODUCTS arrays from prices.js."""
    products = []
    for array_name in ["RACING_PRODUCTS", "FLIGHT_PRODUCTS"]:
        m = re.search(rf"const {array_name} = \[(.*?)\];", content, re.DOTALL)
        if not m:
            continue
        for pm in re.finditer(
            r"\{\s*brand:\s*'([^']+)'\s*,\s*cat:\s*'([^']+)'\s*,\s*"
            r"name:\s*'([^']+)'\s*,\s*price:\s*([\d.]+)\s*,\s*"
            r"note:\s*'([^']*)'",
            m.group(1),
        ):
            products.append({
                "brand": pm.group(1),
                "cat": pm.group(2),
                "name": pm.group(3),
                "price": float(pm.group(4)),
                "note": pm.group(5),
            })
    return products


def catalog_index(content):
    """Validate every parsed price and reject ambiguous catalog identities."""
    products = parse_js_products(content)
    row_count = 0
    for name in ("RACING_PRODUCTS", "FLIGHT_PRODUCTS"):
        sections = re.findall(rf"const {name} = \[(.*?)\];", content, re.DOTALL)
        if len(sections) != 1:
            raise ValueError(f"Missing or duplicated catalog array: {name}")
        row_count += len(re.findall(r"\{\s*brand\s*:", sections[0]))
    if not products or row_count != len(products):
        raise ValueError("Empty or partially unreadable catalog")
    by_key = {}
    for p in products:
        key = (p["brand"], p["cat"], p["name"])
        if key in by_key or not math.isfinite(p["price"]) or p["price"] <= 0:
            raise ValueError(f"Duplicate product or invalid price: {key}")
        by_key[key] = p
    return by_key


def validate_catalog_update(before, after, updates):
    """Require the exact same inventory, notes and only explicitly accepted price changes."""
    original, candidate = catalog_index(before), catalog_index(after)
    if original.keys() != candidate.keys():
        raise ValueError("Product catalog changed during price-only update")
    expected = {}
    for row in updates:
        key = (row["brand"], row["category"], row["product"])
        if key in expected or key not in original:
            raise ValueError("Duplicate or unknown planned price change")
        if abs(original[key]["price"] - row["old_price"]) >= 0.01:
            raise ValueError("Old price mismatch in update")
        expected[key] = row["new_price"]
    for key, row in original.items():
        if candidate[key]["note"] != row["note"] or candidate[key]["price"] != expected.get(key, row["price"]):
            raise ValueError("Unexpected price or note change")


def has_verified_observations(observations):
    """Only non-conflicting observations count, not raw candidate matches."""
    return {key[0] for key, rows in observations.items() if rows and len({r[1] for r in rows}) == 1}


def public_identity(name, brand):
    """Conservative identity: keep all variants, sizes, generations and kit terms."""
    text = name.casefold()
    # A plus suffix is a product edition (DD+ is not DD).
    text = re.sub(r"(?<=\w)\+", " plus ", text)
    text = re.sub(r"\b" + re.escape(brand.casefold()) + r"\b", "", text)
    text = re.sub(r"\((\d+)\s*nm\)", r" \1nm ", text)
    text = re.sub(r"(?<=\d)\s+nm\b", "nm", text)
    text = re.sub(r"\bwheel\s+base\b", "wheelbase", text)
    text = re.sub(r"\b(?:racing|simulator|steering|simracing|sim)\b", "", text)
    text = re.sub(r"\bpedals\b", "pedal", text)
    return tuple(sorted(re.findall(r"[a-z0-9]+", text)))


# Exact reviewed mappings: (brand, official handle, title, variant) ->
# unchanged local catalog name. Never infer variant identity from price.
PUBLIC_ALIASES = {
    ("Simagic", "simagic-alpha-evo-wheel-base-9nm-12nm-18nm", "Alpha EVO Wheel Base – 9Nm/ 12Nm / 18Nm", "9nm"): "Alpha EVO Sport (9Nm)",
    ("Simagic", "simagic-alpha-evo-wheel-base-9nm-12nm-18nm", "Alpha EVO Wheel Base – 9Nm/ 12Nm / 18Nm", "12nm"): "Alpha EVO (12Nm)",
    ("Simagic", "simagic-alpha-evo-wheel-base-9nm-12nm-18nm", "Alpha EVO Wheel Base – 9Nm/ 12Nm / 18Nm", "18nm"): "Alpha EVO Pro (18Nm)",
    ("Simagic", "simagic-alpha-evo-wheel-base-9nm-12nm-18nm", "Alpha EVO Wheel Base – 9Nm/ 12Nm / 18Nm", "EVO Sport 9nm+GT Neo"): "EVO Sport + GT Neo Bundle",
    ("Simagic", "simagic-alpha-evo-ultra-28nm-direct-drive-wheel-base", "Alpha EVO Ultra 28Nm Direct Drive Wheel Base", "Default Title"): "Alpha EVO Ultra (28Nm)",
    ("Simagic", "gt-neo", "GT Neo", "Default Title"): "GT Neo Steering Wheel",
    ("Simagic", "fx-pro", "FX Pro Formula Steering Wheel", "Default Title"): "FX Pro Steering Wheel",
    ("Simagic", "simagic-p500-pedals", "P500 Pedal", "P500"): "P500 Pedals",
    ("Simagic", "p1000", "P1000 Pedal", "Default Title"): "P1000 Pedals",
    ("Simagic", "simagic-p700-pedal", "P700 Pedals", "P700"): "P700 Pedals (dual)",
    ("Thermaltake", "g6-direct-drive-racing-wheel-with-pedals-bundle-grb-g6d-dgt3bb-01", "G6 Direct Drive Racing Wheel with Pedals Bundle", "Default Title"): "G6 DD Wheel + Pedals Bundle",
    ("Thermaltake", "f100-steering-wheel-gsw-f10-f1asbb-01", "F100 Formula-style Racing Wheel", "Default Title"): "F100 Formula Wheel",
    ("Fanatec", "csl-dd-qr2l-5-nm-us", "CSL DD (5 Nm)", ""): "CSL DD QR2 (5Nm)",
    ("Fanatec", "gran-turismo-dd-pro-wheel-base-qr2-us", "Gran Turismo® DD PRO Wheel Base (8 Nm)", ""): "GT DD Pro (8Nm)",
    ("Virpil", "constellation-alpha-prime-r", "Constellation ALPHA Prime [R]", ""): "Alpha Prime Grip [R]",
    ("Virpil", "constellation-alpha-prime-l", "Constellation ALPHA Prime [L]", ""): "Alpha Prime Grip [L]",
    # P3: exact product catalog evidence reviewed against the existing SKU.
    ('Asetek', 'initium-direct-drive-wheelbase-us', 'Initium DD5.5 Wheelbase (US)', ''): 'Initium Direct Drive Base',
    ('Asetek', 'initium-steering-wheel-pc', 'Initium Steering Wheel (PC)', ''): 'Initium Steering Wheel',
    ('Asetek', 'initium-racing-bundle-us-pc', 'Initium Racing Bundle US (PC)', ''): 'Initium Racing Bundle (PC)',
    # P5: official US detail offers verified; no GT button-box or clutch
    # variants are substituted for an ambiguous existing catalog entry.
    ('Asetek', 'initium-wheelbase-boost-kit-8nm', 'Asetek Racing Wheelbase Boost Kit', ''): 'Initium Boost Kit (8Nm)',
    ('Asetek', 'la-prima-formula-steering-wheel-initium-direct-drive-wheelbase-us-bundle', 'La Prima™ Formula Steering Wheel + Initium Direct Drive Wheelbase US (Bundle)', ''): 'La Prima Formula + Base',
    ('MOZA', 'lamborghini-essenza-scv12-wheel', 'Essenza SCV12 Sim-Racing Steering Wheel', 'Default Title'): 'Lamborghini Essenza SCV12',
    ('MOZA', 'ab9-base', 'MOZA AB9 FFB Base', 'Default Title'): 'AB9 FFB Base (12Nm)',
    ('MOZA', 'ay210-ffb-yoke-bundle', 'MOZA AY210 Force Feedback Yoke Bundle', 'Default Title'): 'AY210 FFB Yoke Bundle',
    ('MOZA', 'ay210-yoke-base', 'MOZA AY210 Yoke Base', 'Default Title'): 'AY210 FFB Yoke Base',
    ('MOZA', 'crp2-pedals', 'MOZA CRP2 Load Cell Pedals (Throttle+Brake)', 'Default Title'): 'CRP2 Load Cell Pedals',
    ('MOZA', 'esx-steering-wheel', 'MOZA ESX Steering Wheel for PC & Xbox', 'Default Title'): 'ESX Steering Wheel',
    ('MOZA', 'ma3x-sidestick', 'MOZA MA3X Side Stick', 'Default Title'): 'MA3X Sidestick',
    ('MOZA', 'mbooster-pedal-set', 'MOZA mBooster Active Pedal Set (with CRP2 Throttle)', 'Default Title'): 'mBooster Pedal Set',
    ('MOZA', 'mfy-yoke', 'MOZA MFY Yoke Handle', 'Default Title'): 'MFY YOKE Grip',
    ('MOZA', 'mhg-flightstick', 'MOZA MHG Flightstick', 'Default Title'): 'MHG Flight Stick',
    ('MOZA', 'mtlp-panel', 'MOZA MTLP Panel', 'Default Title'): 'MTLP Take-off Landing Panel',
    ('MOZA', 'mtp-throttle', 'MOZA MTP Throttle', 'Default Title'): 'MTP Throttle Panel',
    ('MOZA', 'porsche-mission-r-wheel', 'MOZA Porsche Mission R Steering Wheel', 'Default Title'): 'Porsche MISSION R SW',
    ('MOZA', 'r12-wheelbase', 'MOZA R12 V2 Direct Drive Wheel Base', 'Default Title'): 'R12 V2 Direct Drive (12Nm)',
    ('MOZA', 'r21-ultra', 'MOZA R21 Ultra Direct Drive Wheel Base', 'Default Title'): 'R21 Ultra Direct Drive (21Nm)',
    ('MOZA', 'r25-ultra', 'MOZA R25 Ultra True Torque Direct Drive Wheel Base', 'Default Title'): 'R25 Ultra True Torque (25Nm)',
    ('MOZA', 'r3-racing-bundle-pc', 'MOZA R3 Racing Wheel and Pedals for PC', 'Default Title'): 'R3 Racing Bundle for PC',
    ('MOZA', 'r3-racing-bundle-xbox', 'MOZA R3 Racing Wheel and Pedals for Xbox & PC', 'Default Title'): 'R3 Racing Bundle for XBOX & PC',
    ('MOZA', 'r9-wheelbase', 'MOZA R9 V3 Direct Drive Wheel Base', 'Default Title'): 'R9 V3 Direct Drive (9Nm)',
    ('MOZA', 'revuelto-sim-wheel', 'Revuelto Sim-Racing Steering Wheel', 'Default Title'): 'Lamborghini Revuelto',
    ('Fanatec', 'csl-elite-steering-wheel-porsche-vision-gt', 'CSL Elite Steering Wheel Porsche Vision GT', ''): 'CSL Elite Porsche VGT',
    ('Fanatec', 'podium-steering-wheel-bmw-m4-gt3', 'Podium Steering Wheel BMW M4 GT3', ''): 'Podium BMW M4 GT3',
    ('PXN', 'pxn-vd10-wheel-base', 'PXN VD10 Wheel Base', 'Default Title'): 'VD10 Base (10Nm)',
    ('PXN', 'pxn-vd10-w-cs-bundle-for-pc', 'PXN VD10+W CS R2', 'Default Title'): 'VD10+W CS R2 Bundle',
    ('PXN', 'pxn-vd6-wheel-base', 'PXN VD6 Wheel Base', 'Default Title'): 'VD6 Base (6Nm)',
    ('Honeycomb', 'alpha-flight-controls', 'ALPHA FLIGHT CONTROLS', 'Default Title'): 'Alpha Flight Controls Yoke',
    ('VKB', 'gunfighter-mk-iv-base-only-us', 'Gunfighter Mk.IV - Base Only (US)', 'Default Title'): 'Gunfighter Mk.IV Base',
}


def match_public_product(name, existing, brand, observation=None):
    if any(re.search(r"\b(?:refurb(?:ished)?|renewed|used|open[ -]box|pre[ -]owned)\b", str(value), re.I)
           for value in (name, (observation or {}).get("source_title"), (observation or {}).get("handle"))):
        return None
    if observation:
        key = (brand, observation.get("handle"), observation.get("source_title"), observation.get("variant_title", ""))
        target = PUBLIC_ALIASES.get(key)
        if target:
            selected = [p for p in existing if p["brand"] == brand and p["name"] == target]
            return selected[0] if len(selected) == 1 else None
    identity = public_identity(name, brand)
    candidates = [p for p in existing if p["brand"] == brand
                  and identity and public_identity(p["name"], brand) == identity]
    return candidates[0] if len(candidates) == 1 else None


class _LinkedData(HTMLParser):
    """Collect only application/ld+json scripts; never execute page scripts."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.current = None
        self.documents = []
    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("type") == "application/ld+json":
            self.current = []
    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)
    def handle_endtag(self, tag):
        if tag == "script" and self.current is not None:
            try:
                self.documents.append(json.loads("".join(self.current)))
            except ValueError:
                pass
            self.current = None


def parse_public_jsonld(html, url, brand):
    """Use explicit single USD offers on an official product/collection page."""
    reader = _LinkedData()
    reader.feed(html)
    results = []
    origin = urlsplit(url)
    def walk(node, depth=0):
        if depth > 20:
            return
        if isinstance(node, list):
            for child in node:
                walk(child, depth+1)
        elif isinstance(node, dict):
            types = node.get("@type", [])
            if types == "Product" or (isinstance(types,list) and "Product" in types):
                title = str(node.get("name") or "").strip()
                offers = node.get("offers")
                if isinstance(offers, dict):
                    offers = [offers]
                if not title or not isinstance(offers,list):
                    return
                for offer in offers:
                    if not isinstance(offer,dict) or offer.get("@type") != "Offer" or offer.get("priceCurrency") != "USD":
                        continue
                    if any(k in offer for k in ("lowPrice", "highPrice")):
                        continue
                    availability = offer.get("availability")
                    if availability and not str(availability).endswith("/InStock"):
                        continue
                    condition = offer.get("itemCondition") or node.get("itemCondition")
                    if condition and str(condition).rsplit("/", 1)[-1] != "NewCondition":
                        continue
                    try:
                        if isinstance(offer["price"], bool):
                            continue
                        price = float(offer["price"])
                    except (KeyError, ValueError, TypeError):
                        continue
                    actual_url = urljoin(url, str(offer.get("url") or node.get("url") or url))
                    listing = urlsplit(actual_url)
                    product_path = ("/products/" in listing.path or "/us/en/p/" in listing.path)
                    if brand == "Logitech":
                        # A product detail path, not the driving category page.
                        product_path = bool(re.fullmatch(r"/en-us/(?:products/driving/[^/]+\.html|shop/p/[^/]+)/?", listing.path))
                    elif brand == "Asetek":
                        # Explicit US product detail only; forbid global or EU offers.
                        product_path = bool(re.fullmatch(r"/simsports/us/product/[a-z0-9-]+/?", listing.path))
                    if listing.scheme != "https" or listing.netloc != origin.netloc or not product_path:
                        continue
                    if not math.isfinite(price) or price <= 0:
                        continue
                    handle = listing.path.rstrip("/").split("/")[-1]
                    results.append({"name": title, "price": price, "brand":brand, "source_url": url,
                                    "listing_url": actual_url, "public_catalog": True,
                                    "handle": handle, "source_title": title, "variant_title": ""})
                return
            for key in ("@graph", "itemListElement", "item"):
                if key in node:
                    walk(node[key], depth+1)
    for document in reader.documents:
        walk(document)
    return results


def fetch_public_jsonld(url, brand, timeout):
    start = time.monotonic()
    try:
        origin = urlsplit(url)
        with build_opener().open(Request(url, headers={"User-Agent": "MOZA-CompetitorMonitor/1.0",
                                                       "Accept-Language": "en-US,en;q=0.9"}), timeout=timeout) as resp:
            end = urlsplit(resp.geturl())
            if end.scheme != "https" or end.netloc != origin.netloc:
                raise ValueError("Unverified storefront redirect")
            html = resp.read(16*1024*1024).decode("utf-8")
        products = parse_public_jsonld(html,url,brand)
        if not products:
            raise ValueError("No structured USD offers")
        return {"url":url,"success":True,"content":"","products":products,"error":"",
                "elapsed":round(time.monotonic()-start,1)}
    except Exception as exc:
        return {"url":url,"success":False,"content":"","error":str(exc)[:160],
                "elapsed":round(time.monotonic()-start,1)}


def parse_public_variants(batch, url, brand):
    products = []
    for product in batch:
        if not isinstance(product, dict) or not product.get("title"):
            continue
        variants = product.get("variants") or []
        if not isinstance(variants, list):
            continue
        for variant in variants:
            if not isinstance(variant, dict) or variant.get("available") is not True:
                continue
            try:
                if isinstance(variant.get("price"), bool):
                    continue
                price = float(variant.get("price"))
            except (TypeError, ValueError):
                continue
            if not math.isfinite(price) or price <= 0:
                continue
            title = str(variant.get("title") or "").strip()
            name = str(product["title"])
            if title.casefold() not in {"", "default title"}:
                name += " " + title
            handle = product.get("handle")
            variant_id = variant.get("id")
            listing_url = None
            origin = urlsplit(url)
            if (isinstance(handle, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]*", handle)
                    and origin.scheme == "https" and origin.hostname and not origin.username and not origin.password):
                listing_url = f"https://{origin.hostname}/products/{handle}"
                if isinstance(variant_id, int) and not isinstance(variant_id, bool) and variant_id > 0:
                    listing_url += f"?variant={variant_id}"
            products.append({"name": name, "price": price, "brand": brand,
                             "source_url": url, "listing_url": listing_url, "public_catalog": True,
                             "handle": handle, "source_title": str(product["title"]),
                             "variant_title": title, "variant_id": variant_id})
    return products


def fetch_public_shopify(url, brand, timeout):
    """Read a public collection only after verifying its active currency (USD)."""
    start = time.monotonic()
    origin = urlsplit(url)
    opener = build_opener(HTTPCookieProcessor(CookieJar()))
    def get(target):
        with opener.open(Request(target, headers={"User-Agent": "MOZA-CompetitorMonitor/1.0",
                                                "Accept-Language": "en-US,en;q=0.9"}), timeout=timeout) as resp:
            final = urlsplit(resp.geturl())
            if final.scheme != "https" or final.netloc != origin.netloc:
                raise ValueError("Storefront redirected to an unverified origin")
            return resp.read(16 * 1024 * 1024 + 1).decode("utf-8")
    try:
        if origin.scheme != "https" or not origin.netloc or not origin.path.startswith("/collections/"):
            raise ValueError("Unsupported public collection URL")
        landing = get(url)
        currency = re.search(r"Shopify\.currency\s*=\s*(\{[^}]+\})", landing)
        if not currency or json.loads(currency.group(1)).get("active") != "USD" or float(json.loads(currency.group(1)).get("rate", 0)) != 1.0:
            raise ValueError("Storefront currency is not verified USD")
        products = []
        for page in range(1, 11):
            batch = json.loads(get(url.rstrip("/") + f"/products.json?limit=250&page={page}")).get("products")
            if not isinstance(batch, list):
                raise ValueError("Invalid product catalog")
            products.extend(parse_public_variants(batch, url, brand))
            if len(batch) < 250:
                break
        if not products:
            raise ValueError("No available verified USD variants")
        return {"url": url, "success": True, "products": products, "content": "",
                "elapsed": round(time.monotonic()-start, 1), "error": ""}
    except Exception as exc:
        return {"url": url, "success": False, "content": "", "elapsed": round(time.monotonic()-start, 1),
                "error": str(exc)[:160]}


def fetch_source(brand, url, timeout, public_only):
    if BRAND_CONFIGS[brand].get("public_strategy") == "jsonld":
        result = fetch_public_jsonld(url, brand, timeout)
        if result["success"] or public_only:
            return result
    if BRAND_CONFIGS[brand]["parser"] == "shopify":
        result = fetch_public_shopify(url, brand, timeout)
        if result["success"] or public_only:
            return result
    if public_only:
        return {"url": url, "success": False, "content": "", "elapsed": 0,
                "error": "No verified public catalog configured"}
    if not shutil.which(os.environ.get("BROWSER_ACT_BIN", "browser-act")):
        return {"url": url, "success": False, "content": "", "elapsed": 0,
                "error": "BrowserAct executable missing"}
    return call_stealth_extract(url, timeout)


def call_stealth_extract(url: str, timeout: int = STEALTH_TIMEOUT) -> dict[str, Any]:
    """Call browser-act stealth-extract with retry on 429."""
    last_error = ""
    for attempt in range(1, MAX_RETRIES + 1):
        start = time.time()
        try:
            result = subprocess.run(
                [
                    os.environ.get("BROWSER_ACT_BIN", "browser-act"), "stealth-extract", url,
                    "--content-type", "markdown",
                    "--timeout", str(timeout),
                ],
                capture_output=True, text=True,
                timeout=timeout + 20,
            )
            elapsed = round(time.time() - start, 1)
            output = result.stdout
            err = result.stderr.strip()

            # Check for 429 in error output
            if result.returncode != 0 and re.search(r"\b429\b|Too Many Requests", err + "\n" + output, re.I):
                if attempt < MAX_RETRIES:
                    delay = RETRY_DELAY_BASE * (2 ** (attempt - 1))
                    print(f"     ⏳ 429 rate-limited, retry {attempt}/{MAX_RETRIES} "
                          f"in {delay}s...")
                    time.sleep(delay)
                    continue
                return {"url": url, "success": False,
                        "error": "429 Too Many Requests (max retries)",
                        "elapsed": elapsed, "content": ""}

            # Check for other HTTP errors
            if result.returncode != 0 and re.search(r"230404|\b404\b", err):
                return {"url": url, "success": False,
                        "error": f"Page not found: {url}",
                        "elapsed": elapsed, "content": ""}

            if result.returncode != 0:
                return {"url": url, "success": False,
                        "error": "BrowserAct nonzero exit (check CLI version/authentication)", "elapsed": elapsed, "content": ""}

            # Clean output — skip warning lines at the top
            lines = output.split("\n")
            clean_start = 0
            for i, line in enumerate(lines):
                s = line.strip()
                if s and not any(s.startswith(p) for p in [
                    "C:", "warnings", "Error",
                ]) and "RequestsDependencyWarning" not in s:
                    clean_start = i
                    break
            content = "\n".join(lines[clean_start:])

            if not content.strip():
                return {"url": url, "success": False, "content": "", "elapsed": elapsed, "error": "Empty response"}
            return {"url": url, "success": True, "content": content,
                    "elapsed": elapsed, "error": ""}

        except subprocess.TimeoutExpired:
            return {"url": url, "success": False,
                    "error": f"Timeout ({timeout + 20}s)",
                    "elapsed": timeout + 20, "content": ""}
        except Exception as e:
            last_error = str(e)[:400]
            if attempt < MAX_RETRIES:
                delay = RETRY_DELAY_BASE * (2 ** (attempt - 1))
                time.sleep(delay)
                continue

    return {"url": url, "success": False,
            "error": last_error, "elapsed": 0, "content": ""}


def _extract_price_from_lines(lines: list[str], start_idx: int,
                               max_lookahead: int = 12) -> float | None:
    """Look for a USD price in lines following start_idx.
    Returns the first (sale) price found, or None.

    Handles formats:
      $XX.XX USD
      Sale price$XX.XX USD
      **$XX.XX**              ← bold markdown (PXN)
      ~~$YY.YY~~              ← strikethrough regular price (PXN)
      Sale Price / Regular Price labels (PXN)
      $XX.XX USD $YY.YY USD   ← price range / sale+original
    """
    saw_sale_label = False
    for j in range(max_lookahead):
        idx = start_idx + j
        if idx >= len(lines):
            break
        nl = lines[idx].strip()
        if not nl:
            continue

        # Check for sale price label — the NEXT line with a dollar sign
        # is the sale price (PXN format: Sale Price \n **$XX.XX**)
        nl_lower = nl.lower()
        if "sale price" in nl_lower or "sale" in nl_lower:
            saw_sale_label = True

        # Match all USD prices on this line
        # Also handles **$XX.XX** (bold) and ~~$YY.YY~~ (strikethrough)
        prices = re.findall(r'\$([\d,]+(?:\.\d{2})?)', nl)
        if prices:
            # If we saw a "Sale Price" label, take the first price (the sale price)
            try:
                price = float(prices[0].replace(",", ""))
                if 5 < price < 10000:
                    return price
            except ValueError:
                continue
    return None


# ── Site-specific parsers ──────────────────────────────────────────────

def _clean_markdown_link(name: str) -> str:
    """Remove markdown link wrapper: [Text](url) → Text."""
    m = re.match(r'^\[(.+?)\]\(.*?\)$', name)
    return m.group(1).strip() if m else name


def _extract_product_name_from_line(line: str) -> str | None:
    """Extract product name from a heading line.

    Handles:
      ## Product Name
      ## [Product Name](url)       ← Fanatec-style link heading
      [## Product Name             ← link-embedded heading (Logitech)
      ### Product Name
    """
    s = line.strip()

    # Case 1: [## ... or [### ... — heading inside markdown link (Logitech)
    if s.startswith("[## ") or s.startswith("[### "):
        m = re.match(r'\[#+\s+(.+?)$', s)
        if m:
            return m.group(1).strip()

    # Case 2: ## [Product Name](url) — link heading (Fanatec)
    if s.startswith("## [") and "](http" in s:
        m = re.search(r'^##\s+\[(.+?)\]\(', s)
        if m:
            return m.group(1).strip()

    # Case 3: ## Product Name — standard heading
    if s.startswith("## ") and not s.startswith("### "):
        return _clean_markdown_link(s[3:].strip())

    # Case 4: ### Product Name — sub-heading
    if s.startswith("### "):
        return _clean_markdown_link(s[4:].strip())

    return None


def _parse_shopify_links(content: str, brand: str) -> list[dict]:
    """Parse Shopify storefront markdown in link-based format.

    Used by most Shopify sites (MOZA, PXN, Simagic, etc.) where
    products appear as markdown links followed by price lines:

      [Product Name](URL)
      $XX.XX USD

    Or with sale:
      [Product Name](URL)
      Sale price$XX.XX USDRegular price
      $YY.YY USD

    Or PXN-style:
      * [Add to Cart](URL)
        [Product Name](URL)
        Sale Price
        **$XX.XX**
        Regular Price
        ~~$YY.YY~~
    """
    products = []
    lines = content.split("\n")

    # Link skip patterns (navigation, action links — NOT products)
    # Only applied to short names (< 20 chars); longer names are products
    SKIP_LINK_PATTERNS = re.compile(
        r'^(add to cart|choose options|view|search|login|cart|'
        r'collections?|products?|filters?|sort|'
        r'facebook|twitter|instagram|youtube|tiktok|reddit|discord|'
        r'configurator|racing|flight|explore|support|about|'
        r'home|bundles?|wheel bases?|steering wheels?|pedals?|'
        r'accessor|shop now|sign in|create account|footer|'
        r'menu|subscribe|legal|privacy|terms|cookies)$',
        re.I
    )

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Match markdown link: [Product Name](URL)
        m = re.match(r'^\[(.+?)\]\(https?://[^)]+\)$', line)
        if m:
            name = m.group(1).strip()

            # Skip links that are very short or are navigation buttons
            if (len(name) < 6
                    or (len(name) < 20 and SKIP_LINK_PATTERNS.search(name))
                    or re.match(r'^(Only \d+ left|\d+\.\d+\'|\d+|\$[\d,]+|\*+)$', name)):
                i += 1
                continue

            # Seller rating / review stars
            if re.match(r'^\d+\.\d+\'?$', name):
                i += 1
                continue

            price = _extract_price_from_lines(lines, i + 1, max_lookahead=6)
            if price:
                # Clean name: remove trailing sale/badge annotations
                clean = re.sub(r'\s*[-–—]\s*(Sale|New|Best Seller).*$', '',
                               name, flags=re.I).strip()
                products.append({
                    "name": clean, "price": price, "brand": brand,
                })
        i += 1

    return products


def _parse_shopify(content: str, brand: str) -> list[dict]:
    """Parse Shopify storefront markdown.

    Two-phase: first try link-based format (most common), then
    fall back to heading-based format.

    Heading-based format:
      ## Product Title
      $XX.XX
      Add to cart

    Link-based format:
      [Product Name](URL)
      $XX.XX USD
    """
    # Phase 1: link-based (main format for modern Shopify themes)
    products = _parse_shopify_links(content, brand)
    if products:
        return products

    # Phase 2: heading-based (older Shopify themes)
    lines = content.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        name = _extract_product_name_from_line(line)

        if name and not _skip_heading(name):
            price = _extract_price_from_lines(lines, i + 1)
            if price:
                # Clean name: remove trailing sale/badge annotations
                clean = re.sub(r'\s*[-–—]\s*(Sale|New|Best Seller).*$', '',
                               name, flags=re.I).strip()
                products.append({
                    "name": clean, "price": price, "brand": brand,
                })
        i += 1

    return products


def _parse_logitech(content: str, brand: str) -> list[dict]:
    """Parse Logitech G driving products page.

    Logitech structure (observed from stealth-extract):
      ## RS50 Base
      8 Nm Direct Drive with TRUEFORCE Wheel Base
      Gift with Purchase
      $349.99 - $449.99           ← price range (take min)

      ## RS50 System
      ...
      $599.99 $699.99             ← sale price, original price (take first)
      $100.00 off

      ## RS Pedals
      ...
      $149.99 $159.99
      $10.00 off
    """
    products = []
    lines = content.split("\n")
    i = 0

    while i < len(lines):
        line = lines[i].strip()
        name = _extract_product_name_from_line(line)

        if name and not _skip_heading(name):
            # Skip known non-product entries specific to Logitech
            nl = name.lower()
            if any(kw in nl for kw in [
                "build your", "play now pay", "trueforce technology",
                "subscribe to", "legal trademark", "faqs",
                "sim racing wheels, pedals",
            ]):
                i += 1
                continue

            price = _extract_price_from_lines(lines, i + 1, max_lookahead=8)
            if price:
                clean = re.sub(r'\s*[-–—]\s*(Shop|Buy|Learn More|Buy now).*$',
                               '', name, flags=re.I).strip()
                products.append({
                    "name": clean, "price": price, "brand": brand,
                })
        i += 1

    return products


def _parse_fanatec(content: str, brand: str) -> list[dict]:
    """Parse Fanatec category page markdown."""
    products = []
    lines = content.split("\n")
    i = 0

    while i < len(lines):
        line = lines[i].strip()
        name = _extract_product_name_from_line(line)

        if name and not _skip_heading(name):
            price = _extract_price_from_lines(lines, i + 1)
            if price:
                products.append({
                    "name": name.strip(), "price": price, "brand": brand,
                })
        i += 1

    return products


def _parse_generic(content: str, brand: str) -> list[dict]:
    """Generic parser for any e-commerce site."""
    return _parse_shopify(content, brand)  # same heading+price pattern


EXTRACTORS = {
    "shopify": _parse_shopify,
    "logitech": _parse_logitech,
    "fanatec": _parse_fanatec,
    "generic": _parse_generic,
}


def extract_prices(content: str, brand: str, parser_name: str,
                    source_url: str = "") -> list[dict]:
    extractor = EXTRACTORS.get(parser_name, _parse_generic)
    products = extractor(content, brand)
    # Attach source URL to each product for category-constrained matching
    for p in products:
        p["source_url"] = source_url
    return products


# ── Category hints from URL ────────────────────────────────────────────
# Maps URL path patterns to category keywords for match constraint
URL_CATEGORY_HINTS: dict[str, list[str]] = {
    "sim-racing-bundles": ["bundle", "set", "ready2race", "ready 2 race"],
    "wheel-bases": ["wheel base", "base"],
    "steering-wheels": ["steering wheel", "wheel rim"],
    "wheel-rims": ["wheel rim"],
    "pedals": ["pedal"],
    "add-ons": ["shifter", "handbrake", "hub", "adapter", "mount",
                "clamp", "table", "accessory"],
    "cockpits": ["cockpit"],
    "collection": [],  # generic, no constraint
    "collections": [],  # generic, no constraint
}


def _url_category_hint(url: str) -> str | None:
    """Return a category hint from URL path, or None."""
    url_lower = url.lower()
    for pattern, _ in URL_CATEGORY_HINTS.items():
        if f"/c/{pattern}" in url_lower or f"/{pattern}" in url_lower:
            return pattern
    return None


# ── Product matching ────────────────────────────────────────────────────

# Accessory keywords — products containing these should only
# match other accessory products (not main wheel/bundle entries)
ACCESSORY_KEYWORDS_ = {
    "shifter", "handbrake", "clutch", "mount", "clamp",
    "adapter", "cable", "hub", "module", "table",
    "trophy", "playseat",
}

def _is_accessory(name: str) -> bool:
    """Check if a product name describes an accessory, not a main product."""
    nl = name.lower()
    return any(kw in nl for kw in ACCESSORY_KEYWORDS_)


def _cat_match_score(existing_cat: str, url_hint: str | None) -> int:
    """Score how well the existing product category matches the source URL.

    Returns 0 (no preference) to 3 (strong match).
    """
    if not url_hint or url_hint not in URL_CATEGORY_HINTS:
        return 0  # no URL hint → no preference
    cat_keywords = URL_CATEGORY_HINTS[url_hint]
    if not cat_keywords:
        return 0
    cat_lower = existing_cat.lower()
    for kw in cat_keywords:
        if kw in cat_lower:
            return 3  # strong match
    return 0


def match_product(extracted_name: str, existing: list[dict],
                  brand: str, source_url: str = "") -> dict | None:
    """Fuzzy-match extracted product name to existing prices.js entry.

    For Fanatec multi-page scraping, source_url provides category hints
    to avoid cross-category false matches (e.g. bundle price → single item).
    Candidates are scored and the best match is returned.
    """
    ex = extracted_name.lower().strip()
    ex_accessory = _is_accessory(ex)
    url_hint = _url_category_hint(source_url)

    # Collect model tokens from extracted name
    ex_model_tokens = set(re.findall(
        r'\b(R\d+|G\d+|T\d+|V\d+|P\d+|CSL|DD\d*|GT\s*(?:Neo|One|Pro)?|'
        r'FX\d*|EVO|Alpha|Initium|mBooster|TSW|ESX|HGP|HBP|SRP|CRP|'
        r'VD\d+|MHG|MH16|MA3X|MFY|MTP|MTQ|MTLP|MRP|TQB|TQA|AY210|'
        r'AB[69]|Alpha\s*Prime|WarBRD|STECS|Orion|RS\d*|H-Shifter)\b',
        ex, re.I))

    # Candidates: list of (product, score), higher score = better match
    candidates: list[tuple[dict, int]] = []
    GENERIC_MODEL_TOKENS = {
        "csl", "dd", "gt", "rs", "fx", "srp", "crp", "hgp",
        "hbp", "esx", "tsw", "evo", "alpha", "pro",
    }
    COMMON_WORDS = {
        "the", "a", "an", "and", "or", "of", "in", "for", "with",
        "wheel", "racing", "steering", "base", "drive", "direct",
        "pedal", "pedals", "simulator", "simulation", "sim",
        "pro", "set", "logitech", "force", "shifter", "handbrake",
    }

    for p in existing:
        if p["brand"] != brand:
            continue
        pl = p["name"].lower()
        p_accessory = _is_accessory(pl)
        cat_score = _cat_match_score(p.get("cat", ""), url_hint)
        base_score = 0

        # Accessory vs main product mismatch — skip
        if p_accessory != ex_accessory:
            continue

        # 1) Exact match
        if pl == ex:
            candidates.append((p, 100 + cat_score))
            continue

        # 2) Substring / contains match — but reject if scraped name
        #    has too many extra words (likely a different product variant)
        if pl in ex or ex in pl:
            # Check variant drift: existing significant words should be
            # at least 35% of scraped significant words
            ex_significant = set(ex.split()) - COMMON_WORDS
            pl_significant = set(pl.split()) - COMMON_WORDS
            overlap_ratio = len(pl_significant) / max(len(ex_significant), 1)
            if overlap_ratio >= 0.35:
                candidates.append((p, 80 + cat_score))
            # else: scraped name is too different, fall through to token match
            continue

        # 3) Token-based match
        p_model_tokens = set()
        if ex_model_tokens:
            p_model_tokens = set(re.findall(
                r'\b(R\d+|G\d+|T\d+|V\d+|P\d+|CSL|DD\d*|DD\+|GT\s*(?:Neo|One|Pro)?|'
                r'FX\d*|EVO|Alpha|Initium|mBooster|TSW|ESX|HGP|HBP|SRP|CRP|'
                r'VD\d+|MHG|MH16|MA3X|MFY|MTP|MTQ|MTLP|MRP|TQB|TQA|AY210|'
                r'AB[69]|Alpha\s*Prime|WarBRD|STECS|Orion|RS\d*|H-Shifter)\b',
                pl, re.I))

        if p_model_tokens:
            common_tokens = ex_model_tokens & p_model_tokens
            if common_tokens and p_model_tokens.issubset(ex_model_tokens):
                if len(common_tokens) >= 2:
                    candidates.append((p, 60 + cat_score))
                    continue
                # Single-token match
                token = next(iter(common_tokens)).lower()
                if re.search(r'\d+', token) and token not in GENERIC_MODEL_TOKENS:
                    candidates.append((p, 55 + cat_score))
                    continue
                # Generic single-token → check word overlap
                ex_words = set(ex.split()) - COMMON_WORDS
                p_words = set(pl.split()) - COMMON_WORDS
                if ex_words and p_words:
                    overlap = ex_words & p_words
                    if len(overlap) >= 2:
                        candidates.append((p, 40 + cat_score))
                        continue

        # 4) Significant word overlap fallback
        ex_words = set(ex.split()) - COMMON_WORDS
        p_words = set(pl.split()) - COMMON_WORDS
        if len(ex_words) >= 3 and p_words:
            overlap = ex_words & p_words
            if len(overlap) >= min(3, len(ex_words) // 2 + 1):
                candidates.append((p, 20 + cat_score))

    if not candidates:
        return None

    # Pick candidate with highest score (category-matched preferred)
    candidates.sort(key=lambda x: x[1], reverse=True)
    # Prefer no update over an ambiguous or weakly matched product.
    if candidates[0][1] < 50 or (len(candidates) > 1 and candidates[0][1] - candidates[1][1] < 8):
        return None
    return candidates[0][0]


# Keep old function signature for backward compat (unused but safe)
def _match_product_legacy(extracted_name: str, existing: list[dict],
                          brand: str, source_url: str = "") -> dict | None:
    return match_product(extracted_name, existing, brand, source_url)


def update_price_in_js(content: str, product: dict,
                        new_price: float) -> tuple[str, bool]:
    """Replace a product's price in prices.js text. Returns (new_content, changed)."""
    name_escaped = re.escape(product["name"])
    brand_escaped = re.escape(product["brand"])
    cat_escaped = re.escape(product["cat"])
    pattern = (
        rf"(brand:\s*'{brand_escaped}'\s*,\s*"
        rf"cat:\s*'{cat_escaped}'\s*,\s*"
        rf"name:\s*'{name_escaped}'\s*,\s*"
        rf"price:\s*)([\d.]+)"
    )

    if isinstance(new_price, bool) or not isinstance(new_price, (float, int)) or not math.isfinite(new_price) or new_price <= 0:
        return content, False
    if abs(new_price - product["price"]) < 0.01:
        return content, False

    if len(list(re.finditer(pattern, content))) != 1:
        return content, False
    new_content = re.sub(pattern, lambda m: m.group(1) + str(new_price), content, count=1)
    return new_content, new_content != content


def update_timestamp(content: str) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m")
    content = re.sub(
        r"Last (?:manual|auto) update: \d{4}-\d{2}",
        f"Last auto update: {now}", content)
    return re.sub(r"(const DATA_LAST_UPDATE = ')[^']+(')", lambda m: m[1] + now + m[2], content)


def source_failure_reason(result):
    """Stable source-level error classes without leaking response bodies."""
    msg = str(result.get("error", "")).casefold()
    match = re.search(r"http error (\d{3})", msg)
    if match:
        return f"HTTP {match.group(1)}"
    for token, label in (("timed out", "timeout"), ("redirect", "unverified_redirect"),
                         ("currency", "currency_not_verified"), ("no structured usd", "no_structured_usd_offer"),
                         ("no verified public catalog", "no_public_catalog"),
                         ("no available verified usd", "no_available_usd_offer")):
        if token in msg:
            return label
    return "source_unavailable"


def build_check_status(content, observations, brands, scrape_results=None):
    """Per-SKU evidence of what the current check did (or did not) verify."""
    matched, conflicts = defaultdict(int), defaultdict(int)
    existing = catalog_index(content)
    products = []
    for key, product in sorted(existing.items()):
        brand, category, name = key
        if brand not in brands:
            state, quote = "not_checked", None
        else:
            rows = observations.get(key, [])
            prices = {item[1] for item in rows}
            if len(prices) == 1:
                matched[brand] += 1
                state, quote = "verified", next(iter(prices))
            elif prices:
                conflicts[brand] += 1
                state, quote = "conflict", None
            else:
                state, quote = "unverified", None
        row = {"brand": brand, "category": category, "name": name,
               "status": state, "verified_price": quote}
        if state == "verified":
            row["sources"] = sorted({item[3] for item in observations.get(key, [])
                                     if len(item) > 3 and item[3]})
        products.append(row)
    scrape_results = scrape_results or {}
    return {
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "brands": {brand: {"matched": matched[brand],
                           "conflicts": conflicts[brand],
                           "total": sum(p["brand"] == brand for p in existing.values()),
                           "sources_attempted": len(scrape_results.get(brand, [])),
                           "sources_succeeded": sum(bool(r.get("success")) for r in scrape_results.get(brand, [])),
                           "candidates": sum(len(r.get("products", [])) for r in scrape_results.get(brand, []) if r.get("success")),
                           "source_failures": [source_failure_reason(r) for r in scrape_results.get(brand, []) if not r.get("success")],
                           "source_configured": bool(brands[brand].get("urls"))}
                   for brand in brands},
        "products": products,
    }


def update_coverage(content, observations, brands, scrape_results=None):
    """Record actual match coverage, not a claim that every price is fresh."""
    status = build_check_status(content, observations, brands, scrape_results)
    declaration = "const DATA_CHECK_STATUS = " + json.dumps(status, ensure_ascii=True) + ";"
    if re.search(r"^const DATA_CHECK_STATUS = .*;\s*$", content, re.M):
        return re.sub(r"^const DATA_CHECK_STATUS = .*;\s*$", lambda _: declaration, content, flags=re.M)
    return content.rstrip() + "\n" + declaration + "\n"


def load_scraper_log() -> dict:
    if os.path.exists(SCRAPER_LOG_PATH):
        try:
            with open(SCRAPER_LOG_PATH, "r", encoding="utf-8") as f:
                log = json.load(f)
                if isinstance(log, dict) and isinstance(log.get("runs"), list):
                    return log
        except (json.JSONDecodeError, IOError):
            pass
    return {"runs": []}


def save_scraper_log(log: dict) -> None:
    os.makedirs(os.path.dirname(SCRAPER_LOG_PATH), exist_ok=True)
    atomic_write(SCRAPER_LOG_PATH, json.dumps(log, indent=2, ensure_ascii=False))


# ── Main ───────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(
        description="MOZA Price Monitor — verified public USD catalogs"
    )
    ap.add_argument("--dry-run", action="store_true",
                    help="Preview only, no files written")
    ap.add_argument("--brand", type=str,
                    help="Single brand, e.g. MOZA or Fanatec")
    ap.add_argument("--timeout", type=int, default=STEALTH_TIMEOUT,
                    help=f"Seconds per stealth-extract (default {STEALTH_TIMEOUT})")
    ap.add_argument("--sequential", action="store_true",
                    help="Scrape URLs one-at-a-time (avoids rate limits)")
    ap.add_argument("--public-only", action="store_true",
                    help="Use only direct, verified public USD catalogs (no BrowserAct)")
    ap.add_argument("--save-raw", type=str,
                    help="Save raw markdown output to directory for debugging")
    args = ap.parse_args()

    print("=" * 62)
    print("  MOZA Competitor Price Monitor — Price Update Tool")
    print("  Engine: public USD catalogs" + ("" if args.public_only else " + optional BrowserAct"))
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 62)

    # Select brands
    if args.brand:
        if args.brand not in BRAND_CONFIGS:
            print(f"\n  ❌ Unknown brand: {args.brand}")
            print(f"  Available: {', '.join(BRAND_CONFIGS.keys())}")
            return 1
        brands = {args.brand: BRAND_CONFIGS[args.brand]}
        print(f"\n  🎯 Single brand: {args.brand}")
    else:
        brands = BRAND_CONFIGS
        print(f"\n  🌐 All brands: {len(brands)}")

    # Read existing data
    print("\n  📖 Reading prices.js...")
    current = read_prices_js()
    try:
        existing = list(catalog_index(current).values())
    except ValueError as exc:
        print(f"Invalid catalog: {exc}; no files written", file=sys.stderr)
        return 1
    print(f"  Loaded {len(existing)} products across "
          f"{len(set(p['brand'] for p in existing))} brands")

    # Collect all URLs to scrape
    all_urls: list[tuple[str, str]] = []  # (brand, url)
    for brand, cfg in brands.items():
        for u in cfg["urls"]:
            all_urls.append((brand, u))

    if not all_urls:
        print("No configured sources for requested brands; existing prices unchanged.", file=sys.stderr)
        return 1
    if not existing:
        print("No existing products parsed; refusing to modify file.", file=sys.stderr)
        return 1

    # ── Scrape ──
    mode = "sequential" if args.sequential else "parallel"
    print(f"\n  🔍 Scraping {len(all_urls)} URLs ({mode}, "
          f"timeout={args.timeout}s)...\n")

    scrape_results: dict[str, list[dict]] = {}  # brand → list of per-URL results

    if args.sequential:
        for brand, url in all_urls:
            r = fetch_source(brand, url, args.timeout, args.public_only)
            scrape_results.setdefault(brand, []).append(r)
            status = "✅" if r["success"] else "❌"
            clen = len(r["content"]) if r["success"] else 0
            print(f"  {status} {brand:14s} | {r['elapsed']:5.1f}s  "
                  f"({clen:,} chars)"
                  + (f"  ERR: {r['error'][:70]}" if not r["success"] else ""))
    else:
        with ThreadPoolExecutor(max_workers=4) as ex:
            futures = {}
            for brand, url in all_urls:
                f = ex.submit(fetch_source, brand, url, args.timeout, args.public_only)
                futures[f] = (brand, url)

            for f in as_completed(futures):
                brand, url = futures[f]
                r = f.result()
                scrape_results.setdefault(brand, []).append(r)
                status = "✅" if r["success"] else "❌"
                clen = len(r["content"]) if r["success"] else 0
                print(f"  {status} {brand:14s} | {r['elapsed']:5.1f}s  "
                      f"({clen:,} chars)"
                      + (f"  ERR: {r['error'][:70]}" if not r["success"] else ""))

    # Save raw for debugging
    if args.save_raw:
        os.makedirs(args.save_raw, exist_ok=True)
        for brand, results in scrape_results.items():
            for i, r in enumerate(results):
                if r["success"]:
                    fname = f"{brand}_{i}.md"
                    path = os.path.join(args.save_raw, fname)
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(r["content"])
        print(f"\n  💾 Raw output saved to {args.save_raw}/")

    # ── Parse ──
    print(f"\n  📊 Parsing extracted prices...")
    all_updates: list[dict] = []
    observations = defaultdict(list)

    for brand, cfg in brands.items():
        results = scrape_results.get(brand, [])
        extracted: list[dict] = []
        for r in results:
            if r["success"]:
                extracted += r["products"] if "products" in r else extract_prices(
                    r["content"], brand, cfg["parser"], source_url=r["url"]
                )

        if not extracted:
            print(f"\n  ⚠️  {brand}: no products extracted ("
                  f"{sum(1 for r in results if r['success'])} pages ok, "
                  f"{sum(1 for r in results if not r['success'])} failed)")
            continue

        print(f"\n  🏷️  {brand}: {len(extracted)} products found in page"
              + ("s" if len(results) > 1 else ""))

        matched = 0
        unmatched: list[dict] = []
        for ep in extracted:
            # For multi-page brands, filter candidates by URL category
            src_url = ep.get("source_url", "")
            candidates = existing
            url_hint = _url_category_hint(src_url)
            if url_hint and len(brands.get(brand, {}).get("urls", [])) > 1:
                # Multi-page brand: only match against same-category products
                hint_kws = URL_CATEGORY_HINTS.get(url_hint, [])
                if hint_kws:
                    candidates = [
                        p for p in existing
                        if p["brand"] == brand
                        and any(kw in p.get("cat", "").lower() for kw in hint_kws)
                    ]
            match = (match_public_product(ep["name"], candidates, brand, ep)
                     if ep.get("public_catalog") else
                     match_product(ep["name"], candidates, brand, source_url=src_url))
            if match:
                price = ep.get("price")
                if isinstance(price, bool) or not isinstance(price, (int, float)) or not math.isfinite(price) or price <= 0:
                    continue
                matched += 1
                key = (brand, match["cat"], match["name"])
                evidence_url = ep.get("listing_url") or src_url
                # Only store public HTTPS source URLs, without tracking queries.
                try:
                    parsed_url = urlsplit(evidence_url)
                    source = f"https://{parsed_url.hostname}{parsed_url.path}" if parsed_url.scheme == "https" and parsed_url.hostname else ""
                    # Keep the verified variant identifier, never tracking parameters.
                    variant_id = ep.get("variant_id")
                    if source and isinstance(variant_id, int) and not isinstance(variant_id, bool) and variant_id > 0 and parsed_url.query == f"variant={variant_id}":
                        source += f"?variant={variant_id}"
                except (ValueError, TypeError):
                    source = ""
                observations[key].append((match, round(price, 2), ep["name"], source))
            else:
                unmatched.append(ep)

        print(f"     Candidate matches (before conflict resolution): {matched}/{len(extracted)}")
        if matched == 0:
            print(f"     ⚠️  0 of {len(extracted)} matched to known products")
        elif unmatched:
            print(f"     ℹ️  {matched} matched, {len(unmatched)} unmatched: "
                  + ", ".join(p["name"][:40] for p in unmatched[:5])
                  + (f" (+{len(unmatched)-5} more)" if len(unmatched) > 5 else ""))

    # Multiple pages may disagree on a variant's price. Do not pick whichever
    # happened to finish last; keep the published value until conflict is resolved.
    conflicts = 0
    for (brand, category, name), items in observations.items():
        prices = {item[1] for item in items}
        if len(prices) != 1:
            conflicts += 1
            print(f"  ⚠️ Conflicting prices for {brand} / {name}; unchanged")
            continue
        product, price, scraped_name = items[0][:3]
        if abs(price - product["price"]) >= 0.01:
            all_updates.append({"brand": brand, "category": category, "product": name,
                                "old_price": product["price"], "new_price": price,
                                "scraped_name": scraped_name})
    verified_brands = has_verified_observations(observations)
    failed = sorted(brand for brand, cfg in brands.items()
                    if brand not in verified_brands)
    audit = build_check_status(current, observations, brands, scrape_results)
    print("Coverage summary: " + json.dumps(audit["brands"], ensure_ascii=True, sort_keys=True))
    if not verified_brands:
        print("No verified product matches. Existing prices retained.", file=sys.stderr)
        if not args.dry_run:
            log = load_scraper_log()
            log["runs"].append({
                "timestamp": datetime.now(timezone.utc).isoformat(), "outcome": "failed",
                "brands": len(brands), "updates": [], "unverified_brands": failed,
                "conflicts": conflicts, "coverage": audit,
            })
            log["runs"] = log["runs"][-30:]
            save_scraper_log(log)
        return 1
    if failed:
        print("Brands not verified (old prices retained): " + ", ".join(failed))
    if conflicts:
        print(f"{conflicts} conflicting matches skipped.")

    # ── Summary ──
    print(f"\n  {'─' * 60}")
    print(f"  📝 {len(all_updates)} price changes detected\n")

    if not all_updates:
        print("  No changes among verified matches; unverified prices were retained.")
    else:
        for u in all_updates:
            diff = u["new_price"] - u["old_price"]
            arrow = "📈" if diff > 0 else "📉"
            print(f"  {arrow} {u['brand']:12s} | {u['product'][:45]:45s} | "
                  f"${u['old_price']:>8.2f} → ${u['new_price']:>8.2f} "
                  f"({diff:+.2f})")

    # ── Write ──
    if args.dry_run:
        print(f"\n  🧪 DRY RUN — no files written.")
        print(f"  Would update {len(all_updates)} prices.")
    else:
        new_content = current
        applied = []
        for u in all_updates:
            for p in existing:
                if p["brand"] == u["brand"] and p["cat"] == u["category"] and p["name"] == u["product"]:
                    nc, changed = update_price_in_js(new_content, p, u["new_price"])
                    if changed:
                        new_content = nc
                        applied.append(u)
                    break
        if applied:
            new_content = update_timestamp(new_content)
        new_content = update_coverage(new_content, observations, brands, scrape_results)
        try:
            if len(applied) != len(all_updates):
                raise ValueError("A planned price change could not be applied")
            validate_catalog_update(current, new_content, all_updates)
        except ValueError as exc:
            print(f"Catalog validation failed: {exc}; no prices written", file=sys.stderr)
            return 1
        write_prices_js(new_content)
        log = load_scraper_log()
        log["runs"].append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "outcome": "partial" if failed or conflicts else "success", "brands": len(brands),
            "updates": applied, "unverified_brands": failed, "conflicts": conflicts, "coverage": audit,
        })
        log["runs"] = log["runs"][-30:]
        save_scraper_log(log)
        print(f"Applied {len(applied)} changes; saved coverage and audit log.")
    print(f"\n  {'=' * 62}")
    print(f"  Done: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  {'=' * 62}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
