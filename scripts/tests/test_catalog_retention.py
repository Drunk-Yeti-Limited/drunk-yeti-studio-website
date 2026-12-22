"""Daily source refresh must never infer deletion from an incomplete response."""
import importlib.util
import json
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from catalog_retention import retain_missing

spec = importlib.util.spec_from_file_location('catalog_refresh', ROOT/'scripts/prepare-assets.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class CatalogRetention(unittest.TestCase):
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
