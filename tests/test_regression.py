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
        for path in ("/","/index.html","/data/prices.js"):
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

    @patch.object(update.shutil, "which", return_value=None)
    def test_missing_cli_fails_without_writing(self, which):
        with patch.object(sys, "argv", ["update", "--brand", "MOZA"]), \
             patch.object(update, "write_prices_js") as write:
            self.assertEqual(update.main(),1)
            write.assert_not_called()


if __name__ == "__main__":
    unittest.main()
