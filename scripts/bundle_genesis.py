"""Build a reproducible bundle from the same source-based releases as the shelf."""
from pathlib import Path
import hashlib
import zipfile
from genesis_games import GAMES, ROOT, URL

def bundle():
    base=ROOT/URL.strip('/')
    out=base/'drunk-yeti-genesis-originals.zip'
    notes=['Drunk Yeti Studio | Genesis collection',
           'Extract the ZIP and open an individual .md cartridge in Genesis Plus GX.',
           'Each game page has controls, screenshots and a browser player.', '']
    rows=[]
    names=set()
    def add(z,name,data):
        if name in names:
            raise ValueError('Duplicate release '+name)
        names.add(name)
        info=zipfile.ZipInfo(name,(2026,12,20,0,0,0))
        info.compress_type=zipfile.ZIP_DEFLATED
        info.create_system=3
        info.external_attr=0o100644 << 16
        z.writestr(info,data)
    with zipfile.ZipFile(out.with_suffix('.tmp'),'w') as z:
        for key,slug,title,mode,_,_,controls,note,_ in GAMES:
            name=slug+'.md'
            rom=(base/slug/(key+'.md')).read_bytes()
            if rom[256:260]!=b'SEGA':
                raise ValueError(name)
            rows.append(hashlib.sha256(rom).hexdigest()+'  '+name)
            notes.extend([title+' | '+mode,name,'https://www.drunkyetistudio.com'+URL+slug+'/'])
            notes.extend('  '+action+'   '+buttons for action,buttons in controls)
            notes.extend([note,''])
            add(z,name,rom)
        add(z,'Play guide.txt','\r\n'.join(notes).encode())
        add(z,'SHA256SUMS.txt',('\n'.join(rows)+'\n').encode())
    with zipfile.ZipFile(out.with_suffix('.tmp')) as z:
        if z.testzip() is not None:
            raise ValueError('Failed ZIP readback')
    out.with_suffix('.tmp').replace(out)
    print(len(GAMES),'cartridges',out.stat().st_size,'bytes',hashlib.sha256(out.read_bytes()).hexdigest())

if __name__=='__main__':
    bundle()
