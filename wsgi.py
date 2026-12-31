"""Serve only the public dashboard and its generated price data."""
import os
from pathlib import Path
from flask import Flask, send_from_directory, jsonify
from scripts.update_prices import catalog_index
from scripts.verify_snapshot import verify_snapshot
from scripts.market_analysis import market_analysis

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
        report = verify_snapshot((ROOT / "data" / "prices.js").read_bytes().decode("utf-8"))
        return jsonify(**report)
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        return jsonify(error="Catalog or verification ledger unavailable"), 503


@app.get("/api/market-analysis")
def market():
    try:
        return jsonify(market_analysis((ROOT / "data" / "prices.js").read_bytes().decode("utf-8")))
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        return jsonify(error="Catalog or verification ledger unavailable"), 503


@app.get("/api/operational-status")
def operational_status():
    """Monthly verification freshness is separate from basic web readiness."""
    try:
        report = verify_snapshot((ROOT / "data" / "prices.js").read_bytes().decode("utf-8"))
        verified = report["verified_products"]
        age_days = report["age_days"]
        stale = age_days is None or not 0 <= age_days <= 40 or not verified
        return jsonify(service="competitor-monitor", status="stale" if stale else "partial" if verified < report["total_products"] else "current",
                       stale=stale, last_verified_at=report["last_check"]["checked_at"] if verified else None,
                       age_days=age_days, expected_products=report["total_products"],
                       verified_products=verified, unverified_products=report["unverified_products"],
                       conflicts=report["conflicts"], not_checked_products=report["not_checked_products"],
                       checked_unverified_products=report["checked_unverified_products"], snapshot_sha256=report["sha256"],
                       commit=os.environ.get("RENDER_GIT_COMMIT", "")[:12])
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        return jsonify(service="competitor-monitor", status="unavailable"), 503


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
