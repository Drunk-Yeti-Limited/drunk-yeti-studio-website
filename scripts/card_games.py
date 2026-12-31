"""Public card shop and the AR3NA Three Lanes shop and gallery."""
from collections import Counter
from html import escape as e
import csv
from hashlib import sha256
import io
import json
import os
import illustrated_mpc
import full_art_mpc
from pathlib import Path
import re
import toys

ROOT = Path(__file__).resolve().parents[1]
SITE = toys.SITE
PATH = '/tabletop/card-games/'
ARENA = '/tabletop/ar3na-three-lanes/'
RIFT = '/tabletop/riftbreak/'
MERCHANT = 'https://www.makeplayingcards.com/sell/marketplace/'
CATALOG = json.loads((ROOT / PATH[1:] / 'catalog.json').read_text())
INSERTS = json.loads((ROOT / PATH[1:] / 'rule-cards.json').read_text())
CARDS = json.loads((ROOT / ARENA[1:] / 'cards.json').read_text())
PRODUCTS = json.loads((ROOT / ARENA[1:] / 'products.json').read_text())
BY_URL = {PATH + g['slug'] + '/': g for g in CATALOG}
GAMES = [g for g in CATALOG if 'suits' not in g]
DECKS = [g for g in CATALOG if 'suits' in g]
FOUR_SUIT = [g for g in DECKS if g['suits'] == 4]
MULTI_SUIT = [g for g in DECKS if g['suits'] > 4]
CSS = f'<link rel="stylesheet" href="{PATH}cards.css">'
JS = f'<script defer src="{PATH}cards.js"></script>'
MATCH = PATH + 'match-point-rc4/'
PALETTES = ['sky', 'peach', 'lime', 'butter', 'lilac']
EDITIONS = {
    'Classic': 'Cream faces with a teal and gold back.',
    'Classic – Borderless': 'Borderless cream faces with a teal and gold back.',
    'Blush Yeti': 'A pink Hexfold mascot on the aces, court cards and back.',
    'Dark Yeti': 'A yellow and black Hexfold mascot on the aces, court cards and back.',
    'Drunk Yeti': 'Icy blue faces with a matching Drunk Yeti back.',
}


def url(g):
    return PATH + g['slug'] + '/'


def pictures(g):
    if g.get('suits', 0) > 4:
        return [PATH + g['art'][0]]
    return [url(g) + side + '.webp' for side in g['art']]


def validate():
    assert len(CATALOG) == len(BY_URL) == len({g['shop'] for g in CATALOG})
    for g in CATALOG:
        assert re.fullmatch('[a-z0-9-]+', g['slug'])
        if g['shop']:
            assert re.fullmatch(re.escape(MERCHANT) + r'[a-z0-9-]+\.html', g['shop'])
        else:
            assert g.get('code') == 'DY53' and g['style'] == 'Full-art preview'
        if 'suits' in g:
            assert g['count'] == 13 * g['suits'] + g.get('jokers', 0)
        if g.get('suits') == 4:
            assert g['jokers'] == 2 and g['art'] == ['back', 'front', 'hearts', 'diamonds', 'clubs', 'joker']
            assert re.fullmatch(r'\d{12}', g['mpc_id'])
        for asset in pictures(g) + ([] if 'suits' in g else [url(g) + 'rules.pdf']):
            assert (ROOT / asset[1:]).is_file(), asset
    assert set(INSERTS) == {g['slug'] for g in GAMES}
    for g in GAMES:
        info = INSERTS[g['slug']]
        assert len(info['sides']) == (36 if url(g) == MATCH else 2 if g.get('standard') else 6)
        assert len(info['samples']) == 2
        for name in ('rule-cards.pdf','rules-1a.webp','sample-2.webp','sample-3.webp'):
            assert (ROOT / url(g)[1:] / name).is_file(), name
    assert len({c['id'] for c in CARDS}) == len(CARDS)
    for c in CARDS:
        assert (ROOT / ARENA[1:] / 'cards' / (c['id'] + '.webp')).is_file()
        assert set(c['boosters']) <= {'Series 01', 'Fast Break', 'Trap Line'}
        assert all((n == 8) == (c['type'] == 'Athlete') for n in c['boosters'].values())


