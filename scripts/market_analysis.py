"""Read-only market summaries based exclusively on validated source observations."""
from collections import defaultdict, Counter
from statistics import median

from .update_prices import catalog_index
from .verify_snapshot import verify_snapshot


def market_analysis(content):
    report = verify_snapshot(content)
    catalog = catalog_index(content)
    ledger = {(r["brand"], r["category"], r["name"]): r
              for r in (report["last_check"] or {}).get("products", [])}
    groups = defaultdict(list)
    for brand, category, name in catalog:
        evidence = ledger.get((brand, category, name), {"status": "not_checked"})
        for group in ((brand, None), (None, category), (brand, category)):
            groups[group].append(evidence)

    def summary(key, rows):
        counts = Counter(r["status"] for r in rows)
        prices = [r["verified_price"] for r in rows if r["status"] == "verified"]
        return {"brand": key[0], "category": key[1], "total": len(rows),
                "verified": len(prices), "coverage_pct": round(100*len(prices)/len(rows), 1),
                "not_checked": counts["not_checked"], "unverified": counts["unverified"],
                "conflicts": counts["conflict"],
                "min_usd": round(min(prices),2) if prices else None,
                "median_usd": round(median(prices),2) if prices else None,
                "max_usd": round(max(prices),2) if prices else None}

    rows = [summary(k, v) for k,v in sorted(groups.items(),key=lambda item: tuple(x or "" for x in item[0]))]
    return {"snapshot_sha256": report["sha256"], "checked_at": (report["last_check"] or {}).get("checked_at"),
            "age_days": report["age_days"], "currency": "USD",
            "scope": "Verified public quotes only; statistics describe covered SKUs, not the entire market.",
            "total_products": report["total_products"], "verified_products": report["verified_products"],
            "brands": [r for r in rows if r["category"] is None],
            "categories": [r for r in rows if r["brand"] is None],
            "brand_categories": [r for r in rows if r["brand"] is not None and r["category"] is not None]}
