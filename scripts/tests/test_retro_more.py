"""Catalog, archive and page parity checks for the studio's extra arcade games."""
import json,io,hashlib,unittest
from zipfile import ZipFile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
LIB=ROOT/'roms/retro'
SHORT=LIB/'brands'
class MoreGames(unittest.TestCase):
    def test_extra(self):
        games=json.loads((SHORT/'catalog.json').read_bytes())
        page=(SHORT/'index.html').read_text(encoding='utf8')
        search={r['url'] for r in json.loads((ROOT/'assets/site-search.json').read_bytes())}
        self.assertIn('/roms/retro/brands/',search)
        self.assertEqual(len({g['slug'] for g in games}),60)
        self.assertEqual(page.count('class="arc-buttons"'),540)
        hashes={}
        with ZipFile(SHORT/'shorts-all.zip') as z:
            for g in games:
                self.assertIn('/roms/retro/brands/#'+g['slug'],search)
                self.assertEqual(set(g['files']),{'z64','exe','md','sfc','gba','gb','gbc','gg','sms'})
                self.assertTrue((SHORT/'data'/(g['slug']+'.json')).is_file())
                for ext,f in g['files'].items():
                    self.assertIn('play/?collection=arcade&amp;game='+g['slug']+'&amp;system='+ext+'"',page)
                    for k,hashname in [('image','imageSha256'),('path','sha256')]:
                        self.assertIn(f[k],page)
                        self.assertEqual(hashlib.sha256((LIB/f[k]).read_bytes()).hexdigest(),f[hashname])
                    data=(LIB/f['path']).read_bytes()
                    if ext=='exe':
                        with ZipFile(io.BytesIO(data)) as single:data=single.read(single.namelist()[0])
                    self.assertTrue(data==z.read(f['rom']))
                    hashes[f['rom']]=hashlib.sha256(data).hexdigest()
                    self.assertEqual(hashes[f['rom']],f['romSha256'])
        self.assertEqual(len(set(hashes.values())),540)
        for folder in {f.split('/')[0] for f in hashes}:
            with ZipFile(SHORT/('shorts-'+folder+'.zip')) as z:
                for f,h in hashes.items():
                    if f.startswith(folder+'/'):self.assertEqual(hashlib.sha256(z.read(f)).hexdigest(),h)
    def test_local_players(self):
        games=json.loads((LIB/'catalog.json').read_bytes())
        self.assertEqual(sum(len(g['course']['modes'])>=2 for g in games),12)
        self.assertEqual(len(set(g['course']['song'] for g in games)),16)
        for g in games:
            f=g['files']['exe']['three']
            with ZipFile(LIB/f['path']) as z:data=z.read(z.namelist()[0])
            n=int.from_bytes(data[0x34800:0x34804],'little')
            self.assertTrue(0<n<=0x78000)
            self.assertEqual(data[0x40801],6)
            self.assertEqual(data[0x40800+n-15],3)
            self.assertEqual(data[0x30800:0x34800],(LIB/g['files']['z64']['three']['path']).read_bytes()[0x60000:0x64000])
