"""Physical tabletop catalog. Build from the checked-in print previews and rules."""
from html import escape as e
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
PATH = "/tabletop/board-games/"
SITE = "https://www.drunkyetistudio.com"
GAMES = json.loads((ROOT / PATH[1:] / 'games.json').read_text())
BY_URL = {PATH + g['slug'] + '/': g for g in GAMES}
assert len(GAMES) == len(BY_URL) == len({g["shop"] for g in GAMES})
for url, g in BY_URL.items():
    assert g["shop"].startswith('https://www.thegamecrafter.com/games/')
    assert re.fullmatch('[a-z0-9-]+',g['slug'])
    assert all((ROOT / url[1:] / fn).is_file() for fn in ['cover.webp','A.webp','B.webp','cards.webp','rules.pdf'])

def terms(g):
    return ' '.join(['board games tabletop physical printed the game crafter', g['mode'],
        'co-op coop teamwork' if g['mode']=='Cooperative' else 'versus',
        'solo' if g['minimum']==1 else '', g['style'], g['first'], g['second'],
        g['tags'], ' '.join(f'{n} players' for n in range(g['minimum'],g['maximum']+1))])

def promo():
    covers = ''.join(f'<img src="{PATH}{s}/cover.webp" alt="" width="150" height="150" loading="lazy">'
                 for s in ['the-folded-bell','kiln-circuit','gravity-well'])
    return (f'<a class="bg-promo" href="{PATH}"><span><small>PHYSICAL BOARD GAMES</small>'
            f'<strong>Explore all {len(GAMES)} games ↗</strong><span>Find a game by player count or play style.</span></span>'
            f'<span class="bg-covers">{covers}</span></a>')

def tile(g, i):
    slug = g['slug']
    lazy = ' loading="lazy"' if i>=3 else ''
    return f"""<li data-min="{g['minimum']}" data-max="{g['maximum']}" data-mode="{g['mode']}" data-search="{e(terms(g))}">
    <a class="bg-game" href="{PATH}{slug}/">
      <div class="bg-art" style="--game:{g['color']}"><img{lazy} src="{PATH}{slug}/cover.webp" alt="{e(g['alt'])}"></div>
      <div class="bg-card-text"><p class="bg-world">{e(g['series'])}</p>
        <h2>{e(g['title'])}<span aria-hidden="true">↗</span></h2>
        <p class="bg-meta">{g['players']} players <b>·</b> {g['mode']}</p>
        <p>{e(g['pitch'])}</p></div>
    </a></li>"""

def gallery(g):
    name=e(g['title'])
    def img(f,alt,load):
        return f'<a class="bg-view" href="{f}.webp" aria-label="Open full-size {e(alt)}"><img src="{f}.webp" alt="{e(alt)}" {load}></a>'
    pics=[('cover','Box',g['alt']),('A','Side A',g['first']+' board'),('B','Side B',g['second']+' board'),('cards','Cards',g['title']+' card fronts and back')]
    return ('<div class="bg-gallery"><div class="bg-thumbs" hidden role="group" aria-label="Choose a preview">'+
        ''.join(f'<button type="button" aria-pressed="{str(i==0).lower()}" aria-controls="image-{f}">{label}</button>' for i,(f,label,_) in enumerate(pics))+
        '</div>'+''.join(f'<figure id="image-{f}">{img(f,alt,"fetchpriority=high" if not i else "loading=lazy")}<figcaption>{name} · {e(label)} · <a href="{f}.webp">Full size ↗</a></figcaption></figure>' for i,(f,label,alt) in enumerate(pics))+'</div>')

