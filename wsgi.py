"""Serve only the public dashboard and its generated price data."""
import os
from pathlib import Path
from flask import Flask, send_from_directory, jsonify
from scripts.update_prices import catalog_index
import json
import re
import math
from datetime import datetime, timezone
from collections import Counter

ROOT = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=None)


@app.get("/healthz")
def healthz():
    files = [ROOT/"index.html", ROOT/"data"/"prices.js", ROOT/"vendor"/"chart.umd.min.js"]
    ready = all(p.is_file() and p.stat().st_size > 0 for p in files)
    try:
        if ready:
            catalog_index((ROOT / "data" / "prices.js").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        ready = False
    return jsonify(status="ok" if ready else "unavailable", service="competitor-monitor",
                   commit=os.environ.get("RENDER_GIT_COMMIT", "")[:12]), 200 if ready else 503


@app.get("/api/coverage")
def coverage():
    """Read-only status with explicit distinction between recorded and verified prices."""
    try:
        content = (ROOT / "data" / "prices.js").read_text(encoding="utf-8")
        catalog = catalog_index(content)
        stamp = re.search(r"const DATA_LAST_UPDATE = '([^']+)';", content)
        status = re.search(r"^const DATA_CHECK_STATUS = (.*);\s*$", content, re.M)
        checked = json.loads(status[1]) if status else None
        return jsonify(total_products=len(catalog), last_recorded_update=stamp[1] if stamp else None,
                       last_check=checked, verification_available=checked is not None)
    except (OSError, ValueError):
        return jsonify(error="Catalog unavailable"), 503

@app.get("/api/operational-status")
def operational_status():
    """Monthly verification freshness is separate from basic web readiness."""
    try:
        content = (ROOT / "data" / "prices.js").read_text(encoding="utf-8")
        catalog = catalog_index(content)
        declared = re.search(r"^const DATA_CHECK_STATUS = (.*);\s*$", content, re.M)
        check = json.loads(declared[1]) if declared else {}
        if not isinstance(check,dict):
            raise ValueError("Invalid verification status")
        checked = check.get("checked_at")
        products = check.get("products",[])
        identities = set()
        counts = Counter()
        for item in products:
            key = (item.get("brand"),item.get("category"),item.get("name"))
            if key not in catalog or key in identities:
                raise ValueError("Invalid verification identity")
            identities.add(key)
            state = item.get("status")
            if state not in {"verified","unverified","conflict","not_checked"}:
                raise ValueError("Invalid verification state")
            if state == "verified":
                quote = item.get("verified_price")
                if isinstance(quote,bool) or not isinstance(quote,(int,float)) or not math.isfinite(quote) or quote <= 0 or abs(quote-catalog[key]["price"]) >= 0.01:
                    raise ValueError("Verified quote does not match catalog")
            counts[state] += 1
        age_days = None
        if checked:
            dt = datetime.fromisoformat(checked.replace("Z","+00:00"))
            if dt.tzinfo is not None:
                age_days = round((datetime.now(timezone.utc)-dt).total_seconds()/86400,2)
        verified = counts["verified"]
        stale = age_days is None or not 0 <= age_days <= 40 or not verified
        return jsonify(service="competitor-monitor",status="stale" if stale else "partial" if verified < len(catalog) else "current",
                       stale=stale,last_verified_at=checked if verified else None,age_days=age_days,
                       expected_products=len(catalog),verified_products=verified,
                       unverified_products=len(catalog)-verified,conflicts=counts["conflict"],
                       commit=os.environ.get("RENDER_GIT_COMMIT","")[:12])
    except (OSError, ValueError, TypeError, AttributeError):
        return jsonify(service="competitor-monitor",status="unavailable"),503


@app.get("/")
@app.get("/index.html")
def index():
    return send_from_directory(ROOT, "index.html")


@app.get("/data/prices.js")
def prices():
    return send_from_directory(ROOT / "data", "prices.js", max_age=0)


@app.get("/vendor/chart.umd.min.js")
def chart_js():
    return send_from_directory(ROOT / "vendor", "chart.umd.min.js")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
