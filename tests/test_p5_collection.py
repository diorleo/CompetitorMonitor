"""P5 exact Asetek SKU mappings and no ambiguous substitutions."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import update_prices as u


class MoreVerifiedSources(unittest.TestCase):
    def test_new_asetek_products_have_exact_sources(self):
        catalog = [{'brand': 'Asetek', 'cat': 'Wheel Base', 'name': 'Initium Boost Kit (8Nm)'},
                   {'brand': 'Asetek', 'cat': 'Bundle', 'name': 'La Prima Formula + Base'}]
        for p in catalog:
            matched = [key for key, target in u.PUBLIC_ALIASES.items() if key[0] == 'Asetek' and target == p['name']]
            self.assertEqual(len(matched), 1)
            brand, handle, title, variant = matched[0]
            self.assertIn('https://www.asetek.com/simsports/us/product/'+handle+'/', u.BRAND_CONFIGS[brand]['urls'])
            obs = {'handle': handle, 'source_title': title, 'variant_title': variant}
            self.assertEqual(u.match_public_product(title, catalog, brand, obs), p)
            self.assertIsNone(u.match_public_product(title+' Refurbished', catalog, brand, obs))

    def test_variants_are_not_replaced_by_button_box_or_clutch(self):
        catalog = [{'brand': 'Asetek', 'cat': 'Bundle', 'name': 'La Prima GT + Base'},
                   {'brand': 'Asetek', 'cat': 'Pedal', 'name': 'Initium Clutch Upgrade'}]
        for title, handle in [('La Prima™ GT Button Box + Initium Direct Drive Wheelbase US (Bundle)', 'la-prima-gt-button-box-initium-direct-drive-wheelbase-us-bundle'),
                              ('Initium Clutch Pedal Upgrade Kit', 'initium-clutch-pedal')]:
            self.assertIsNone(u.match_public_product(title,catalog,'Asetek',{'handle':handle,'source_title':title,'variant_title':''}))


if __name__ == '__main__':
    unittest.main()
