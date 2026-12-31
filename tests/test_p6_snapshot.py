"""The snapshot digest and counts must describe the same actual catalog."""
import json
import re
import unittest
from unittest.mock import patch
from scripts.update_prices import read_prices_js, catalog_index, update_coverage
from scripts.verify_snapshot import verify_snapshot
from wsgi import app


class SnapshotValidation(unittest.TestCase):
    def setUp(self):
        content = read_prices_js()
        key, product = next(iter(catalog_index(content).items()))
        self.state = update_coverage(content, {key: [(product, product["price"], product["name"], "https://example.com/a")]},
                                     {key[0]: {"urls": []}})
        self.brand = key[0]

    def change(self, fn):
        def replace(match):
            check = json.loads(match[1])
            fn(check)
            return "const DATA_CHECK_STATUS = " + json.dumps(check) + ";"
        return re.sub(r"^const DATA_CHECK_STATUS = (.*);\s*$", replace, self.state, flags=re.M)

    def test_both_endpoints_share_verified_digest_and_scope(self):
        expected = verify_snapshot(self.state)
        with patch("wsgi.Path.read_bytes", return_value=self.state.encode("utf-8")):
            client = app.test_client()
            coverage = client.get("/api/coverage").json
            ops = client.get("/api/operational-status").json
        self.assertEqual(coverage["sha256"], expected["sha256"])
        self.assertEqual(ops["snapshot_sha256"], expected["sha256"])
        self.assertEqual(expected["verified_products"], 1)
        self.assertGreater(expected["not_checked_products"], 0)

    def test_invalid_summary_identity_or_unverified_price_is_rejected(self):
        changes = [
            lambda data: data["brands"][self.brand].update(matched=999),
            lambda data: data["products"].pop(),
            lambda data: data["products"].append(data["products"][0]),
            lambda data: next(p for p in data["products"] if p["status"] != "verified").update(verified_price=20),
        ]
        for change in changes:
            with self.subTest(change=change):
                damaged = self.change(change)
                with self.assertRaises(ValueError):
                    verify_snapshot(damaged)
                with patch("wsgi.Path.read_bytes", return_value=damaged.encode("utf-8")):
                    self.assertEqual(app.test_client().get("/api/coverage").status_code, 503)
                    self.assertEqual(app.test_client().get("/api/operational-status").status_code, 503)


if __name__ == "__main__":
    unittest.main()
