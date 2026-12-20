"""Check every source-based cartridge, its browser player and its entry points."""
import hashlib
import json
import runpy
import struct
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
MODULE = runpy.run_path(str(ROOT / "scripts/genesis_games.py"))
BASE = MODULE["URL"]


def page(path):
    return (ROOT / path.strip("/") / "index.html").read_text(encoding="utf-8")


class GenesisOriginals(unittest.TestCase):
    def test_download_pack(self):
        name = 'drunk-yeti-genesis-originals.zip'
        self.assertIn(f'href="{BASE}{name}" download', page(BASE))
        base = ROOT / BASE.strip('/')
        with zipfile.ZipFile(base / name) as pack:
            self.assertEqual(len(pack.namelist()), len(MODULE['GAMES']) + 2)
            checksums = pack.read('SHA256SUMS.txt').decode().splitlines()
            guide = pack.read('Play guide.txt').decode()
            for key, slug, name, *_ in MODULE['GAMES']:
                data = pack.read(slug + '.md')
                self.assertEqual(data, (base / slug / (key + '.md')).read_bytes())
                self.assertIn(hashlib.sha256(data).hexdigest() + '  ' + slug + '.md', checksums)
                self.assertIn(BASE + slug + '/', guide)

    def test_catalog(self):
        listing = page(BASE)
        brands = page("/roms/retro/brands/")
        search = {entry["url"] for entry in json.loads((ROOT / "assets/site-search.json").read_bytes())}
        routes = {node.text for node in ElementTree.parse(ROOT / "sitemap.xml").findall("./{*}url/{*}loc")}
        self.assertIn(BASE, page("/roms/"))
        self.assertIn(BASE, search)
        self.assertIn("https://www.drunkyetistudio.com" + BASE, routes)
        self.assertGreaterEqual(len(MODULE["GAMES"]), 7)
        hashes = set()
        for key, slug, title, *_, images in MODULE["GAMES"]:
            with self.subTest(game=title):
                path = BASE + slug + "/"
                self.assertIn(path, search)
                self.assertIn("https://www.drunkyetistudio.com" + path, routes)
                for source in (listing, brands):
                    self.assertIn(f'href="{path}"', source)
                doc = page(path)
                self.assertIn(f'data-game="{key}"', doc)
                folder = ROOT / path.strip("/")
                self.assertEqual((folder / (key + ".wasm")).read_bytes()[:8], b"\x00asm\x01\x00\x00\x00")
                rom = (folder / (key + ".md")).read_bytes()
                self.assertEqual(rom[256:260], b"SEGA")
                checksum = sum(word for word, in struct.iter_unpack(">H", rom[512:])) & 65535
                self.assertEqual(checksum, struct.unpack_from(">H", rom, 398)[0])
                digest = hashlib.sha256(rom).hexdigest()
                self.assertNotIn(digest, hashes)
                hashes.add(digest)
                self.assertIn(digest, doc)
                for source in (listing, doc):
                    self.assertIn(f'href="{path}{key}.md" download', source)
                self.assertEqual(len(images), 3)
                for tag, alt in images:
                    image = (folder / (tag + ".png")).read_bytes()
                    self.assertEqual(image[:8], b"\x89PNG\r\n\x1a\n")
                    self.assertEqual(struct.unpack_from(">II", image, 16), (320, 224))
                    self.assertIn(f'src="{path}{tag}.png"', doc)
                    self.assertTrue(alt.strip())
