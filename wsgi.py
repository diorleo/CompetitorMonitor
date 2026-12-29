"""Serve only the public dashboard and its generated price data."""
import os
from pathlib import Path
from flask import Flask, send_from_directory, jsonify
from scripts.update_prices import catalog_index
import json
import re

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
