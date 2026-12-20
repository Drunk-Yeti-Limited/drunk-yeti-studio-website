"""Audit all nine systems, browser modes, native files and search entries."""
import hashlib
import io
import json
from pathlib import Path
import struct
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / 'roms' / 'retro'
GAMES = json.loads((FOLDER / 'catalog.json').read_bytes())
PAGE = (FOLDER / 'index.html').read_text(encoding='utf-8')
SYSTEMS = {'z64','exe','sfc','md','gg','gba','sms','gb','gbc'}


def files():
    for game in GAMES:
        for ext, item in game['files'].items():
            yield game, ext, item, False
            if 'three' in item:
                yield game, ext, item['three'], True


class RetroCollection(unittest.TestCase):
    def test_native_releases(self):
        hashes = set()
        for game in GAMES:
            self.assertEqual(set(game['files']), SYSTEMS)
            self.assertEqual({k for k,v in game['files'].items() if 'three' in v}, {'exe','z64'})
        for game, ext, item, three in files():
            rom = (FOLDER / item['path']).read_bytes()
            self.assertEqual(len(rom), item['size'])
            self.assertEqual(hashlib.sha256(rom).hexdigest(), item['sha256'])
            self.assertIn('href="/roms/retro/' + item['path'] + '"', PAGE)
            self.assertIn('href="/roms/retro/' + item['image'] + '"', PAGE)
            img = (FOLDER / item['image']).read_bytes()
            self.assertEqual(img[:8], b'\x89PNG\r\n\x1a\n')
            self.assertEqual(hashlib.sha256(img).hexdigest(), item['imageSha256'])
            if ext == 'exe':
                with ZipFile(io.BytesIO(rom)) as z:
                    self.assertEqual(z.namelist(), [Path(item['rom']).name])
                    rom = z.read(z.namelist()[0])
                self.assertEqual(rom[:8],b'PS-X EXE')
                self.assertEqual(len(rom),int.from_bytes(rom[28:32],'little')+2048)
            elif ext == 'z64':
                self.assertEqual(rom[:4], b'\x80\x37\x12\x40')
                self.assertEqual(len(rom), 0x101000)
            elif ext == 'md':
                self.assertEqual(rom[256:260], b'SEGA')
                self.assertEqual(int.from_bytes(rom[398:400], 'big'),
                                 sum(n for n, in struct.iter_unpack('>H', rom[512:])) & 65535)
                # The three tabletop games keep the small suit symbols steady.
                scroll = struct.unpack_from('>392h', rom, 0x18000)
                if game['slug'] in {'house-of-wilds','schmuck-deluxe','hexfold'}:
                    self.assertEqual(set(scroll), {0})
                else:
                    self.assertLess(min(scroll), 0)
                    self.assertGreater(max(scroll), 0)
                    self.assertLessEqual(max(map(abs, scroll)), 3)
                attrs = struct.unpack_from('>316H', rom, 0x1f000)
                self.assertEqual({(v >> 13) & 3 for v in attrs}, {0, 1, 2, 3})
            elif ext == 'sfc':
                self.assertEqual(sum(rom) & 65535, int.from_bytes(rom[0x7fde:0x7fe0], 'little'))
                self.assertEqual(rom[0x7ffc:0x7ffe], b'\0\x80')
                self.assertTrue(any(rom[0x10001::2]))
            elif ext in ('sms','gg'):
                self.assertEqual(rom[0x7ff0:0x7ff8], b'TMR SEGA')
                self.assertEqual(rom[0x7fff],0x4e if ext=='sms' else 0x6e)
                self.assertEqual(sum(rom[:0x7ff0]+rom[0x8000:]) & 65535,int.from_bytes(rom[0x7ffa:0x7ffc],'little'))
            elif ext == 'gba':
                self.assertEqual((sum(rom[160:190])+25)&255,0)
            else:
                self.assertEqual(rom[0x143],0xc0 if ext=='gbc' else 0)
                self.assertEqual(len(rom), 32768 << rom[0x148])
                self.assertEqual((sum(rom[0x134:0x14e])+25)&255,0)
            self.assertEqual(hashlib.sha256(rom).hexdigest(),item['romSha256'])
            hashes.add(item['romSha256'])
        self.assertEqual(len(hashes),176)

    def test_play_links(self):
        self.assertEqual(PAGE.count('class="arc-game"'),16)
        self.assertEqual(PAGE.count('class="arc-buttons"'),176)
        for g,ext,f,three in files():
            suffix = '&amp;mode=arcade' if ext in ('z64','exe') and not three else ''
            url = f'/roms/retro/play/?game={g["slug"]}&amp;system={ext}{suffix}'
            self.assertEqual(PAGE.count(f'href="{url}"'),1)
            console = FOLDER / f['path'].split('/')[0]
            self.assertIn(f'href="{url}"',(console/'index.html').read_text(encoding='utf8'))
            self.assertTrue((FOLDER / 'play/data' / (g['slug']+'.json')).is_file())
        for name in ('index.html','player.css','player.js','cartridge.js','arcade.js','courses.wasm'):
            self.assertTrue((FOLDER / 'play' / name).is_file())

    def test_archives(self):
        all_files = {f['rom']:f['romSha256'] for _,_,f,_ in files()}
        for system in {'retro-collection'} | {s.split('/')[0] for s in all_files}:
            archive = FOLDER / f'drunk-yeti-{system}.zip'
            self.assertIn(archive.name, PAGE)
            expected={s:h for s,h in all_files.items() if system=='retro-collection' or s.startswith(system+'/')}
            with ZipFile(archive) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(set(n for n in z.namelist() if not n.endswith('.txt')), set(expected))
                self.assertEqual(z.read('play-guide.txt'), (FOLDER / 'play-guide.txt').read_bytes())
                for path, sha in expected.items():
                    self.assertEqual(hashlib.sha256(z.read(path)).hexdigest(), sha)
                    self.assertIn(f'{sha}  {path}', z.read('SHA256SUMS.txt').decode())

    def test_discovery(self):
        urls = {entry['url'] for entry in json.loads((ROOT / 'assets/site-search.json').read_bytes())}
        sitemap=(ROOT / 'sitemap.xml').read_text(encoding='utf8')
        self.assertIn('/roms/retro/', urls)
        self.assertIn('/roms/retro/</loc>',sitemap)
        self.assertEqual(len({g['slug'] for g in GAMES}),16)
        for g,ext,f,three in files():
            slug=g['slug']
            link='/roms/retro/#'+slug
            folder=f['path'].split('/')[0]
            self.assertIn(link,urls)
            self.assertIn(f'/roms/retro/{folder}/</loc>',sitemap)
            self.assertIn(f'/roms/retro/{folder}/?edition={ext}'+('-3d' if three else '')+'#'+slug,urls)
            self.assertIn(f'id="{slug}"',PAGE)
            self.assertIn(link,(ROOT / 'games' / slug / 'index.html').read_text(encoding='utf8'))

    def test_campaigns(self):
        hub = (FOLDER / '3d/index.html').read_text(encoding='utf8')
        self.assertEqual(hub.count('class="arc-buttons"'), 32)
        self.assertNotIn('mode=arcade', hub)
        self.assertIn('/roms/retro/3d/</loc>', (ROOT / 'sitemap.xml').read_text(encoding='utf8'))
        self.assertIn('/roms/retro/3d/', {e['url'] for e in json.loads((ROOT / 'assets/site-search.json').read_bytes())})
        self.assertEqual((FOLDER / 'play/courses.wasm').read_bytes()[:4], b'\0asm')
        with ZipFile(FOLDER / 'drunk-yeti-3d-campaigns.zip') as current, ZipFile(FOLDER / 'drunk-yeti-3d-original.zip') as old:
            self.assertEqual(len(current.namelist()), 34)
            self.assertEqual(set(current.namelist()), set(old.namelist()))
            for g, ext, f, three in files():
                if not three:
                    continue
                self.assertEqual(len(set(g['course']['levels'])), 8)
                self.assertIn(f['image'], hub)
                self.assertIn(f['path'], hub)
                for i in range(1,9):
                    self.assertIn(f'play/?game={g["slug"]}&amp;system={ext}&amp;stage={i}"', hub)
                self.assertEqual(hashlib.sha256(current.read(f['rom'])).hexdigest(), f['romSha256'])
                self.assertNotEqual(current.read(f['rom']), old.read(f['rom']))