def pitch(g):
    if 'suits' not in g:
        return g['pitch']
    if g['suits'] == 4:
        return (f"Explore {g['series']} in 15 full-card illustrations. Each rank shares a scene across "
                "all four suits, and each joker gets its own. Bold corner marks read either way up.")
    return (f"{g['count']} poker-size cards in {g['suits']} full suits, each running from ace to king. "
            + EDITIONS[g['style']])


def players(g):
    if 'suits' in g:
        return []
    if g['players'].isdigit():
        return [g['players']]
    if ' or ' in g['players']:
        return g['players'].split(' or ')
    lo, hi = map(int, g['players'].split('–'))
    return [str(i) for i in range(lo, hi + 1)]


def terms(g):
    if g.get('suits') == 4:
        return g['series'] + ' full art full-art tabletop printed MPC standard playing cards four suits 4 suits 52 cards 54 cards 2 jokers'
    standard = ' standard deck 52 cards' if g.get('standard') else ''
    return ' '.join([g['series'], g['style'], g.get('mode', ''), 'tabletop printed MPC',
        'playing cards multi-suit deck' if 'suits' in g else 'card game rules',
        'solo' if '1' in players(g) else '', 'co-op coop' if g.get('mode') == 'Cooperative' else '',
        'arena sports soccer' if url(g) == MATCH else '', *[p+' players' for p in players(g)]]) + standard


def options(values):
    return ''.join(f'<option value="{e(str(v))}">{e(str(v))}</option>' for v in values)


def filters(placeholder, groups, total, noun):
    select = ''.join(f'<label>{label}<select data-key="{key}"><option value="">{hint}</option>'
                     f'{options(values)}</select></label>' for key, label, hint, values in groups)
    return f"""<div class="cg-controls" data-filters hidden>
    <label>Search <input type="search" maxlength="120" autocomplete="off" placeholder="{placeholder}"></label>
    {select}<button type="button" data-reset>Reset</button></div>
    <p class="cg-status" role="status" aria-live="polite" data-noun="{noun}">{total} {noun}</p>"""


def fan(images):
    return '<div class="cg-fan" aria-hidden="true">' + ''.join(
        f'<img alt="" src="{img}">' for img in images) + '</div>'


def gateway():
    return f"""<section id="card-games" class="cg-doors wide" aria-label="Card collections">
      <a class="sky" href="{PATH}"><span><small>Physical editions</small><strong>Card games</strong>
      {len(GAMES)} games · {len(DECKS)} playing decks →</span>{fan([pictures(GAMES[0])[0],pictures(GAMES[1])[0]])}</a>
      <a class="peach" href="{ARENA}"><span><small>AR3NA · Trading cards</small><strong>Three Lanes</strong>
      2 starters · 3 boosters →</span>{fan([ARENA+'cards/F03.webp',ARENA+'cards/F01.webp'])}</a>
      <a class="lime" href="{RIFT}"><span><small>Yeti Crossroads</small><strong>Riftbreak</strong>
      Starters and boosters →</span>{fan(['/assets/tabletop/cards/YC-013.webp','/assets/tabletop/cards/YC-001.webp'])}</a>
    </section>"""


def tile(g, n):
    isdeck = 'suits' in g
    simple = g.get('suits', 0) > 4
    label = g['style'] if isdeck else g['series']
    title = g['series'] if isdeck else g['title']
    meta = str(g['suits']) + ' suits' if isdeck else g['players'] + ' players'
    kind = 'Playing decks' if isdeck else g['mode']
    if g.get('standard'):
        kind += '|Standard deck'
    imgs = ''.join(f'<img alt="" src="{img}"' + (' loading="lazy"' if n > 3 or g.get('suits') == 4 else '') + '>'
                   for img in (pictures(g)[:2] if g.get('suits') == 4 else pictures(g)))
    return f"""<li data-item data-category="{kind}" data-seats="{'|'.join(players(g))}"
    data-suits="{g.get('suits','')}" data-search="{e(terms(g))}">
    <a href="{url(g)}" class="cg-tile">
      <div class="cg-art {PALETTES[n % 5]} {'cg-deck' if simple else ''}">{imgs}</div>
      <div class="cg-caption"><small>{e(label)}</small><strong>{e(title)} →</strong>
      <span>{meta} · {g['count']} cards</span></div>
    </a></li>"""


