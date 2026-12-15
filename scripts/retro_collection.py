"""Render the studio's compact console games from the verified release manifest."""
import json
import retro_maker
from html import escape as E
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'roms' / 'retro'
PATH = '/roms/retro/'
TITLE = 'Retro collection'
INTRO = 'Play all 16 three-round challenges in your browser. Choose an N64, SNES or Genesis version below, or download the original ROMs.'
GAMES = json.loads((ROOT / 'catalog.json').read_bytes())
BY_PAGE = {'/games/' + item['slug'] + '/': item for item in GAMES}
SYSTEMS = [('z64', 'N64', 'n64'), ('sfc', 'SNES', 'snes'), ('md', 'Genesis', 'genesis')]
BANNER = (f'<aside class="wide port-call"><div><strong>Retro collection · 48 ROMs</strong>'
          '<p>Play all 48 N64, SNES and Genesis editions in your browser.</p></div>'
          f'<a href="{PATH}">Browse all 16 games →</a></aside>')


def product_link(url):
    if url not in BY_PAGE:
        return ''
    item = BY_PAGE[url]
    return (f'<section class="callout"><h2>Retro edition · {E(item["sub"].title())}</h2>'
            f'<p>{E(item["description"])}</p><p><a href="{PATH}#{item["slug"]}">'
            'Get the N64, SNES or Genesis ROM</a></p></section>')


def pack(kind, title):
    name = 'drunk-yeti-' + kind + '.zip'
    kb = round((ROOT / name).stat().st_size / 1024)
    return f'<a href="{PATH}{name}" download>↓ {title}<small>ZIP · {kb} KB</small></a>'


def card(idx, item):
    name, slug, files = E(item['name']), item['slug'], item['files']
    image = PATH + files['sfc']['image']
    buttons = ''.join(
        f'<a href="{PATH}{files[ext]["path"]}" aria-label="Download {name} for {system}" '
        f'download>{system}<small>.{ext}</small></a>' for ext, system, folder in SYSTEMS)
    plays = ''.join(
        f'<a href="{PATH}play/?game={slug}&amp;system={ext}" aria-label="Play {name} for {system} in browser">'
        f'▶ {system}</a>' for ext, system, folder in SYSTEMS)
    views = ''.join(
        f'<a href="{PATH}{files[ext]["image"]}" data-system="{system}" '
        f'aria-label="View {system} screenshot of {name}"'
        + (' aria-current="true"' if ext == 'sfc' else '') + f'>{system}</a>'
        for ext, system, folder in SYSTEMS)
    return f"""
    <article class="port" id="{slug}" aria-labelledby="{slug}-title" style="--label:#{item['accent']}">
      <div class="port-display">
        <div class="port-info"><span>№ {idx:02d} / {E(item['genre'])}</span><span>{E(item['sub'])}</span></div>
        <a class="screen" href="{image}"><img src="{image}" width="256" height="224"
           alt="{name} on SNES" loading="lazy"></a>
        <div class="port-views"><span>Screen</span>{views}</div>
      </div>
      <div class="port-text">
        <h2 id="{slug}-title"><a href="/games/{slug}/">{name}</a></h2>
        <p>{E(item['description'])}</p>
        <details><summary>How to play</summary><p>{E(item['controls'])}</p>
          <p>On SNES use A and X for the two actions.</p></details>
        <div class="play-label">Play in browser</div><div class="port-plays">{plays}</div>
        <div class="play-label">Download ROM</div><div class="port-downloads">{buttons}</div>
      </div>
    </article>"""


def build(page, write, origin):
    games = ''.join(card(i, item) for i, item in enumerate(GAMES, 1))
    bundles = pack('retro-collection', 'All 48 ROMs') + ''.join(pack(folder, label) for _, label, folder in SYSTEMS)
    body = f"""
    <section class="wide packs" aria-labelledby="get-packs">
      <div class="pack-top"><h2 id="get-packs">Download a pack</h2>
        <a href="/roms/">Play Game Boy &amp; NES in your browser →</a></div>
      <div class="pack-links">{bundles}</div>
      <details><summary>Emulators, controls and play guide</summary>
       <p>Choose a Play button to run a game in your browser. Use the arrow keys, Z, X and Enter or the on-screen controls.
       The player runs these studio cartridges only. Sound cues are recreated in the browser.</p>
       <p>Extract the ZIP and load a ROM in an emulator for that console. We tested the full collection
       in ParaLLEl N64 with Angrylion (.z64), Snes9x (.sfc) and Genesis Plus GX (.md).
       We haven’t tested on physical consoles.</p>
       <p>Use controller one and the D-pad. Press Start to play, pause or retry a round.
       N64 and Genesis use A and B. On SNES use A and X. Progress lasts for the session.</p>
       <p><a href="{PATH}play-guide.txt" download>Download the play guide</a> ·
       <a href="{PATH}catalog.json" download>Get the SHA-256 file list</a></p>
      </details>
    </section>
    <section class="wide port-library" aria-label="Individual games">
      <div class="port-tools" hidden>
       <label for="filter-ports">Find a game</label>
       <input type="search" id="filter-ports" placeholder="Search by name or genre" autocomplete="off">
       <output aria-live="polite" for="filter-ports">16 games</output>
       <button type="button" hidden>Clear</button>
      </div>
      <div class="port-grid">{games}</div>
    </section>
    {retro_maker.CALLOUT}
    <dialog class="port-zoom" aria-label="Emulator screenshot"><form method="dialog">
      <button>Close ×</button></form><img alt=""><p></p></dialog>
    <script src="{PATH}library.js" defer></script>"""
    schema = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': TITLE, 'description': INTRO,
              'url': origin + PATH, 'hasPart': [
                  {'@type': 'VideoGame', 'name': g['name'] + ' · Retro edition',
                   'description': g['description'], 'url': origin + PATH + '#' + g['slug'],
                   'gamePlatform': ['Nintendo 64', 'Super Nintendo', 'Sega Genesis'],
                   'potentialAction': [{'@type': 'PlayAction', 'target': origin + PATH + 'play/?game=' + g['slug'] + '&system=' + ext} for ext in g['files']],
                   'downloadUrl': [origin + PATH + f['path'] for f in g['files'].values()],
                   'screenshot': [origin + PATH + f['image'] for f in g['files'].values()]}
                  for g in GAMES]}
    html = page(PATH, TITLE, INTRO, body, schema, image=PATH + GAMES[0]['files']['sfc']['image'])
    html = html.replace('</head>', f'<link rel="stylesheet" href="{PATH}library.css"></head>')
    write('roms/retro/index.html', html)
    return PATH
