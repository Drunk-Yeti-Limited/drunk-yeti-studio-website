"""Editorial kit links, credit, SEO and package contents survive regeneration."""
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from zipfile import ZipFile
from urllib.parse import urlsplit
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
import press_kit

class Page(HTMLParser):
    def __init__(self,text):
        super().__init__();self.links=[];self.canonical=None;self.images=[];self.title=False
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='a':self.links.append(d.get('href',''))
        elif tag=='img':self.images.append(d)
        elif tag=='link' and d.get('rel')=='canonical':self.canonical=d['href']
        elif tag=='title':self.title=True

class PressKitTests(unittest.TestCase):
    def test_routes_permission_and_assets(self):
        for route in (press_kit.PATH,press_kit.ARI):
            full=(ROOT/route.strip('/')/'index.html').read_text();page=Page(full)
            self.assertEqual(page.canonical,'https://www.drunkyetistudio.com'+route)
            self.assertIn('No advance permission is needed',full)
            self.assertIn('credit Drunk Yeti Studio',full)
            self.assertIn('lawful editorial use or fair use',full)
            self.assertIn('https://schema.org',full)
            self.assertTrue(page.title)
            for img in page.images:
                self.assertTrue((ROOT/img['src'].split('?')[0].strip('/')).is_file(),img)
            for link in page.links:
                if not link or link.startswith(('#','mailto:')) or urlsplit(link).scheme:continue
                target=(ROOT/link.strip('/')) if link.startswith('/') else ROOT/route.strip('/')/link
                if target.is_dir():target=target/'index.html'
                self.assertTrue(target.is_file(),link)
    def test_zip_integrity_and_rights(self):
        brand=ROOT/'press-kit/drunk-yeti-studio-brand-kit.zip'
        ari=ROOT/'press-kit/a-rockets-intensity/a-rockets-intensity-game-kit.zip'
        for file, assets in [(brand,press_kit.BRAND),(ari,press_kit.ARI_MEDIA)]:
            with ZipFile(file) as archive:
                self.assertIsNone(archive.testzip())
                self.assertIn('No advance permission is needed',archive.read('EDITORIAL-USE.txt').decode())
                for _,path,_ in assets:
                    self.assertEqual(archive.read(Path(path).name),(ROOT/path.lstrip('/')).read_bytes())
    def test_discoverability_and_existing_coverage(self):
        page=Page((ROOT/'press/index.html').read_text())
        for link in (press_kit.PATH,press_kit.ARI,'https://steamturkey.com/forage-ahead-android-25-ada/','https://pemo.jp/dev-now-mochikomi-mail-14/'):
            self.assertIn(link,page.links)
        self.assertIn(press_kit.ARI, Page((ROOT/'games/rockets-intensity/index.html').read_text()).links)
        sitemap=(ROOT/'sitemap.xml').read_text();search=json.loads((ROOT/'assets/site-search.json').read_text())
        for route in (press_kit.PATH,press_kit.ARI):
            self.assertEqual(sitemap.count('<loc>https://www.drunkyetistudio.com'+route+'</loc>'),1)
            self.assertTrue(any(item['url']==route for item in search))
        self.assertIn(press_kit.ARTIST,Page((ROOT/press_kit.ARI.strip('/')/'index.html').read_text()).links)
