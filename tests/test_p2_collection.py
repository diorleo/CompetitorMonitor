"""Offline coverage evidence and structured price parsing tests."""
import sys
import json
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import update_prices as u

class CollectionQuality(unittest.TestCase):
    def test_per_sku_coverage_distinguishes_all_four_states(self):
        content=u.read_prices_js()
        catalog=u.catalog_index(content)
        brand=next(iter(catalog))[0]
        keys=[k for k in catalog if k[0]==brand]
        self.assertGreaterEqual(len(keys),3)
        a,b=keys[:2]
        observations={a:[(catalog[a],99.99,"source","https://example.com/p/a")],
                      b:[(catalog[b],100,"source"),(catalog[b],200,"source")]}
        report=u.build_check_status(content,observations,{brand:{}},{brand:[{"success":True},{"success":False}]})
        rows={(r["brand"],r["category"],r["name"]):r for r in report["products"]}
        self.assertEqual(len(rows),len(catalog))
        self.assertEqual(rows[a]["status"],"verified")
        self.assertEqual(rows[a]["sources"],["https://example.com/p/a"])
        self.assertEqual(rows[b]["status"],"conflict")
        self.assertEqual(rows[keys[2]]["status"],"unverified")
        self.assertIn("not_checked",{r["status"] for r in rows.values()})
        self.assertEqual(report["brands"][brand]["sources_attempted"],2)
        self.assertEqual(report["brands"][brand]["sources_succeeded"],1)
        changed=u.update_coverage(content,observations,{brand:{}})
        self.assertEqual(u.catalog_index(changed),catalog)

    def test_logitech_requires_us_detail_offer(self):
        def product(url,price,currency):
            return {"@type":"Product","name":"G Pro","url":url,
                    "offers":{"@type":"Offer","price":price,"priceCurrency":currency}}
        page="https://www.logitechg.com/en-us/products/driving.html"
        payload=[product("/en-us/products/driving/pro-wheel.html","999.99","USD"),
                 product("/en-us/products/driving.html",100,"USD"),
                 product("/en-us/products/driving/other.html",100,"EUR"),
                 product("/en-us/products/driving/bad.html",True,"USD")]
        html='<script type="application/ld+json">'+json.dumps(payload)+'</script>'
        result=u.parse_public_jsonld(html,page,"Logitech")
        self.assertEqual([r["price"] for r in result],[999.99])

if __name__=="__main__":
    unittest.main()
