"""Serve only the public dashboard and its generated price data."""
import os
from pathlib import Path
from flask import Flask, send_from_directory, jsonify

ROOT = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=None)


@app.get("/healthz")
def healthz():
    files = [ROOT/"index.html", ROOT/"data"/"prices.js", ROOT/"vendor"/"chart.umd.min.js"]
    ready = all(p.is_file() and p.stat().st_size > 0 for p in files)
    return jsonify(status="ok" if ready else "unavailable", service="competitor-monitor",
                   commit=os.environ.get("RENDER_GIT_COMMIT", "")[:12]), 200 if ready else 503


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
