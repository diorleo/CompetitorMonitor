"""Offline regressions for price matching, script behavior and web serving."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import update_prices as update
from wsgi import app


class TestCompetitor(unittest.TestCase):
    def test_public_routes_only(self):
        c = app.test_client()
        for path in ("/","/index.html","/data/prices.js","/healthz"):
            with c.get(path) as response:
                self.assertEqual(response.status_code,200)
        for path in ("/.git/config","/wsgi.py","/scripts/update_prices.py","/missing"):
            self.assertEqual(c.get(path).status_code,404)

    def test_parse_and_update(self):
        existing = update.parse_js_products(update.read_prices_js())
        self.assertGreater(len(existing), 50)
        p = existing[0]
        content = update.read_prices_js()
        result, changed = update.update_price_in_js(content,p,p["price"]+1)
        self.assertTrue(changed)
        self.assertNotEqual(content, result)
        self.assertFalse(update.update_price_in_js(content,p,float("nan"))[1])
        self.assertFalse(update.update_price_in_js("",p,100)[1])

    def test_ambiguous_match_is_rejected(self):
        existing = [{"brand":"MOZA","name":"R5 bundle","cat":"Bundle","price":100},
                    {"brand":"MOZA","name":"R5 bundle","cat":"Bundle","price":200}]
        self.assertIsNone(update.match_product("R5 bundle", existing, "MOZA"))

    def test_public_identity_and_variants(self):
        existing = [{"brand":"MOZA","name":"KS Steering Wheel","cat":"Wheel","price":100}]
        self.assertIsNotNone(update.match_public_product("MOZA KS Wheel", existing, "MOZA"))
        self.assertIsNone(update.match_public_product("MOZA KS Pro Wheel", existing, "MOZA"))
        data = [{"title":"KS Wheel", "variants":[
            {"title":"Default Title","price":"129.99","available":True},
            {"title":"Pro","price":"999","available":False},
            {"title":"Lite","price":"NaN","available":True}]}]
        result = update.parse_public_variants(data, "https://example.com", "MOZA")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["price"],129.99)

    def test_jsonld_requires_single_usd_and_exact_edition(self):
        data = """<script type="application/ld+json">{"@type":"ItemList","itemListElement":[
        {"@type":"ListItem","item":{"@type":"Product","name":"CSL DD (8 Nm)",
        "url":"https://www.fanatec.com/us/en/p/wheel-bases/csl-dd","offers":{"@type":"Offer","price":"399.99","priceCurrency":"USD"}}},
        {"@type":"ListItem","item":{"@type":"Product","name":"CSL DD+ (8 Nm)",
        "url":"https://www.fanatec.com/us/en/p/wheel-bases/ddplus","offers":{"@type":"Offer","price":"100","priceCurrency":"EUR"}}}]}</script>"""
        rows=update.parse_public_jsonld(data,"https://www.fanatec.com/us/en/c/wheel-bases","Fanatec")
        self.assertEqual(len(rows),1)
        existing=[{"brand":"Fanatec","name":"CSL DD+ (8Nm)","cat":"Base","price":600}]
        self.assertIsNone(update.match_public_product(rows[0]["name"],existing,"Fanatec",rows[0]))

    def test_simagic_variant_mapping_requires_exact_variant(self):
        existing=[{"brand":"Simagic","name":"Alpha EVO Sport (9Nm)","cat":"Base","price":400}]
        ep={"handle":"simagic-alpha-evo-wheel-base-9nm-12nm-18nm","source_title":"Alpha EVO Wheel Base – 9Nm/ 12Nm / 18Nm","variant_title":"9nm"}
        self.assertEqual(update.match_public_product("Alpha EVO Wheel Base 9nm",existing,"Simagic",ep),existing[0])
        self.assertIsNone(update.match_public_product("Alpha EVO Wheel Base 9nm + GT Neo",existing,"Simagic",{**ep,"variant_title":"EVO Sport 9nm+GT Neo"}))

    def test_catalog_guard_and_coverage_status(self):
        content = update.read_prices_js()
        rows = update.catalog_index(content)
        p = next(iter(rows.values()))
        candidate, ok = update.update_price_in_js(content, p, p["price"] + 1)
        self.assertTrue(ok)
        changes = [{"brand":p["brand"],"category":p["cat"],"product":p["name"],
                    "old_price":p["price"],"new_price":p["price"]+1}]
        update.validate_catalog_update(content,candidate,changes)
        with self.assertRaisesRegex(ValueError,"Unexpected price"):
            update.validate_catalog_update(content,candidate,[])
        with self.assertRaises(ValueError):
            update.catalog_index(content.replace("price: 259,", "price: NaN,", 1))
        c = app.test_client()
        status = c.get("/api/coverage").json
        self.assertEqual(status["total_products"],len(rows))
        self.assertEqual(status["verification_available"],status["last_check"] is not None)

    def test_operational_status_distinguishes_verified_from_total(self):
        from datetime import datetime, timezone
        content = update.read_prices_js()
        p = next(iter(update.catalog_index(content).values()))
        state = update.update_coverage(content, {(p["brand"],p["cat"],p["name"]):[(p,p["price"],p["name"],"https://example.com")]},
                                       {p["brand"]:{"urls":[]}})
        with patch("wsgi.Path.read_bytes",return_value=state.encode("utf-8")):
            response = app.test_client().get("/api/operational-status")
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json["status"],"partial")
        self.assertEqual(response.json["verified_products"],1)
        self.assertEqual(response.json["unverified_products"],len(update.catalog_index(content))-1)

    def test_all_conflicting_observations_never_write(self):
        p = next(iter(update.catalog_index(update.read_prices_js()).values()))
        fixture = {"success":True,"content":"fixture","elapsed":0,"url":"https://example.com",
                   "products":[{"name":p["name"],"price":100,"public_catalog":True},
                               {"name":p["name"],"price":200,"public_catalog":True}]}
        with patch.object(sys,"argv",["update","--brand","MOZA","--public-only","--sequential"]), \
                patch.object(update,"fetch_source",return_value=fixture), \
                patch.object(update,"match_public_product",return_value=p), \
                patch.object(update,"write_prices_js") as write, \
                patch.object(update,"save_scraper_log") as log:
            self.assertEqual(update.main(),1)
            write.assert_not_called()
            log.assert_called_once()
            self.assertEqual(log.call_args.args[0]["runs"][-1]["outcome"],"failed")

    def test_conflicting_brand_not_counted_as_verified(self):
        observations = {("MOZA","Bundle","A"):[({},100,"A"),({},200,"A")],
                        ("Fanatec","Base","B"):[({},100,"B"),({},100,"B")]}
        self.assertEqual(update.has_verified_observations(observations),{"Fanatec"})

    @patch.object(update.shutil, "which", return_value=None)
    @patch.object(update, "fetch_public_jsonld", return_value={"success":False,"url":"https://www.logitechg.com/en-us/products/driving.html","content":"","elapsed":0,"error":"No structured USD offers"})
    def test_missing_cli_fails_without_writing(self, jsonld, which):
        with patch.object(sys, "argv", ["update", "--brand", "Logitech", "--public-only", "--dry-run"]), \
             patch.object(update, "write_prices_js") as write:
            self.assertEqual(update.main(),1)
            write.assert_not_called()


if __name__ == "__main__":
    unittest.main()
