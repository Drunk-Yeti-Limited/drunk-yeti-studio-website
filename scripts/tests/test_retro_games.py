"""Ensure the public ROMs remain playable, discoverable and correctly paired."""
from pathlib import Path
import json
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
ROMS = ROOT / 'roms'


class RetroGames(unittest.TestCase):
    def test_release_files(self):
        page = (ROMS / 'index.html').read_text(encoding='utf-8')
        player = ROMS / 'play'
        export = json.loads((player / 'gbstudio.json').read_bytes())
        self.assertIn('/roms/play/' + export['rom'], page)
        gb = (player / export['rom']).read_bytes()
        self.assertEqual(len(gb), 32768 << gb[0x148])
        self.assertEqual((-sum(gb[0x134:0x14d]) - 25) & 255, gb[0x14d])
        self.assertEqual((player / 'js/binjgb.wasm').read_bytes()[:4], b'\0asm')
        self.assertIn('/roms/ar3na-circuit.nes', page)
        nes = (ROMS / 'ar3na-circuit.nes').read_bytes()
        self.assertEqual(nes[:4], b'NES\x1a')
        self.assertEqual(len(nes), 16 + nes[4] * 16384 + nes[5] * 8192)

    def test_browser_players(self):
        page = (ROMS / 'index.html').read_text(encoding='utf-8')
        for slug, folder in [('game-boy', 'play'), ('nes', 'play-nes')]:
            player_url = f'/roms/{folder}/'
            article = page.split(f'<article id="{slug}"', 1)[1].split('</article>', 1)[0]
            self.assertIn(f'class="rom-play" href="{player_url}"', article)
            self.assertTrue((ROMS / folder / 'index.html').is_file())
            for section in ('play', 'games/ar3na'):
                self.assertIn(player_url, (ROOT / section / 'index.html').read_text(encoding='utf-8'))
        nes = ROMS / 'play-nes'
        self.assertIn('/roms/ar3na-circuit.nes', (nes / 'player.js').read_text(encoding='utf-8'))
        for asset in ('player.js', 'player.css', 'vendor/jsnes.min.js'):
            self.assertIn(asset, (nes / 'index.html').read_text(encoding='utf-8'))
            self.assertTrue((nes / asset).is_file())
        self.assertTrue((nes / 'vendor/jsnes-LICENSE.txt').is_file())

    def test_library_links(self):
        for path in ('', 'games', 'games/ar3na', 'play'):
            self.assertIn('href="/roms/"', (ROOT / path / 'index.html').read_text(encoding='utf-8'))
        records = json.loads((ROOT / 'assets/site-search.json').read_bytes())
        urls = {row['url'] for row in records}
        self.assertTrue({'/roms/', '/roms/#game-boy', '/roms/#nes'} <= urls)
        entries = [u for u in ET.parse(ROOT / 'sitemap.xml').getroot()
                   if u.findtext('{*}loc').endswith('/roms/')]
        self.assertEqual(len(entries), 1)
        videos = {v.text.split('/')[-1] for v in entries[0].findall('.//{*}content_loc')}
        self.assertEqual(videos, {'gb.mp4', 'nes.mp4'})
        players = {v.text.split('/')[-1] for v in entries[0].findall('.//{*}player_loc')}
        page = (ROMS / 'index.html').read_text(encoding='utf-8')
        self.assertEqual(len(players), 2)
        for slug, clip in [('game-boy', 'pyYPECueySo'), ('nes', 'OR6W_J-M6iI')]:
            self.assertIn(clip, players)
            article = page.split(f'<article id="{slug}"', 1)[1].split('</article>', 1)[0]
            self.assertIn('https://youtu.be/' + clip, article)
        for video in videos:
            self.assertEqual((ROMS / 'media' / video).read_bytes()[4:8], b'ftyp')
            for i in range(1, 5):
                shot = ROMS / 'media' / f'{Path(video).stem}-{i}.png'
                self.assertEqual(shot.read_bytes()[:4], b'\x89PNG')
