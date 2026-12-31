"""Verify a price snapshot without executing its JavaScript or accessing the network."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
from urllib.parse import urlsplit

if __package__:
    from .update_prices import catalog_index
else:
    from update_prices import catalog_index


def verify_snapshot(content):
    """Cross-check the full SKU ledger and its summary against actual prices."""
    catalog = catalog_index(content)
    match = re.findall(r"^const DATA_CHECK_STATUS = (.*);\s*$", content, re.M)
    if len(match) > 1:
        raise ValueError("Duplicate verification declarations")
    check = json.loads(match[0]) if match else None
    counts = Counter()
    by_brand = defaultdict(Counter)
    brand_totals = Counter(k[0] for k in catalog)
    age_days = None
    if check is not None:
        if not isinstance(check, dict) or not isinstance(check.get("products"), list) or not isinstance(check.get("brands"), dict):
            raise ValueError("Invalid verification ledger")
        stamp = datetime.fromisoformat(check["checked_at"].replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            raise ValueError("Verification timestamp must include timezone")
        age_days = round((datetime.now(timezone.utc) - stamp).total_seconds() / 86400, 2)
        identities = set()
        for item in check["products"]:
            key = (item["brand"], item["category"], item["name"])
            if key not in catalog or key in identities:
                raise ValueError("Invalid or duplicate verification identity")
            identities.add(key)
            state = item["status"]
            if state not in {"verified", "unverified", "conflict", "not_checked"}:
                raise ValueError("Invalid verification state")
            if (state == "not_checked") != (key[0] not in check["brands"]):
                raise ValueError("Brand check scope mismatch")
            quote = item.get("verified_price")
            if state == "verified":
                if isinstance(quote, bool) or not isinstance(quote, (int, float)) or not math.isfinite(quote) or quote <= 0 or abs(quote - catalog[key]["price"]) >= 0.01:
                    raise ValueError("Verified quote does not match catalog")
                sources = item.get("sources")
                if sources is not None:
                    if not isinstance(sources, list) or any(not isinstance(url, str) for url in sources):
                        raise ValueError("Invalid source evidence")
                    for url in sources:
                        parsed = urlsplit(url)
                        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
                            raise ValueError("Invalid source evidence URL")
            elif quote is not None:
                raise ValueError("Unverified SKU must not claim a verified quote")
            counts[state] += 1
            by_brand[key[0]][state] += 1
        if identities != set(catalog):
            raise ValueError("Verification ledger does not cover every catalog identity")
        for brand, report in check["brands"].items():
            if brand not in brand_totals or not isinstance(report, dict):
                raise ValueError("Unexpected brand summary")
            for field, expected in (("total", brand_totals[brand]), ("matched", by_brand[brand]["verified"]),
                                    ("conflicts", by_brand[brand]["conflict"])):
                if type(report.get(field)) is not int or report[field] != expected:
                    raise ValueError(f"Brand summary mismatch: {field}")
    else:
        counts["not_checked"] = len(catalog)
    recorded = re.search(r"const DATA_LAST_UPDATE = '([^']+)';", content)
    return {"sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
            "total_products": len(catalog), "last_recorded_update": recorded[1] if recorded else None,
            "last_check": check, "verification_available": check is not None,
            "verified_products": counts["verified"], "conflicts": counts["conflict"],
            "not_checked_products": counts["not_checked"], "checked_unverified_products": counts["unverified"],
            "unverified_products": len(catalog) - counts["verified"], "age_days": age_days}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--sha256", help="Expected exact UTF-8 snapshot SHA-256")
    args = parser.parse_args()
    raw = args.snapshot.read_bytes()
    report = verify_snapshot(raw.decode("utf-8"))
    if args.sha256 and report["sha256"] != args.sha256.lower():
        raise ValueError("Snapshot SHA-256 mismatch")
    if not report["verification_available"]:
        raise ValueError("No verification ledger in snapshot")
    print(json.dumps({k: v for k, v in report.items() if k != "last_check"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