def collection():
    controls = filters('Game, world or style', [
        ('category','Type','All types',['Cooperative','Competitive','Standard deck','Playing decks']),
        ('seats','Players','Any group',[1,2,3,4,5]),
        ('suits','Suits','Any deck', sorted({g['suits'] for g in DECKS}))],len(CATALOG),'editions')
    groups = ''
    featured = sorted(GAMES, key=lambda game: not game.get('standard'))
    for group, title, id in [(featured,'Card games','games'), (FOUR_SUIT,'Four-suit playing decks','four-suit'),
                             (MULTI_SUIT,'Multi-suit playing decks','decks')]:
        groups += f'<section class="wide cg-group" id="{id}"><h2>{title}</h2><ul class="cg-grid">'
        groups += ''.join(tile(g,n) for n,g in enumerate(group)) + '</ul></section>'
    return f"""{toys.nav().replace('/tabletop/#card-games', PATH)}
    <section class="cg-lead wide"><div><small>Drunk Yeti Studio · Physical editions</small>
    <h1>Card games &amp; decks</h1>
    <p>Pick an illustrated game with printed rules, a themed deck with two jokers or a deck with up to ten suits. Choose <b>Standard deck</b> under Type to find games you can play with 52 cards.</p>
    <div class="cg-links"><a href="#games">{len(GAMES)} games ↓</a><a href="#four-suit">{len(FOUR_SUIT)} four-suit decks ↓</a>
    <a href="#decks">{len(MULTI_SUIT)} multi-suit decks ↓</a>
    <a href="{RIFT}">Riftbreak →</a><a href="{ARENA}">AR3NA starters &amp; boosters →</a></div></div>
    {fan([pictures(FOUR_SUIT[0])[1],pictures(FOUR_SUIT[-1])[0],pictures(featured[0])[0]])}</section>
    {controls}{groups}"""


