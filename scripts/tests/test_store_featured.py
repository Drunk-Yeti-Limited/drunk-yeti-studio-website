"""Guard visible store inventories, Steam DLC grouping and published press credits."""
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
CATALOG = json.loads((ROOT/'assets/catalog.json').read_text())

class Links(HTMLParser):
    def __init__(self, source):
        super().__init__(); self.links = []; self.feed(source)
    def handle_starttag(self, tag, attrs):
        if tag == 'a' and (url := dict(attrs).get('href')):
            self.links.append(url)

class StoreFeatured(unittest.TestCase):
    def test_platform_cards(self):
        home = (ROOT/'index.html').read_text()
        for store, section, page, minimum in (
            ('Microsoft Store', 'windows-games', 'windows', 24),
            ('Google Play', 'android-games', 'android', 11),
        ):
            cards = [c for c in CATALOG if c.get('storefront') == store]
            self.assertGreaterEqual(len(cards), minimum)
            chunk = home.split(f'id="{section}"', 1)[1].split('</section>',1)[0]
            self.assertEqual(chunk.count('<article'), len(cards))
            homepage_links = Links(chunk).links
            collection_links = Links((ROOT/page/'index.html').read_text()).links
            for card in cards:
                self.assertIn(card['url'], homepage_links)
                self.assertIn(card['url'], collection_links)
    def test_december_26_windows_products_retained(self):
        windows_ids = {urlsplit(c['url']).path.rsplit('/', 1)[-1].lower()
                       for c in CATALOG if c.get('storefront') == 'Microsoft Store'}
        for product_id in ('9plgt34ckpvt', '9mwrlwpfcsj7', '9pcphvl2v2xn', '9ns0z1qhhqfz', '9nqb0nqnqtjz', '9mzrl42qpk4l', '9n0zx4mrrrxr', '9nbzmxc7mjrl'):
            self.assertIn(product_id, windows_ids)
    def test_dlc_is_grouped_and_labeled(self):
        steam = (ROOT/'steam/index.html').read_text()
        game_grid, add_ons = steam.split('id="steam-addons"',1)
        dlc, music = add_ons.split('id="steam-soundtracks"',1)
        cards = [c for c in CATALOG if c.get('productType') == 'dlc']
        self.assertGreaterEqual(len(cards),16)
        for card in cards:
            self.assertNotIn(card['url'], Links(game_grid).links)
            self.assertIn(card['url'], Links(dlc).links)
            self.assertNotIn(card['url'], Links(music).links)
        self.assertIn('Released add-ons',dlc); self.assertIn('Coming soon',dlc)
        ar3na = dlc.split('https://store.steampowered.com/app/2440590/\">AR3NA</a></h3>', 1)[1]
        released, upcoming = ar3na.split('<h4>Coming soon</h4>', 1)
        for app_id in ('5891010', '5891020', '5891000', '5890990'):
            url = f'https://store.steampowered.com/app/{app_id}/'
            self.assertIn(url, Links(released).links)
            self.assertNotIn(url, Links(upcoming).links)
            self.assertEqual(next(c for c in cards if c['url'] == url)['releaseStatus'], 'Released')
        self.assertIn('https://store.steampowered.com/app/2715150/', Links(upcoming).links)
        for app_id in ('2381810', '2435520', '2440590'):
            self.assertIn(f'https://store.steampowered.com/app/{app_id}/', Links(dlc).links)
    def test_press_and_magazine_preserved(self):
        press = Links((ROOT/'press/index.html').read_text()).links
        self.assertEqual(press.count('https://pemo.jp/dev-now-mochikomi-mail-14/'),1)
        self.assertEqual(press.count('https://steamturkey.com/forage-ahead-android-25-ada/'),1)
        self.assertIn('/magazines/', Links((ROOT/'worlds/index.html').read_text()).links)

    def test_historical_routes_and_homepage(self):
        home=(ROOT/'index.html').read_text()
        self.assertIn('id="xero-steam-release"',home)
        self.assertIn('<a href="/games/">Games</a>',home)
        self.assertEqual(home.count('GAME DEVELOPMENT  /  VERSION 2.2'),1)
        featured=home.split('id="featured"',1)[1].split('</section>',1)[0]
        for slug in ('snowlight','ar3na','klay-karts','avalanca'):
            self.assertIn('/games/'+slug+'/',featured)
        self.assertIn('/roms/play-nes/terms.txt',Links((ROOT/'roms/index.html').read_text()).links)
        sitemap=(ROOT/'sitemap.xml').read_text()
        index=json.loads((ROOT/'assets/site-search.json').read_text())
        for route in ('/magazines/','/magazines/issue-01/','/roblox/'):
            self.assertIn('https://www.drunkyetistudio.com'+route,sitemap)
            self.assertTrue(any(row['url']==route for row in index))
