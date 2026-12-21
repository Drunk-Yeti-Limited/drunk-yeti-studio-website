"""Published physical toys only. All previews are images, never printable files."""
import json
import re
from html import escape as e
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://www.drunkyetistudio.com'
PATH = '/tabletop/toys/'
ART = '/assets/toys/'
ITEMS = json.loads((ROOT / 'tabletop/toys/catalog.json').read_text())
BY_URL = {PATH + item['slug'] + '/': item for item in ITEMS}
CSS = '<link rel="stylesheet" href="/tabletop/toys/shop.css">'
JS = '<script defer src="/tabletop/toys/views.js"></script>'


def asset(item, file):
    return ART + item['slug'] + '/' + file


def validate():
    if not ITEMS or len(BY_URL) != len(ITEMS):
        raise ValueError('Provide a unique slug for every published toy')
    for item in ITEMS:
        link = urlsplit(item['shop'])
        if (not re.fullmatch(r'[a-z0-9-]+', item['slug']) or not item['views']
                or link.scheme != 'https' or not link.hostname or link.path.startswith('/mythangs/')):
            raise ValueError('Check the product entry and public shop link for ' + item['name'])
        files = [item['art']]
        for view in item['views']:
            files.append(view['file'])
            if 'frames' in view:
                if not 2 <= view['frames'] <= 100 or view['file'] != 'turn-00.webp':
                    raise ValueError('Use numbered WebP images for a rotating preview')
                files.extend(f'turn-{n:02d}.webp' for n in range(view['frames']))
        for file in files:
            if not re.fullmatch(r'[a-z0-9-]+\.(webp|jpg|png)', file) or not (ROOT / asset(item, file)[1:]).is_file():
                raise ValueError(f'Invalid or missing preview for {item["name"]} — {file}')


def terms(item):
    return ' '.join(['toys action figures collectibles', item['world'], item['kind'],
                     item['vendor'], item.get('keywords', ''), *item['specs'].values()])


def nav(current=''):
    links = [('/tabletop/', 'All collections'), (PATH, 'Toys & action figures'),
             ('/tabletop/board-games/', 'Board games'), ('/tabletop/#card-games', 'Card games')]
    return '<nav class="dy-categories" aria-label="Tabletop and toys">' + ''.join(
        f'<a href="{url}"' + (' aria-current="page"' if current == url else '') + '>' + e(name) + '</a>'
        for url, name in links) + '</nav>'


def cover(item, lazy=False):
    load = ' loading="lazy"' if lazy else ''
    return (f'<span class="dy-model"><img{load} src="{asset(item,item["art"])}" alt="{e(item["alt"])}">'
            f'<span>{e(item["preview"])}</span></span>')


def showcase(game_count, card_count, home=False):
    url, item = next(iter(BY_URL.items()))
    def fan(folder, names):
        return '<span class="dy-fan">' + ''.join(
            f'<img alt="" loading="lazy" src="{folder}/{name}.webp">' for name in names) + '</span>'
    boxes = fan('/tabletop/board-games', ['kiln-circuit/cover','the-folded-bell/cover','gravity-well/cover'])
    cards = ('<span class="dy-fan"><img alt="" loading="lazy" src="/tabletop/card-games/the-gravity-rail/back.webp">'
             '<img alt="" loading="lazy" src="/tabletop/ar3na-three-lanes/cards/F01.webp">'
             '<img alt="" loading="lazy" src="/assets/tabletop/cards/YC-032.webp"></span>')
    return f"""<div class="dy-shelf">
    <div class="dy-feature">
      <div class="dy-copy"><a class="dy-label" href="{PATH}">Toys &amp; action figures</a>
      <strong>{e(item['name'])}</strong><p>{e(item['summary'])}</p>
      <a class="dy-button" href="{url}">View details</a></div>
      <a class="dy-portrait" href="{url}" aria-label="View {e(item['name'])}">{cover(item,home)}</a>
    </div>
    <a class="dy-collection dy-boards" href="/tabletop/board-games/"><span><strong>Board games</strong>
    <span>Explore all {game_count} games</span></span>{boxes}</a>
    <a class="dy-collection dy-cards" href="/tabletop/card-games/"><span><strong>Card games</strong>
    <span>Games, decks &amp; trading cards</span></span>{cards}</a></div>"""