def rule_cards(g):
    entry = INSERTS[g['slug']]
    total = len(entry['sides']) // 2
    one = total == 1
    count = '1 double-sided card' if one else f'{total} double-sided cards'
    print_label = 'Print the rules card' if one else 'Print rules cards'
    read_label = 'Read both sides of the rules card' if one else f'Read all {total} rules cards here'
    directions = ('Cut around the pair and fold it in half. Set the rules card and both jokers aside before playing.'
                  if one else 'Cut out each pair and fold it in half. Keep these cards out of play.')
    images = zip(('sample-2','sample-3','rules-1a'), [*entry['samples'], 'Rules · 1A'])
    examples = ''.join(
        f'<a href="{url(g)}{key}.webp"><img loading="lazy" width="600" height="840" '
        f'src="{url(g)}{key}.webp" alt=""><span>{e(label)} ↗</span></a>'
        for key, label in images)
    sections = []
    for i, side in enumerate(entry['sides']):
        number = str(i // 2 + 1) + 'AB'[i % 2]
        blocks = ''.join(
            f'<h4>{e(h)}{" (continued)" if j == 0 and side["continued"] else ""}</h4><p>{e(t)}</p>'
            for j, (h,t) in enumerate(side['blocks']))
        sections.append(f'<article><h3>Card {number}</h3>{blocks}</article>')
    return f"""<section class="wide cg-inserts" id="rule-cards">
      <div class="cg-spread">{examples}</div>
      <div class="cg-handbook"><small>Illustrated edition · {count}</small>
      <h2>Rules for the table</h2>
      <p>Print single-sided at 100% on US Letter. {directions}</p>
      <div class="cg-links"><a class="button ink" href="{url(g)}rule-cards.pdf">{print_label} (PDF) ↓</a></div></div>
      <details><summary>{read_label}</summary><div class="cg-rule-grid">{''.join(sections)}</div></details>
    </section>"""


def detail(g):
    deck = 'suits' in g
    four = g.get('suits') == 4
    anchor = 'four-suit' if four else 'decks' if deck else 'games'
    heading = g['title']
    meta = [str(g['count'])+' cards']
    if four:
        heading = g['series']
        meta += ['4 suits', '2 jokers']
        label = 'Four-suit playing cards · ' + g['style']
        intro = 'Play with a standard deck'
        copy = ('Set the jokers aside to play with 52 cards. Pick a game below and open its rules. '
                'You can use this deck for each one.')
        choices = [x for x in GAMES if x.get('standard')]
        offset = next(i for i, deck in enumerate(FOUR_SUIT) if deck['code'] == g['code'])
        related = [choices[(offset + i) % len(choices)] for i in range(3)]
        more = 'Games to try with this deck'
        action = '<a href="#play">Find a game ↓</a>'
    elif deck:
        meta += [str(g['suits'])+' suits', '13 ranks per suit']
        label = 'Multi-suit playing cards'
        intro = 'Choose a deck for your table'
        copy = ('Use every suit for games that need a larger deck, or sort out complete suits to play with fewer cards. '
                'Each suit has an ace, the numbers two through ten, a jack, a queen and a king.')
        related = [x for x in DECKS if x['suits']==g['suits'] and x!=g]
        more = 'Other editions with the same suits'
        action = ''
    else:
        meta += [g['players']+' players',g['mode']]
        if g['minutes']:
            meta.append(g['minutes'])
        label = g['series'] + ' · ' + g['style']
        intro = 'Your first game'
        copy = e(g['play'])
        if g['extra']:
            copy += f"</p><p><b>Bring to the table</b> · {e(g['extra'])}."
        related = [x for x in GAMES if x['mode']==g['mode'] and x!=g][:3]
        more = 'More games for your table'
        action = f'<a href="{url(g)}rules.pdf">Read the rules (PDF) ↓</a>'
    note = 'MakePlayingCards lists current prices, printing options and shipping.'
    if not deck:
        inserts = len(INSERTS[g['slug']]['sides']) // 2
        action += '<a href="#rule-cards">Rules card ↓</a>' if inserts == 1 else '<a href="#rule-cards">Rules cards ↓</a>'
        if inserts == 1:
            note = 'This illustrated deck includes 52 playing cards, two jokers and one double-sided rules card. You can also play with any standard 52-card deck.'
        elif illustrated_mpc.is_live(g):
            note = f'This illustrated edition includes {inserts} double-sided rules cards. Set them aside before playing.'
        else:
            total = g['count'] + inserts
            note = (f'The artwork shown previews the {total}-card illustrated edition. '
                    'MPC still sells the original edition. Print the new rules cards below.')
    if url(g)==MATCH:
        copy += (f'</p><p>Looking for the collectible set? <a href="{ARENA}">Browse AR3NA Three Lanes</a>. '
                 'Match Point is a standalone game with 108 play cards.')
    gallery = ''
    buy = 'Buy on MPC ↗'
    if four:
        if g['style'] == 'Full-art preview':
            note = 'The full-art edition shown here is coming soon.'
            if g['shop']:
                note += ' The original edition on MPC has different artwork.'
                buy = 'Original edition on MPC ↗'
        cards = ''.join(
            f'<a href="{src}"><img src="{src}" width="500" height="700" loading="lazy" alt="{e(heading)} — {side}">'
            f'<span>{side} ↗</span></a>'
            for src,side in zip(pictures(g)[2:], ['Queen of hearts','Seven of diamonds','King of clubs','Red joker']))
        gallery = f'<section class="wide cg-samples"><h2>Inside the deck</h2><div>{cards}</div></section>'
    store = (f'<a class="button ink" href="{g["shop"]}" rel="noopener noreferrer" target="_blank">{buy}</a>'
             if g['shop'] else '')
    art = ''.join(f'<a href="{img}"><img src="{img}" alt="{e(heading)} — {side}"></a>'
                  for img,side in zip(pictures(g),['back', 'ace of spades'] if four else ['ace preview'] if deck else g['art']))
    return f"""<div class="cg-links"><a href="{PATH}#{anchor}">← All {'four-suit decks' if four else 'playing decks' if deck else 'games'}</a>
    <a href="/tabletop/">Tabletop &amp; toys</a></div>
    <section class="cg-product wide">
    <div class="cg-display {'cg-deck' if deck and not four else ''}">{art}</div>
    <div class="cg-info"><small>{e(label)}</small><h1>{e(heading)}</h1>
    <div class="cg-facts">{''.join('<span>'+e(s)+'</span>' for s in meta)}</div>
    <p>{e(pitch(g))}</p><div class="cg-links">
    {store}{action}</div>
    <p class="cg-note">{note}</p></div></section>{gallery}
    <section class="cg-start"{' id="play"' if four else ''}><h2>{intro}</h2><p>{copy}</p></section>
{("    " + rule_cards(g)) if not deck else ""}
    <section class="wide"><h2>{more}</h2><ul class="cg-grid cg-three">
    {''.join(tile(x,i) for i,x in enumerate(related))}</ul></section>"""


def rule(c):
    if 'stats' in c:
        return ' · '.join(f'{t} {v}' for t,v in zip(['Drive','Touch','Force'],c['stats']))
    return f"{c['stance']} · Base {c['base']} · {c['rules']}"


def card(c):
    cid = c['id']
    starters = [f'{k} ×{v}' for k,v in c['starters'].items()]
    pack = [s for s in c['boosters'] if s != 'Series 01']
    source = ' · '.join(starters) or 'Booster only'
    finish = ' · Holo' if 'stats' in c else ''
    text = e(rule(c))
    img = f'{ARENA}cards/{cid}.webp'
    return f"""<li data-item id="{cid}" data-kind="{c['type']}" data-stance="{c.get('stance','')}"
      data-source="{'|'.join([*c['starters'],*c['boosters']] + ([] if starters else ['Booster only']))}"
      data-search="{' '.join(c['boosters'])}">
      <a class="cg-card" data-zoom href="{img}" aria-label="Enlarge {cid} {e(c['name'])}">
      <img src="{img}" width="585" height="797" loading="lazy" alt="{cid} {e(c['name'])}"></a>
      <div class="cg-caption"><small>{cid} · {c['type']}</small><strong>{e(c['name'])}</strong>
      <p>{text}</p><span>{source}</span><span>Series 01 · {' · '.join(pack)}{finish}</span></div></li>"""


def arena_product(p):
    name, kind = p['name'], p['kind']
    starter = kind == 'Starter deck'
    label = '60 cards · One player' if starter else '8 cards · One holo athlete'
    art = [ARENA + f for f in p['art']]
    visual = fan(art) if starter else f'<img class="tl-wrapper" src="{art[0]}" width="414" height="780" alt="{name} booster pack">'
    return f"""<article class="tl-item" id="{p['slug']}">
      <div class="tl-pack">{visual}</div><div class="tl-copy">
      <small>{label}</small><h3>{name} {kind.lower()}</h3><p>{e(p['description'])}</p>
      <div class="cg-links"><a class="button" href="{p['shop']}">Buy {name} · ${p['price']}</a>
      <a href="#gallery" data-pool="{name}">See eligible cards ↓</a></div></div></article>"""


def arena():
    controls = filters('Card name, ID or effect', [
        ('kind','Type','All types',list(Counter(c['type'] for c in CARDS))),
        ('source','Starter or booster','All cards',['Signal','Foundry','Series 01','Fast Break','Trap Line','Booster only']),
        ('stance','Stance','All stances',['Drive','Touch','Force'])],len(CARDS),'cards')
    return f"""<div class="cg-links"><a href="{PATH}">← Card games &amp; decks</a>
    <a href="/games/ar3na/">AR3NA All-Stars</a><a href="{MATCH}">Match Point · Fixed deck</a></div>
    <section class="cg-lead cg-night wide"><div>
    <small>Trading card game · Series 01 · 2 players</small><h1>AR3NA<br>Three Lanes</h1>
    <p>Pick three athletes. Read your rival’s next move in Stock Battle, Magic Soccer or Capture the Flag.</p>
    <div class="cg-links"><a href="#starters">Shop starters ↓</a><a href="#boosters">Shop boosters ↓</a>
    <a href="#play-guide">Rules &amp; court ↓</a><a href="#gallery">All {len(CARDS)} cards ↓</a></div></div>
    {fan([ARENA+'cards/F05.webp',ARENA+'cards/F03.webp',ARENA+'cards/F01.webp'])}</section>
    <section class="wide tl-shop" id="starters"><h2>Choose a starter deck</h2>
    <p>Each player needs one 60-card deck. For a first match, try Signal against Foundry. Each starter includes three athletes and three copies of 19 action cards. You can play all three modes with just the two decks.</p>
    <div class="tl-row">{''.join(arena_product(p) for p in PRODUCTS if p['kind']=='Starter deck')}</div></section>
    <section class="wide tl-shop" id="boosters"><h2>Booster packs</h2>
    <p>Each optional pack adds seven full-color action cards and one holographic athlete. All eight cards are different within a pack. Cards can repeat across packs. The featured athletes are examples.</p>
    <div class="tl-row tl-three">{''.join(arena_product(p) for p in PRODUCTS if p['kind']=='Booster')}</div>
    <p class="tl-note">Prices in USD. DrunkYetiStudio on QPMN handles printing and checkout. Check shipping and taxes there.</p></section>
    <section class="wide tl-guide" id="play-guide"><div><small>Play a match</small><h2>Three lanes, 24 beats</h2>
    <p>Set an athlete in each lane. Choose a card and a lane in secret, then reveal together. The athlete you just used rests next beat. Will your rival see the opening?</p>
    <p>Use paper and a pencil or counters to track the match. The rules include all three modes, a scoring example and a match clock.</p></div>
    <div class="cg-links"><a href="{ARENA}rules.pdf">Read the rules (PDF)</a>
    <a href="{ARENA}court.pdf">Print the court (PDF)</a>
    <a href="{ARENA}checklist.csv" download>Download the card checklist (CSV) ↓</a></div></section>
    <section class="cg-group wide cg-archive" id="gallery"><h2>Card gallery</h2><p>Select a card to enlarge it. The × count shows copies in a starter. Holo marks the holographic athlete slot in a booster.</p>{controls}
    <ul class="cg-grid">{''.join(card(c) for c in CARDS)}</ul></section>
    <dialog aria-label="Enlarged card"><button type="button" data-close>Close ×</button>
    <img src="{ARENA}cards/F01.webp" alt="Fire Drive Red"><div><button type="button" data-prev>← Previous</button>
    <a data-link href="#gallery">Card link</a><button type="button" data-next>Next →</button></div></dialog>"""


def rift(manifest):
    starters = [p for p in manifest['products'] if 'starter' in p['kind']]
    entries = ''.join(f"""<li><a class="cg-tile" href="/tabletop/#product-{p['product_id']}">
      <div class="cg-art {PALETTES[i%5]}"><img alt="" src="{p['image']}"></div>
      <div class="cg-caption"><small>{e(p['kind'])}</small><strong>{e(p['cover'])} →</strong></div></a></li>"""
        for i,p in enumerate(starters))
    return f"""<div class="cg-links"><a href="{PATH}">← Card games &amp; decks</a>
    <a href="/tabletop/#shop">All Riftbreak products</a></div>
    <section class="cg-lead wide"><div><small>Yeti Crossroads · Series 1</small><h1>Riftbreak</h1>
    <p>Bring a crew from across the studio’s worlds into a five-round battle. Play Crew and Tactic cards across three lanes and race to eight points.</p>
    <div class="cg-links"><a href="/tabletop/#card-gallery">Explore all {manifest['card_count']} cards →</a>
    <a href="/tabletop/#how-to-play">Quick start →</a></div></div>
    {fan(['/assets/tabletop/cards/YC-'+i+'.webp' for i in ['013','001','032']])}</section>
    <section class="wide"><h2>Start with a 24-card deck</h2><ul class="cg-grid">{entries}</ul>
    <p>Expand your deck with an eight-card booster, or pick a fixed set to know exactly which cards you’ll receive.
    <a href="/tabletop/#shop">Browse printed packs →</a></p></section>"""


def build(page, write, manifest):
    validate()
    # Keep offline builds deterministic. Only the existing catalog refresh checks MPC.
    if os.getenv('GITHUB_WORKFLOW') == 'Daily website content refresh':
        changed = illustrated_mpc.activate(GAMES)
        changed += full_art_mpc.activate(FOUR_SUIT)
        if changed:
            validate()
            write(PATH[1:] + 'catalog.json', json.dumps(CATALOG, ensure_ascii=False, indent=2) + '\n')
    urls = []
    def emit(path, title, description, body, image, typ='CollectionPage', entries=None):
        schema = {'@context':'https://schema.org','@type':typ,'name':title,'url':SITE+path,
                  'description':description,'image':SITE+image}
        if entries:
            schema['mainEntity']={'@type':'ItemList','numberOfItems':len(entries),
                'itemListElement':[{'@type':'ListItem','position':i,'name':name,'url':SITE+dest}
                    for i,(name,dest) in enumerate(entries,1)]}
        out = page(path,title,description,body,schema,image=image)
        marker = '<main id="main">'
        out = out[:out.index(marker)+len(marker)] + body + out[out.index('</main>'):]
        out = out.replace('class="studio-page"', 'class="studio-page cg-page"',1)
        assets = CSS + (JS if path in (PATH, ARENA) else '')
        if path in BY_URL and BY_URL[path].get('suits') == 4:
            assets += f'<link rel="stylesheet" href="{PATH}full-art.css">'
        if path in BY_URL and 'suits' not in BY_URL[path]:
            assets += f'<link rel="stylesheet" href="{PATH}rule-cards.css">'
        if path == ARENA:
            # Returning visitors may have the old gallery cached at the same URL.
            for filename in ('cards.css', 'cards.js'):
                version = sha256((ROOT / PATH[1:] / filename).read_bytes()).hexdigest()[:12]
                assets = assets.replace(filename + '"', filename + '?v=' + version + '"')
        out = out.replace('</head>', toys.CSS + assets + '</head>')
        write(path[1:]+'index.html',out)
        urls.append(path)
    emit(PATH,'Card games & decks','Shop illustrated games, themed four-suit playing cards and decks with five to ten suits. Filter by players or suits and read the rules.',
         collection(),pictures(GAMES[0])[0],entries=[(g['title'],url(g)) for g in CATALOG])
    for g in CATALOG:
        title = g['title'] + ('' if 'suits' in g else ' — ' + g['series'])
        emit(url(g),title,pitch(g),detail(g),pictures(g)[1 if g.get('suits') == 4 else 0],'Product' if 'suits' in g else 'Game')
    emit(ARENA,'AR3NA Three Lanes · Starters, boosters & card gallery','Shop the Signal and Foundry starter decks and three AR3NA booster packs. Get the rules, print the court and browse all 50 cards.',
         arena(),ARENA+'cards/F01.webp',entries=[(c['name'],ARENA+'#'+c['id']) for c in CARDS])
    emit(RIFT,'Yeti Crossroads · Riftbreak','Choose a starter deck, see booster packs and browse every Riftbreak Series 1 card.',rift(manifest),'/assets/tabletop/cards/YC-001.webp','Game')
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(['ID','Card','Type','Stats or effect','Signal copies','Foundry copies','Series 01 slot','Fast Break slot','Trap Line slot','Booster finish','Gallery'])
    for c in CARDS:
        writer.writerow([c['id'],c['name'],c['type'],rule(c),*[c['starters'].get(k,0) for k in ('Signal','Foundry')],
            *[c['boosters'].get(k,'') for k in ('Series 01','Fast Break','Trap Line')],
            'Holographic' if 'stats' in c else 'Full color',SITE+ARENA+'#'+c['id']])
    write(ARENA[1:]+'checklist.csv',out.getvalue())
    return urls