def details(g):
    shop=e(g['shop'])
    cta = (f'<a class="bg-buy" href="{shop}">Buy at The Game Crafter ↗</a>'
           '<p class="bg-small">Printed to order. See the current price and shipping options at The Game Crafter.</p>'
           if g['available'] else
           f'<p class="bg-pending">Ordering is not open yet.</p><a class="bg-check" href="{shop}">Check availability at The Game Crafter ↗</a>')
    things = ['1 double-sided folding board','2 eight-sided dice'] if g['slug']=='the-shift' else ['1 double-sided play mat','1 guide mat']
    things += [str(g['cards'])+' cards',str(g['tokens'])+(' tokens' if g['tokens']!=1 else ' token'),str(g['cubes'])+' wooden cubes','1 two-sided rule sheet']
    related = [x for x in GAMES if x['mode']==g['mode'] and x!=g]
    related += [x for x in GAMES if x['mode']!=g['mode'] and x['maximum']==g['maximum']]
    return f"""<div class="bg-crumb"><a href="{PATH}">← All board games</a> <span>/</span> {e(g['series'])}</div>
    <div class="bg-detail" style="--game:{g['color']};--accent:{g['accent']}">
    {gallery(g)}
    <div class="bg-copy"><p class="bg-world">{e(g['series'])}</p><h1>{e(g['title'])}</h1>
    <p class="bg-lead">{e(g['pitch'])}</p>
    <dl><div><dt>Players</dt><dd>{g['players']}</dd></div><div><dt>Play</dt><dd>{g['mode']}</dd></div><div><dt>Style</dt><dd>{g['style']}</dd></div></dl>
    {cta}<a class="bg-rules" href="rules.pdf">Read the rules <small>PDF · 2 pages</small> ↗</a>
    </div></div>
    <div class="bg-info"><div><p class="bg-world">SIDE A</p><h2>{e(g['first'])}</h2><p>{e(g['how'])}</p><p>{e(g['win'])}</p>
    <p class="bg-world">SIDE B</p><h2>{e(g['second'])}</h2><p>{e(g['variant'])}</p></div>
    <div><h2>In the box</h2><ul>{''.join('<li>'+s+'</li>' for s in things)}</ul>
    <a href="cards.webp"><img loading="lazy" src="cards.webp" width="1600" height="560" alt="Enlarge the sample cards for {e(g['title'])}"></a></div></div>
    <div class="bg-related"><h2>More for your table</h2>
    <ul class="bg-grid">{''.join(tile(x,4) for x in related[:3])}</ul>
    <a href="{PATH}">Browse all board games →</a></div>"""

def collection():
    return f"""<div class="bg-crumb"><a href="/tabletop/">← Tabletop</a></div>
    <div class="bg-head"><div><h1>Board games</h1><p>From a solo lantern walk to a four-player kart race. Explore both sides of each board and read the rules before you play.</p></div>
    <a href="/tabletop/#card-gallery">Looking for card games? →</a></div>
    <form class="bg-filters" role="search" hidden>
     <label>Search games<input name="q" type="search" maxlength="100" placeholder="Try Klay Karts, solo, or puzzle"></label>
     <label>Players<select name="players"><option value="">Any number</option><option value="1">1 · Solo</option><option value="2">2 players</option><option value="3">3 players</option><option value="4">4 players</option></select></label>
     <label>Play style<select name="mode"><option value="">All styles</option><option>Cooperative</option><option>Head-to-head</option><option>Competitive</option></select></label>
     <button type="reset">Clear filters</button>
    </form>
    <p class="bg-count" role="status">{len(GAMES)} games</p>
    <ul class="bg-grid" id="board-list">{''.join(tile(g,i) for i,g in enumerate(GAMES))}</ul>
    <noscript>All games are shown. Enable JavaScript to filter them.</noscript>"""

def build(page,write):
    def emit(url,title,desc,body,schema,img):
        out=page(url,title,desc,body,schema,image=img)
        start=out.index('<main id="main">')+len('<main id="main">')
        out=out[:start]+body+out[out.index('</main>'):]
        out=out.replace('class="studio-page"', 'class="studio-page board-page"',1)
        out=out.replace('</head>',f'<link rel="stylesheet" href="{PATH}boards.css"><script src="{PATH}boards.js" defer></script></head>')
        write(url[1:]+'index.html',out)
    entries=[{'@type':'ListItem','position':i,'name':g['title'],'url':SITE+url} for i,(url,g) in enumerate(BY_URL.items(),1)]
    emit(PATH,'Board games','Browse physical board games from Drunk Yeti Studio by player count and style. See the boards, cards and rules for each game.',collection(),
        {'@context':'https://schema.org','@type':'ItemList','name':'Drunk Yeti Studio board games','itemListElement':entries},PATH+'last-bus-home/cover.webp')
    for url,g in BY_URL.items():
        title=g['title']+' — '+g['series']
        schema={'@context':'https://schema.org','@type':'Game','name':title,'description':g['pitch'],'url':SITE+url,
          'image':SITE+url+'cover.webp','numberOfPlayers':{'@type':'QuantitativeValue','minValue':g['minimum'],'maxValue':g['maximum']},
          'genre':g['style'],'gameLocation':'Tabletop','publisher':{'@type':'Organization','name':'Drunk Yeti Studio'}}
        emit(url,title,g['pitch'],details(g),schema,url+'cover.webp')
    return [PATH,*BY_URL]
