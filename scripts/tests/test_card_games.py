"""Run after scripts/build-search-pages.py."""
import csv
import json
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
import card_games as cg


class Document(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = []
        self.links = []
        self.images = []
        self.h1 = 0
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'h1':
            self.h1 += 1
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a':
            self.links.append(attrs.get('href'))
        if tag == 'img':
            self.images.append(attrs['src'])


class CardPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = {r['url'] for r in json.loads((ROOT/'assets/site-search.json').read_text())}
        cls.sitemap = {r.text for r in ET.parse(ROOT/'sitemap.xml').findall('.//{*}loc')}

    def page(self, path):
        return (ROOT / path[1:] / 'index.html').read_text()

    def test_urls(self):
        cg.validate()
        for path in [cg.PATH, cg.ARENA, cg.RIFT, *cg.BY_URL]:
            with self.subTest(path=path):
                self.assertIn(path, self.index)
                self.assertIn(cg.SITE + path, self.sitemap)
                text = self.page(path)
                self.assertIn('rel="canonical" href="' + cg.SITE + path + '"', text)
                self.assertNotRegex(text, r'drive\.google|/dashboard|sell_my_designs|/mythangs/|/draft-edit|dn_temporary')
                doc = Document(text)
                self.assertEqual(doc.h1, 1)
                self.assertEqual(len(set(doc.ids)), len(doc.ids))
                for image in doc.images:
                    self.assertTrue((ROOT / image[1:]).is_file(),image)
                for href in doc.links:
                    page, _, anchor = href.partition('#')
                    if anchor and (not page or page.startswith('/')):
                        self.assertIn(anchor,Document(self.page(page or path)).ids)
        self.assertIn(cg.PATH,self.page('/'))
        self.assertIn(cg.ARENA,self.page('/tabletop/'))

    def test_listings_and_rulebooks(self):
        catalog = Document(self.page(cg.PATH))
        for url,item in cg.BY_URL.items():
            self.assertIn(url,catalog.links)
            page = Document(self.page(url))
            self.assertEqual([link for link in page.links if link.startswith(cg.MERCHANT)],[item['shop']] if item['shop'] else [])
            if 'suits' in item:
                self.assertEqual(item['count'], 13*item['suits'] + item.get('jokers',0))
            else:
                self.assertIn(url+'rules.pdf',page.links)
        self.assertNotIn('3',cg.players(cg.BY_URL[cg.MATCH]))

    def test_playing_deck_inventory(self):
        self.assertEqual(len(cg.MULTI_SUIT), 24)
        self.assertEqual(len(cg.FOUR_SUIT), 55)
        self.assertEqual(len({d['mpc_id'] for d in cg.FOUR_SUIT}), len(cg.FOUR_SUIT))
        self.assertEqual({d['suits'] for d in cg.DECKS}, set(range(4, 11)))
        catalog = self.page(cg.PATH)
        self.assertIn('href="#four-suit"', catalog)
        self.assertIn('value="4">4</option>', catalog)
        self.assertEqual(catalog.count('data-suits="4"'), len(cg.FOUR_SUIT))
        for deck in cg.FOUR_SUIT:
            with self.subTest(deck=deck['slug']):
                self.assertEqual((deck['count'],deck['jokers']), (54,2))
                html = self.page(cg.url(deck))
                self.assertEqual(len(cg.pictures(deck)), 6)
                self.assertIn('Inside the deck', html)
                if deck['style'] == 'Full-art preview':
                    self.assertIn('coming soon', html)
                    self.assertNotIn('Buy on MPC', html)
                    if deck['shop']:
                        self.assertIn('Original edition on MPC', html)
                        self.assertTrue(deck['shop'].endswith('-four-suit-playing-cards.html'))
                    else:
                        self.assertEqual(deck['code'], 'DY53')
                else:
                    self.assertIn('Buy on MPC', html)
                    self.assertIn('full-art-playing-cards',deck['shop'])
                doc = Document(self.page(cg.url(deck)))
                for image in cg.pictures(deck):
                    self.assertIn(image, doc.images)
                self.assertIn(cg.PATH+'#four-suit', doc.links)
                picks = [cg.BY_URL[href] for href in doc.links if href in cg.BY_URL]
                self.assertEqual(len(picks), 3)
                self.assertTrue(all(g.get('standard') for g in picks))

    def test_gallery(self):
        gallery = Document(self.page(cg.ARENA))
        for asset in ('cards.js', 'cards.css'):
            self.assertIn(cg.PATH + asset + '?v=', self.page(cg.ARENA))
        shops = [u for u in gallery.links if 'qpmarketnetwork.com' in u]
        self.assertEqual(len(set(shops)), 5)
        self.assertEqual(shops, [p['shop'] for p in cg.PRODUCTS])
        for p in cg.PRODUCTS:
            self.assertEqual(p['shop'], 'https://drunkyetistudio.qpmarketnetwork.com/product/ar3na-three-lanes-' + p['slug'] + '/')
            self.assertIn(p['slug'], gallery.ids)
            self.assertIn(cg.ARENA+'#'+p['slug'],self.index)
        for name in ('rules.pdf','court.pdf','checklist.csv'):
            self.assertIn(cg.ARENA+name, gallery.links)
            self.assertTrue((ROOT / cg.ARENA[1:] / name).is_file())
        self.assertNotIn('Preview only', self.page(cg.ARENA))
        with (ROOT / cg.ARENA[1:] / 'checklist.csv').open() as file:
            rows = list(csv.DictReader(file))
        self.assertEqual([c['id'] for c in cg.CARDS],[c['ID'] for c in rows])
        self.assertEqual(len(rows),50)
        for c in cg.CARDS:
            self.assertIn(c['id'],gallery.ids)
            self.assertIn(cg.ARENA+'#'+c['id'],self.index)
        for s in ['Signal','Foundry']:
            self.assertEqual(sum(c['starters'].get(s,0) for c in cg.CARDS),60)
        for s,count in [('Series 01',50),('Fast Break',25),('Trap Line',25)]:
            slots = [c['boosters'][s] for c in cg.CARDS if s in c['boosters']]
            self.assertEqual(len(slots),count)
            self.assertEqual(set(slots),set(range(1,9)))
        old = Document(self.page('/tabletop/'))
        self.assertEqual(len([i for i in old.ids if i.startswith('YC-')]),60)
        self.assertEqual(len([i for i in old.ids if i.startswith('product-')]),17)
