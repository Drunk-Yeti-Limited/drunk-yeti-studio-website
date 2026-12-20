"""Keep the original browser URL playable and connect it to the cartridge."""
import json
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT=Path(__file__).resolve().parents[2]
PATH='/roms/retro/flipper-riot/'
GAME=ROOT/PATH.strip('/')

class FlipperBrowser(unittest.TestCase):
    def test_web_release(self):
        page=(GAME/'index.html').read_text('utf8')
        self.assertIn('data-game="flipper"',page)
        self.assertIn(PATH+'play.js',page)
        self.assertIn('Arena Workshop',page)
        self.assertNotIn('noindex',page)
        self.assertNotIn('href="'+PATH+'flipper.md',page)
        self.assertNotIn(' download>',page)
        self.assertEqual(12,page.count('<option value='))
        self.assertFalse(list(GAME.glob('*.md')))
        release=ROOT/'roms/retro/full/flipper-riot'
        self.assertIn('href="/roms/retro/full/flipper-riot/"',page)
        genesis=(release/'index.html').read_text('utf8')
        self.assertIn(PATH+'play.js',genesis)
        self.assertEqual(12,genesis.count('<option value='))
        self.assertEqual((release/'flipper.wasm').read_bytes(),(GAME/'flipper.wasm').read_bytes())
        self.assertIn('Team Player',genesis)
        self.assertIn('href="/roms/retro/full/flipper-riot/flipper.md" download',genesis)
        data=(release/'flipper.md').read_bytes()
        self.assertEqual(data[0x120:0x150].strip(),b'FLIPPER RIOT')
        self.assertIn('data-local="1"><a href="/roms/retro/full/flipper-riot/"',(release.parent/'index.html').read_text('utf8'))
        self.assertEqual((GAME/'flipper.wasm').read_bytes()[:8],b'\0asm\x01\0\0\0')
        self.assertIn('seatInput',(GAME/'play.js').read_text('utf8'))
        for name in ['multiplayer','circuit','custom']:
            self.assertIn(PATH+name+'.png',page)
            self.assertEqual((GAME/(name+'.png')).read_bytes()[:8],b'\x89PNG\r\n\x1a\n')
    def test_discovery(self):
        search=json.loads((ROOT/'assets/site-search.json').read_bytes())
        self.assertEqual(sum(r['url']==PATH for r in search),1)
        urls={x.text for x in ElementTree.parse(ROOT/'sitemap.xml').findall('./{*}url/{*}loc')}
        self.assertIn('https://www.drunkyetistudio.com'+PATH,urls)
        for route in ['roms','roms/retro','roms/retro/brands','explore']:
            self.assertIn('href="'+PATH+'"',(ROOT/route/'index.html').read_text('utf8'))
