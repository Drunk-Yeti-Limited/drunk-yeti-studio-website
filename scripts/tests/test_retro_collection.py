"""Check release integrity, downloads and discovery across the studio site."""
import hashlib
import json
from pathlib import Path
import struct
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / 'roms' / 'retro'
GAMES = json.loads((FOLDER / 'catalog.json').read_bytes())
PAGE = (FOLDER / 'index.html').read_text(encoding='utf-8')


class RetroCollection(unittest.TestCase):
    def test_native_releases(self):
        hashes = set()
        for game in GAMES:
            self.assertEqual(set(game['files']), {'z64', 'sfc', 'md'})
            for ext, item in game['files'].items():
                rom = (FOLDER / item['path']).read_bytes()
                self.assertEqual(len(rom), item['size'])
                self.assertEqual(hashlib.sha256(rom).hexdigest(), item['sha256'])
                hashes.add(item['sha256'])
                self.assertIn('href="/roms/retro/' + item['path'] + '"', PAGE)
                self.assertIn('href="/roms/retro/' + item['image'] + '"', PAGE)
                self.assertEqual((FOLDER / item['image']).read_bytes()[:4], b'\x89PNG')
                if ext == 'z64':
                    self.assertEqual(rom[:4], b'\x80\x37\x12\x40')
                    self.assertEqual(len(rom), 0x101000)
                elif ext == 'md':
                    self.assertEqual(rom[256:260], b'SEGA')
                    self.assertEqual(int.from_bytes(rom[398:400], 'big'),
                                     sum(n for n, in struct.iter_unpack('>H', rom[512:])) & 65535)
                else:
                    self.assertEqual(sum(rom) & 65535, int.from_bytes(rom[0x7fde:0x7fe0], 'little'))
                    self.assertEqual(rom[0x7ffc:0x7ffe], b'\0\x80')
        self.assertEqual(len(hashes), 48)

    def test_play_links(self):
        self.assertEqual(PAGE.count('class="port-plays"'), 16)
        for game in GAMES:
            for ext in game['files']:
                url = f'/roms/retro/play/?game={game["slug"]}&amp;system={ext}'
                self.assertEqual(PAGE.count(f'href="{url}"'), 1)
        for name in ('index.html', 'player.css', 'player.js', 'cartridge.js'):
            self.assertTrue((FOLDER / 'play' / name).is_file())

    def test_archives(self):
        for system in ('retro-collection', 'n64', 'snes', 'genesis'):
            archive = FOLDER / f'drunk-yeti-{system}.zip'
            self.assertIn(archive.name, PAGE)
            files = {f['path']: f['sha256'] for g in GAMES for f in g['files'].values()
                     if system == 'retro-collection' or f['path'].startswith(system + '/')}
            with ZipFile(archive) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(set(n for n in z.namelist() if not n.endswith('.txt')), set(files))
                self.assertEqual(z.read('play-guide.txt'), (FOLDER / 'play-guide.txt').read_bytes())
                for path, sha in files.items():
                    self.assertEqual(hashlib.sha256(z.read(path)).hexdigest(), sha)
                    self.assertIn(f'{sha}  {path}', z.read('SHA256SUMS.txt').decode())

    def test_discovery(self):
        urls = {entry['url'] for entry in json.loads((ROOT / 'assets/site-search.json').read_bytes())}
        self.assertIn('/roms/retro/', urls)
        self.assertIn('/roms/retro/</loc>', (ROOT / 'sitemap.xml').read_text(encoding='utf8'))
        self.assertEqual(len({g['slug'] for g in GAMES}), 16)
        for game in GAMES:
            slug = game['slug']
            link = '/roms/retro/#' + slug
            self.assertIn(link, urls)
            self.assertIn(f'id="{slug}"', PAGE)
            self.assertIn(link, (ROOT / 'games' / slug / 'index.html').read_text(encoding='utf8'))
