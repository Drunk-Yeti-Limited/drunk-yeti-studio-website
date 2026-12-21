import json
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
import toys


class ToyPages(unittest.TestCase):
    def test_public_navigation_and_search(self):
        toys.validate()
        urls = {loc.text for loc in ET.parse(ROOT/'sitemap.xml').findall('.//{*}loc')}
        index = {row['url']: row for row in json.loads((ROOT/'assets/site-search.json').read_text())}
        for path in [toys.PATH, *toys.BY_URL]:
            self.assertIn(toys.SITE + path, urls)
            self.assertIn(path, index)
            body = (ROOT/path[1:]/'index.html').read_text()
            self.assertEqual(body.count('<h1>'), 1)
            self.assertIn('href="/tabletop/board-games/"', body)
            self.assertIn('href="/tabletop/#card-games"', body)
            self.assertNotIn('/mythangs/', body)
            if item := toys.BY_URL.get(path):
                if item.get("availability") == "preview":
                    self.assertNotIn(item['shop'], body)
                    self.assertNotIn("Buy on ", body)
                    self.assertIn("Preview only", body)
                else:
                    self.assertIn(item['shop'], body)
                    self.assertIn("Buy on ", body)
                self.assertIn(item['name'], index[path]['title'])
        first = next(iter(toys.BY_URL))
        for page in ['index.html', 'tabletop/index.html']:
            self.assertIn('href="' + first + '"', (ROOT/page).read_text())

    def test_category_grows(self):
        item = toys.ITEMS[0]
        with patch.object(toys, 'BY_URL', {'/one/': item, '/two/': item}):
            self.assertIn('id="dy-query"', toys.collection())
            self.assertEqual(toys.collection().count('class="dy-entry"'), 2)

    def test_no_dashboard_or_unreleased_files(self):
        for key, value in [('shop', 'https://thangs.com/mythangs/file/1'), ('art', 'model.stl')]:
            with patch.dict(toys.ITEMS[0], {key: value}), self.assertRaises(ValueError):
                toys.validate()