def collection():
    entries = []
    for i, (url, item) in enumerate(BY_URL.items()):
        entries.append(f"""<li data-terms="{e(terms(item))}"><a class="dy-entry" href="{url}">
            {cover(item, i > 2)}<span class="dy-entry-copy"><span class="dy-label">{e(item['kind'])}</span>
            <strong>{e(item['name'])}</strong><span>{e(item['summary'])}</span>
            <span class="dy-more">View details</span></span></a></li>""")
    search = ''
    if len(entries) > 1:
        search = """<label class="dy-filter" hidden>Search the collection
            <input id="dy-query" type="search" maxlength="120" placeholder="Character, game or toy type">
            <span role="status"></span></label>"""
    return (nav(PATH) + '<h1>Toys &amp; action figures</h1>' + search +
            '<ul class="dy-entries">' + ''.join(entries) + '</ul>')


def detail(item):
    figures, tabs = [], []
    for i, view in enumerate(item['views']):
        image = asset(item, view['file'])
        load = 'loading="lazy"' if i else 'fetchpriority="high"'
        tabs.append(f'<button type="button" aria-controls="view-{i}" aria-pressed="{str(i==0).lower()}">{e(view["label"])}</button>')
        controls = ''
        if 'frames' in view:
            controls = f"""<label class="dy-rotation" hidden>Drag to rotate
              <input type="range" min="0" max="{view['frames']-1}" value="0" aria-label="Rotation angle">
              <output>0°</output></label>"""
        figures.append(f"""<figure id="view-{i}"><div class="dy-stage">
              <img src="{image}" alt="{e(view['alt'])}" {load} draggable="false"></div>
              {controls}<figcaption>{e(view['caption'])}</figcaption></figure>""")
    specs = ''.join(f'<div><dt>{e(key)}</dt><dd>{e(value)}</dd></div>' for key, value in item['specs'].items())
    more = ''.join(f'<a href="{e(x["url"])}">{e(x["label"])}</a>' for x in item.get('related', []))
    vendor = e(item['vendor'])
    if item.get('availability') == 'preview':
        purchase = '<p class="dy-label">Preview only</p><p class="dy-fine">Ordering will open after the updated colors are approved for printing.</p>'
    else:
        purchase = f"""<a class="dy-button" href="{e(item['shop'])}">Buy on {vendor}</a>
        <p class="dy-fine">{vendor} lists current pricing, availability and shipping options.</p>"""
    return nav() + f"""<div class="dy-detail">
      <div class="dy-gallery">
        <div class="dy-tabs" role="group" aria-label="Choose a preview" hidden>{''.join(tabs)}</div>
        {''.join(figures)}
      </div>
      <div class="dy-info">
        <p class="dy-label">{e(item['kind'])} · {e(item['world'])}</p>
        <h1>{e(item['name'])}</h1><p class="dy-story">{e(item['story'])}</p>
        <dl>{specs}</dl><h2>What you get</h2><p>{e(item['contents'])}</p>
        {purchase}
        <div class="dy-related">{more}</div>
      </div></div>"""


def build(page, write):
    validate()
    def emit(url, title, desc, body, schema, image):
        out = page(url, title, desc, body, schema, image=image)
        start = out.index('<main id="main">') + len('<main id="main">')
        out = out[:start] + body + out[out.index('</main>'):]
        out = out.replace('class="studio-page"', 'class="studio-page dy-page"', 1)
        write(url[1:] + 'index.html', out.replace('</head>', CSS + JS + '</head>', 1))

    entries = [{'@type': 'ListItem', 'position': i, 'name': item['name'], 'url': SITE + url}
               for i, (url, item) in enumerate(BY_URL.items(), 1)]
    emit(PATH, 'Toys & action figures', 'Explore physical toys, action figures and collectibles from Drunk Yeti Studio.',
         collection(), {'@context': 'https://schema.org', '@type': 'ItemList', 'itemListElement': entries},
         asset(ITEMS[0], ITEMS[0]['art']))
    for url, item in BY_URL.items():
        schema = {'@context':'https://schema.org', '@type':'Product', 'name': item['name'],
                  'category': item['kind'], 'description': item['description'], 'url': SITE + url,
                  'brand': {'@type':'Brand','name':'Drunk Yeti Studio'},
                  'image': [SITE + asset(item, v['file']) for v in item['views']],
                  'sameAs': item['shop']}
        if item.get("availability") == "preview":
            schema.pop("sameAs")
        emit(url, item['name']+' '+item['kind'].lower(), item['description'], detail(item), schema,
             asset(item, item['views'][0]['file']))
    return [PATH, *BY_URL]
