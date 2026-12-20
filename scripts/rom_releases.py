"""Current developer-submitted homebrew games. This list excludes legacy archives."""
from html import escape
import csv
from pathlib import Path
URL='/roms/retro/releases/'
def render(page,write,origin):
    base=Path(__file__).resolve().parents[1]/URL[1:]
    with (base/'games.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    assert len({r['Download'] for r in rows})==len(rows)==109
    title='Drunk Kitty Studio ROM releases'
    desc='Play 109 tested releases in your browser or download them for your emulator. Filter by console to find the right version.'
    cards=[]
    for r in sorted(rows,key=lambda r:({'Genesis':0,'Nintendo 64':1,'PlayStation':2,'SNES':3}[r['System']],r['Title'])):
        img=escape(r['Screenshot']);name=escape(r['Title']);play=escape(r['Play'])
        other=f'<a href="{r["Mode 7"]}">Mode 7 capture</a>' if r['Mode 7'] else ''
        buttons=f'<a class="begin" href="{play}">Play</a><a download href="{r["Download"]}">Download {r["File"]} ↓</a>'
        cards.append(f"""<article data-console="{r['System']}"><a class="picture" href="{play}"><img src="{img}" alt="{name} on {r['System']}" loading="lazy"></a>
        <div class="dk-pad"><div class="small">{r['System']} · {r['Type']}</div><h2>{name}</h2>
        <div class="dk-actions">{buttons}</div>
        <details><summary>Emulator and files</summary><p>{r['Emulator']}</p><a href="{img}">View screenshot</a> {other}<p>ROM SHA-256</p><code>{r['ROM SHA256']}</code></details></div></article>""")
    style="""<style>
    .dk{--gold:#ffca63;--mint:#4ee1bf;max-width:1280px;width:100%;margin:1em auto 3em;line-height:1.5;text-align:left}
    .dk *{box-sizing:border-box}.dk a{color:var(--mint);font-weight:700}
    .dk .notice{display:grid;grid-template-columns:minmax(170px,270px) auto;gap:1.6rem;align-items:center;background:#131a37;color:#f8f5e8;border-radius:12px;padding:1.2rem}
    .dk .notice img{width:100%;image-rendering:pixelated;border-radius:8px}
    .dk .notice h2,.dk article h2{font-size:1.17rem;letter-spacing:0;text-transform:none;color:#fff6dc;margin:0 0 .65em}
    .dk p{font-size:1rem;line-height:1.5;color:#e0e5f1;max-width:74ch;margin:.45em 0}
    .dk .search{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem;background:#10172f;margin:1.35rem 0;padding:1rem;border-radius:12px}
    .dk .search input,.dk button{font:inherit;font-size:1rem;padding:.55rem .75rem;background:#232e4a;border:1px solid #61708b;color:white;border-radius:7px}
    .dk .search input{min-width:0;max-width:100%;flex:1 1 170px}.dk input::placeholder{color:#c4cede}
    .dk button{cursor:pointer}.dk button[aria-pressed=true],.dk button:hover{background:var(--gold);color:#151b2e}
    .dk output{color:white;min-width:7em;text-align:center}
    .dk-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,278px),1fr));gap:1.2rem}
    .dk article{color:#f1f4ff;background:#161f38;display:flex;flex-direction:column;overflow:hidden;border:1px solid #37435b;border-radius:12px;max-width:490px}
    .dk [hidden]{display:none!important}.dk .picture{background:#080d1a;display:block;aspect-ratio:4/3}
    .dk .picture img{width:100%;height:100%;display:block;object-fit:contain;image-rendering:pixelated;margin:0}
    .dk .dk-pad{padding:1rem;flex:1;display:flex;flex-direction:column}
    .dk .small{color:var(--gold);font:700 .85rem system-ui;margin-bottom:.4rem}.dk-actions{display:flex;gap:.8rem;align-items:center;flex-wrap:wrap;margin-top:auto}
    .dk .begin{background:var(--mint);color:#0c1d30;padding:.44em 1.1em;border-radius:6px;text-decoration:none}
    .dk details{margin-top:1rem;border-top:1px solid #364362;padding-top:.7em}.dk summary{cursor:pointer;color:#c6d0e7;font-size:.9rem}
    .dk code{display:block;word-break:break-all;white-space:normal;font-size:.82em;color:white}.dk details a{margin-right:.8rem;font-size:.95em}
    .dk a:focus-visible,.dk button:focus-visible,.dk input:focus-visible{outline:3px solid #ed9553;outline-offset:3px}
    @media(max-width:640px){.dk .notice{grid-template-columns:1fr;gap:.8rem}.dk .notice img{max-width:222px;margin:auto}.dk .search input{flex-basis:100%}}
    </style>"""
    intro="""<div class="notice"><img src="studio.png" alt="Drunk Kitty Studio"><div><h2>Choose a system</h2>
    <p>Turn the playfield in 76 SNES arcade games with Q or E. Press C to zoom and Q + E to reset. On a controller, use L, R and Select.</p>
    <p>Explore 16 eight-stage campaigns on Nintendo 64 and PlayStation. On Genesis, join Riggins and Meepmop for a six-chapter adventure with two endings.</p>
    <p><a href="/roms/retro/full/">All Genesis originals</a> · <a href="/roms/">All systems</a> · <a href="games.csv">Release list</a></p>
    <p>These listed ROMs may be shared free and unmodified with credit to Drunk Kitty Studio. Copyright is retained. Resale is excluded. <a href="distribution.txt">Distribution terms</a></p></div></div>"""
    filters='<div class="search" hidden><input type="search" aria-label="Search game titles" placeholder="Find a game">'+''.join(f'<button aria-pressed="{str(i==0).lower()}">{n}</button>' for i,n in enumerate(['All','SNES','Nintendo 64','PlayStation','Genesis']))+'<output aria-live="polite"></output></div>'
    script="""<script>(()=>{const root=document.querySelector('.dk'),form=root.querySelector('.search'),q=form.querySelector('input'),bs=[...form.querySelectorAll('button')],list=[...root.querySelectorAll('article')];let current=bs.find(b=>b.textContent===new URLSearchParams(location.search).get('system'))||bs[0];function update(){let n=0;for(const a of list){a.hidden=(current!==bs[0]&&a.dataset.console!==current.textContent)||!a.querySelector('h2').textContent.toLowerCase().includes(q.value.toLowerCase().trim());if(!a.hidden)n++}for(const b of bs)b.setAttribute('aria-pressed',b===current);form.querySelector('output').textContent=n+' '+(n===1?'release':'releases');root.querySelector('.dk-none').hidden=!!n}bs.forEach(b=>b.onclick=()=>{current=b;update()});q.oninput=update;form.hidden=false;update()})()</script>"""
    body=style+'<div class="dk">'+intro+filters+'<div class="dk-grid">'+''.join(cards)+'</div><p class="dk-none" hidden>No matches. Try a different title or console.</p></div>'+script
    schema={'@context':'https://schema.org','@type':'CollectionPage','name':title,'url':origin+URL,'description':desc,'mainEntity':{'@type':'ItemList','numberOfItems':len(rows),'itemListElement':[{'@type':'ListItem','position':i+1,'name':r['Title']+' · '+r['System'],'url':r['Play']} for i,r in enumerate(rows)]}}
    html=page(URL,title,desc,body,schema,image=URL+'studio.png')
    html=identity(html)
    write(URL.strip('/')+'/index.html',html)
    return URL


def identity(doc):
    old='<a class="dy-brand" aria-label="Drunk Yeti Studio home" href="/"><img src="/assets/account-logo.webp" width="49" height="42" alt=""><span>DRUNK YETI<small>STUDIO</small></span></a>'
    brand='<a class="dy-brand" aria-label="Drunk Kitty Studio releases" href="'+URL+'"><img src="'+URL+'mark.png" width="49" height="42" alt=""><span>DRUNK KITTY<small>STUDIO</small></span></a>'
    return doc.replace(old,brand).replace('Drunk Kitty Studio ROM releases | Drunk Yeti Studio','Drunk Kitty Studio ROM releases').replace(' · Genesis | Drunk Yeti Studio',' · Genesis | Drunk Kitty Studio')
