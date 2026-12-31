"""Protect customers from old editions, MPC soft errors and misdirected checkout links."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import card_games as site
import full_art_mpc as mpc


class FullArt(unittest.TestCase):
    def test_scope(self):
        decks = {deck['code']: deck for deck in site.FOUR_SUIT}
        self.assertEqual(len(decks), 55)
        self.assertEqual(len(set(p['id'] for p in mpc.EDITIONS.values())), len(mpc.EDITIONS))
        for code, item in mpc.EDITIONS.items():
            self.assertEqual(item['slug'], decks[code]['slug'])
            self.assertRegex(item['id'], r'^\d{12}$')
            self.assertRegex(item['url'], mpc.URL)
            self.assertTrue(item['name'].endswith(' - Full Art Playing Cards'))
            self.assertIn(decks[code]['shop'], (item['original'],item['url']))

    def test_listing(self):
        item = mpc.EDITIONS['DY53']
        page = f"""<h1 id="div_project_name">{item['name']}</h1>
          <span itemprop="identifier">{item['id']}</span><span itemprop="price">$18.65</span>
          <li>Number of cards: 54</li><div id="divAddToCart"></div>
          <a href="https://www.makeplayingcards.com/sell/drunkyetistudio">Drunk Yeti Studio</a>"""
        self.assertTrue(mpc.matches(page, item))
        for key in ('divAddToCart', item['name'], item['id'], 'drunkyetistudio', '18.65', '54'):
            self.assertFalse(mpc.matches(page.replace(key, 'other'), item), key)
        self.assertFalse(mpc.matches('Product unavailable', item))

    def test_promote_only_verified_decks(self):
        decks = deepcopy(site.FOUR_SUIT)
        for deck in decks:
            item = mpc.EDITIONS.get(deck['code'])
            if item:
                deck.update(shop=item['original'],style='Full-art preview')
        xero = next(d for d in decks if d['code']=='DY53')
        self.assertFalse(xero['shop'])
        before = deepcopy(decks)
        self.assertEqual(mpc.activate(decks, lambda _: False), 0)
        self.assertEqual(decks, before)
        self.assertEqual(mpc.activate(decks, lambda item: item['slug']==xero['slug']), 1)
        self.assertIn('Buy on MPC', site.detail(xero))
        self.assertNotIn('coming soon', site.detail(xero))
        self.assertEqual(xero['mpc_id'], mpc.EDITIONS['DY53']['id'])
        self.assertEqual(mpc.activate([xero],lambda _: self.fail('already live')), 0)
        xero.update(shop='manual',style='Full-art preview')
        self.assertEqual(mpc.activate([xero],lambda _: self.fail('manual change')), 0)
