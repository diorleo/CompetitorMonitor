import unittest
from unittest.mock import patch
from scripts.market_analysis import market_analysis
from scripts.update_prices import read_prices_js, catalog_index, update_coverage
from wsgi import app

class MarketAnalysis(unittest.TestCase):
    def test_only_verified_quotes_enter_statistics(self):
        content=read_prices_js()
        key, product=next(iter(catalog_index(content).items()))
        checked=update_coverage(content,{key:[(product,product["price"],product["name"],"https://example.com/a")]},{key[0]:{"urls":[]}})
        analysis=market_analysis(checked)
        self.assertEqual(analysis["verified_products"],1)
        self.assertEqual(sum(r["verified"] for r in analysis["brands"]),1)
        self.assertEqual(sum(r["total"] for r in analysis["categories"]),analysis["total_products"])
        selected=next(r for r in analysis["brands"] if r["brand"]==key[0])
        self.assertEqual(selected["median_usd"],product["price"])
        self.assertTrue(all(r["median_usd"] is None for r in analysis["brands"] if not r["verified"]))
        with patch("wsgi.Path.read_bytes",return_value=checked.encode()):
            self.assertEqual(app.test_client().get("/api/market-analysis").json,analysis)
        with patch("wsgi.Path.read_bytes",return_value=b"corrupted"):
            self.assertEqual(app.test_client().get("/api/market-analysis").status_code,503)
