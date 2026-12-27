"""Daily source refresh must never infer deletion from an incomplete response."""
import importlib.util
import json
from pathlib import Path
import sys
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from catalog_retention import retain_missing

spec = importlib.util.spec_from_file_location('catalog_refresh', ROOT/'scripts/prepare-assets.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class CatalogRetention(unittest.TestCase):
    def test_studio_profile_ownership_and_matching_slugs(self):
        def html(host):
            return ('<div class="game_cell"><img src="https://img.itch.zone/test.png">'
                    f'<a href="https://{host}/shared" class="title game_link">Test asset pack</a></div>')
        a, b = 'drunkyeti.itch.io', 'drunkyetistudio.itch.io'
        raw = html(a) + html(b) + html(b) + html(b+'.example.org')
        first, second = (module.profile_cards(raw, host) for host in (a,b))
        self.assertEqual((len(first),len(second)),(1,1))
        self.assertEqual(second[0]['category'],'Assets')
        self.assertNotEqual(first[0]['image'], second[0]['image'])
        self.assertNotEqual(first[0]['url'], second[0]['url'])
        with self.assertRaises(ValueError):
            module.normalize({'url':'https://drunkyetistudio.itch.io.example.org/x','title':'X'})
        combined, retained = retain_missing(first, second, lambda c: c['url'], {})
        self.assertEqual(len(combined),2)
        self.assertEqual(retained,[second[0]['url']])

    def test_partial_seen_and_unseen(self):
        previous = [{'id':'a','title':'old'},{'id':'b','title':'keep'}]
        fresh = [{'id':'a','title':'new'},{'id':'c','title':'newer'}]
        merged, retained = retain_missing(fresh,previous,lambda c:c['id'],{})
        self.assertEqual(retained,['b'])
        self.assertEqual(merged,[*fresh,previous[1]])
    def test_complete_and_reviewed_retirement(self):
        old = [{'id':'a'},{'id':'b'}]
        self.assertEqual(retain_missing(old,old,lambda c:c['id'],{}),(old,[]))
        result,retained = retain_missing(old,old,lambda c:c['id'],{'b':'reviewed removal'})
        self.assertEqual(result,[old[0]])
        self.assertEqual(retained,[])
        result,retained = retain_missing(old[:1],old,lambda c:c['id'],{'b':'reviewed removal'})
        self.assertEqual(result,[old[0]])
        self.assertEqual(retained,[])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            retain_missing([{'id':'a'},{'id':'a'}],[],lambda c:c['id'],{})
    def test_classic_and_aliases(self):
        for slug in ('a-rockets-intensity-classic','avalanca-classic','dillingham-classic','ar3na-classic','xero-classic'):
            card = module.normalize({'url':'https://drunkyeti.itch.io/'+slug,'title':slug+' (GameMaker Edition)'})
            self.assertEqual(card['category'],'Games')
            self.assertEqual(module.apply_itch_overrides(card)['platforms'],['windows'])
        tool = module.normalize({'url':'https://drunkyeti.itch.io/example-maker','title':'Platform Maker'})
        self.assertEqual(tool['category'],'Tools')
        for slug,title in (('orbitbreak-alien-frontier-is-built','Clock Out, Ghost In'),('crossworld-overdive','Cross World Overdrive')):
            card=module.apply_itch_overrides({'url':'https://drunkyeti.itch.io/'+slug,'title':'old'})
            self.assertEqual(card['title'],title)

    def test_extra_arcade_and_store_rows_survive_clean_and_partial_refresh(self):
        extras = json.loads((ROOT/'catalog-extras.json').read_text())
        google = json.loads((ROOT/'google-play-releases.json').read_text())
        arcade = 'https://arcade.drunkyetistudio.com/play/yeti-brawl/'
        expected = {c['url'] for c in extras + google}
        self.assertIn(arcade, expected)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'assets').mkdir()
            (root/'catalog-extras.json').write_text(json.dumps(extras))
            (root/'google-play-releases.json').write_text(json.dumps(google))
            for name in ('category-overrides.json', 'itch-edition-overrides.json', 'os-projects.json'):
                (root/name).write_text('{}')
            profile = root/'profile.html'
            output = root/'assets/catalog.json'
            def run(*slugs):
                profile.write_text(''.join(
                    '<div class="game_cell"><a class="title game_link" '
                    f'href="https://drunkyeti.itch.io/{slug}">{slug}</a></div>'
                    for slug in slugs))
                with patch.object(module, 'ROOT', root), patch.object(module, 'reviewed_retirements', return_value={}), \
                     patch.object(module, 'refresh_frostpass', return_value=None), patch.object(module, 'refresh_cover', return_value=None), \
                     patch.object(sys, 'argv', ['prepare-assets.py', '--html', str(profile)]):
                    module.main()
                return {c['url'] for c in json.loads(output.read_text())}
            clean = run('test-old', 'test-other')
            self.assertTrue(expected <= clean)
            self.assertIn('https://drunkyeti.itch.io/test-old', clean)
            refreshed = run('test-new', 'test-other')
            self.assertTrue(clean <= refreshed)
            self.assertIn('https://drunkyeti.itch.io/test-new', refreshed)
            saved = output.read_bytes()
            # Exact first-party host only; similar unrecognized hosts cannot become extras.
            for bad in ('https://arcade.drunkyetistudio.com.example.org/play/', 'https://other.drunkyetistudio.com/play/'):
                (root/'catalog-extras.json').write_text(json.dumps(extras + [{'url': bad}]))
                with self.assertRaisesRegex(ValueError, 'Unsupported extra storefront'):
                    run('test-new')
                self.assertEqual(saved, output.read_bytes())
