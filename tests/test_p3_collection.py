"""P3: exact reviewed identity, source provenance and USD offer guards."""
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import update_prices as u


def html(product):
    return '<script type="application/ld+json">' + json.dumps(product) + '</script>'


class P3Collection(unittest.TestCase):
    def test_exact_aliases_exist_and_are_unique_in_catalog(self):
        catalog = list(u.catalog_index(u.read_prices_js()).values())
        for (brand, handle, title, variant), name in u.PUBLIC_ALIASES.items():
            with self.subTest(brand=brand, handle=handle, variant=variant):
                targets = [p for p in catalog if p["brand"] == brand and p["name"] == name]
                self.assertEqual(len(targets), 1)
                evidence = {"handle":handle,"source_title":title,"variant_title":variant}
                self.assertEqual(u.match_public_product(title,catalog,brand,evidence), targets[0])

    def test_moza_pc_and_xbox_remain_distinct(self):
        catalog = [
            {"brand":"MOZA","cat":"Bundle","name":"R3 Racing Bundle for PC"},
            {"brand":"MOZA","cat":"Bundle","name":"R3 Racing Bundle for XBOX & PC"},
        ]
        pc = {"handle":"r3-racing-bundle-pc","source_title":"MOZA R3 Racing Wheel and Pedals for PC",
              "variant_title":"Default Title"}
        self.assertEqual(u.match_public_product(pc["source_title"],catalog,"MOZA",pc), catalog[0])
        self.assertIsNone(u.match_public_product(pc["source_title"],catalog,"MOZA",{**pc,"handle":"r3-racing-bundle-xbox"}))
        self.assertIsNone(u.match_public_product(pc["source_title"]+" (Refurbished)",catalog,"MOZA",pc))
        self.assertIsNone(u.match_public_product("MOZA R5 Pro Racing Simulator",catalog,"MOZA"))

    def test_pxn_base_not_bundle_or_ambiguous_pedal(self):
        catalog=[{"brand":"PXN","cat":"Wheel Base","name":"VD10 Base (10Nm)"},
                 {"brand":"PXN","cat":"Pedal","name":"Vector X Pedals"}]
        p={"handle":"pxn-vd10-wheel-base","source_title":"PXN VD10 Wheel Base","variant_title":"Default Title"}
        self.assertEqual(u.match_public_product(p["source_title"],catalog,"PXN",p),catalog[0])
        self.assertIsNone(u.match_public_product("PXN VD10 Wheel Base Bundle",catalog,"PXN",{**p,"source_title":"PXN VD10 Wheel Base Bundle"}))
        self.assertIsNone(u.match_public_product("PXN Vector X Pedals Clutch Pedal",catalog,"PXN"))

    def test_asetek_requires_us_new_single_usd_offer(self):
        url="https://www.asetek.com/simsports/us/product/initium-pedal-set/"
        prod={"@type":"Product","name":"Initium Pedal Set","url":url,
              "offers":{"@type":"Offer","price":"119.00","priceCurrency":"USD",
                        "availability":"https://schema.org/InStock"}}
        rows=u.parse_public_jsonld(html(prod),url,"Asetek")
        self.assertEqual([(r["price"],r["listing_url"]) for r in rows],[(119.0,url)])
        for change in ({"priceCurrency":"EUR"}, {"@type":"AggregateOffer"},
                       {"lowPrice":99,"highPrice":119},{"itemCondition":"https://schema.org/UsedCondition"},
                       {"availability":"https://schema.org/OutOfStock"}):
            with self.subTest(change=change):
                self.assertFalse(u.parse_public_jsonld(html({**prod,"offers":{**prod["offers"],**change}}),url,"Asetek"))
        self.assertFalse(u.parse_public_jsonld(html({**prod,"url":url.replace("/us/","/")}),url,"Asetek"))
        self.assertFalse(u.parse_public_jsonld(html({**prod,"url":url.replace("www.asetek.com","example.com")}),url,"Asetek"))

    def test_logitech_aggregate_range_not_single_quote(self):
        url="https://www.logitechg.com/en-us/shop/p/pro-racing-wheel"
        prod={"@type":"Product","name":"PRO RACING WHEEL","url":url,
              "offers":{"@type":"AggregateOffer","priceCurrency":"USD","lowPrice":799.99,"highPrice":1199.99,"offerCount":"1"}}
        self.assertFalse(u.parse_public_jsonld(html(prod),url,"Logitech"))

    def test_shopify_variant_evidence_url(self):
        batch=[{"title":"PXN VD10 Wheel Base","handle":"pxn-vd10-wheel-base",
                "variants":[{"id":123,"title":"Default Title","price":"369.00","available":True}]}]
        rows=u.parse_public_variants(batch,"https://us.e-pxn.com/collections/all","PXN")
        self.assertEqual(rows[0]["listing_url"],"https://us.e-pxn.com/products/pxn-vd10-wheel-base?variant=123")
        batch[0]["handle"]="../evil"
        self.assertIsNone(u.parse_public_variants(batch,"https://us.e-pxn.com/collections/all","PXN")[0]["listing_url"])

    def test_source_failure_and_candidate_diagnostics(self):
        content=u.read_prices_js()
        brands={"Asetek":u.BRAND_CONFIGS["Asetek"],"Thrustmaster":u.BRAND_CONFIGS["Thrustmaster"]}
        results={"Asetek":[{"success":True,"products":[{},{}]},{"success":False,"error":"HTTP Error 403: Forbidden"}]}
        audit=u.build_check_status(content,{},brands,results)
        self.assertEqual(audit["brands"]["Asetek"]["candidates"],2)
        self.assertEqual(audit["brands"]["Asetek"]["source_failures"],["HTTP 403"])
        self.assertFalse(audit["brands"]["Thrustmaster"]["source_configured"])

if __name__=="__main__":
    unittest.main()
