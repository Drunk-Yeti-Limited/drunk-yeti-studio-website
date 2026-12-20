"""Check the public release and its connections after build-search-pages.py."""
import json
from pathlib import Path
import re
import unittest
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
MAKER = '/tools/retro-maker/'
GUIDE = MAKER + 'guide/'
STORE = 'https://drunkyeti.itch.io/drunk-yeti-retro-maker'


def read(path):
    file = ROOT / path.lstrip('/')
    return (file / 'index.html' if path.endswith('/') else file).read_text(encoding='utf8')


class RetroMakerTests(unittest.TestCase):
    def test_store_and_gallery(self):
        html = read(MAKER)
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)[1])
        self.assertEqual(schema['softwareVersion'], '2.2')
        for phrase in ('16 × 16', 'Nintendo 64 and PlayStation', 'profile editor', 'VDP tilemap DMA', 'Versions 2.0 and 2.1'):
            self.assertIn(phrase, html)
        self.assertEqual(schema['offers'], {'@type': 'Offer', 'price': '24.99', 'priceCurrency': 'USD', 'url': STORE})
        self.assertIn('href="' + STORE + '"', html)
        self.assertIn('$24.99 USD', html)
        self.assertEqual(len(set(schema['screenshot'])), 9)
        for image in schema['screenshot']:
            path = urlsplit(image).path
            self.assertIn('src="' + path + '"', html)
            self.assertTrue((ROOT / path.lstrip('/')).read_bytes().startswith(b'\x89PNG\r\n\x1a\n'))
        for suffix in ('z64', 'sfc', 'md', 'exe', 'gg', 'gba', 'sms', 'gb', 'gbc'):
            self.assertIn('>.' + suffix + '<', html)
        self.assertFalse(list((ROOT / MAKER.lstrip('/')).rglob('*.zip')))

    def test_discovery(self):
        pages = {entry['url']: entry for entry in json.loads(read('assets/site-search.json'))}
        sitemap = ElementTree.fromstring(read('sitemap.xml'))
        urls = [urlsplit(item.text).path for item in sitemap.findall('{*}url/{*}loc')]
        for path in (MAKER, GUIDE, '/explore/'):
            self.assertEqual(urls.count(path), 1)
            self.assertIn(path, pages)
        for term in ('scripting', 'OBJ', 'Mode 7', 'Game Boy', 'Master System'):
            self.assertIn(term, pages[MAKER]['terms'])
        for topic in ('scripting', 'models'):
            self.assertIn(GUIDE + '#' + topic, pages)
            self.assertIn('id="' + topic + '"', read(GUIDE))

    def test_main_navigation(self):
        for path in ('/', '/explore/', '/roms/', MAKER, GUIDE, '/tools/', '/search/', '/404.html'):
            with self.subTest(path=path):
                html = read(path)
                self.assertEqual(html.count('<header class="dy-head"'), 1)
                for destination in (MAKER, GUIDE, '/explore/', '/search/'):
                    self.assertIn('href="' + destination + '"', html[:html.index('</header>')])
