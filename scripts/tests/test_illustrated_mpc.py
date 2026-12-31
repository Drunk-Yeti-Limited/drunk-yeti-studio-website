"""Exercise shop-link promotion without contacting the print vendor."""
from copy import deepcopy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import card_games as shop
import illustrated_mpc as mpc


class IllustratedRelease(unittest.TestCase):
    def test_catalog_scope(self):
        self.assertEqual(set(mpc.EDITION), {g['slug'] for g in shop.GAMES})
        self.assertEqual(len({d['id'] for d in mpc.EDITION.values()}), 29)
        for game in shop.GAMES:
            d = mpc.EDITION[game['slug']]
            self.assertRegex(d['id'], r'^\d{12}$')
            self.assertTrue(mpc.PRODUCT_URL.fullmatch(d['url']))
            self.assertEqual(d['total'], {'18.65': 55, '22.55': 57, '27.70': 75, '37.80': 126}[d['usd']])
            if mpc.is_live(game):
                self.assertEqual(game['count'], d['total'])
            else:
                self.assertEqual(game['shop'], d['original'])
                self.assertEqual(d['total'], game['count'] + len(shop.INSERTS[game['slug']]['sides']) // 2)

    def test_single_rule_card_games(self):
        short = [g for g in shop.GAMES if g['count'] == 55]
        self.assertEqual(len(short), 9)
        for g in short:
            self.assertTrue(mpc.is_live(g))
            self.assertEqual(len(shop.INSERTS[g['slug']]['sides']), 2)
            html = shop.detail(g)
            self.assertIn('one double-sided rules card', html)
            self.assertIn('Read both sides', html)
            self.assertIn(g['shop'], html)
            if g['players'] == '2':
                self.assertEqual(shop.players(g), ['2'])
        self.assertEqual(0, mpc.activate(deepcopy(short), lambda _: self.fail('unexpected price check')))

    def test_soft_404_wrong_product_and_price(self):
        item = mpc.EDITION['bottle-the-forecast']
        page = '''<h1 id="div_project_name">Bottle the Forecast - Illustrated Edition</h1>
        <li><b>Number of cards:</b> 57</li>
        <span itemprop="identifier">162612168155</span>
        <span itemprop="price">$22.55</span><div id="divAddToCart"></div>'''
        self.assertTrue(mpc.matches(page, item))
        self.assertFalse(mpc.matches('<h1>404 Page not found</h1>', item))
        for field in ('162612168155', ' 57', '$22.55', 'Illustrated Edition', 'divAddToCart'):
            self.assertFalse(mpc.matches(page.replace(field, 'unavailable'), item))

    def test_only_confirmed_link_changes_once(self):
        catalog = deepcopy(shop.CATALOG)
        for g in catalog:
            if mpc.EDITION.get(g['slug'], {}).get('original'):
                g['shop'] = mpc.EDITION[g['slug']]['original']
                g['count'] = mpc.EDITION[g['slug']]['total'] - len(shop.INSERTS[g['slug']]['sides']) // 2
        target = next(g for g in catalog if g['slug'] == 'bottle-the-forecast')
        expected = deepcopy([g for g in catalog if g != target])
        self.assertIn('MPC still sells the original edition', shop.detail(target))
        self.assertEqual(1, mpc.activate(catalog, lambda r: r['id'] == '162612168155'))
        self.assertEqual(expected, [g for g in catalog if g != target])
        self.assertEqual(57, target['count'])
        self.assertIn(mpc.EDITION['bottle-the-forecast']['url'], shop.detail(target))
        self.assertIn('includes 3 double-sided rules cards', shop.detail(target))
        self.assertNotIn('original edition', shop.detail(target))
        self.assertEqual(0, mpc.activate(catalog, lambda r: r['id'] == '162612168155'))
        self.assertEqual(0, mpc.activate(catalog, lambda r: False))
        self.assertTrue(mpc.is_live(target))
