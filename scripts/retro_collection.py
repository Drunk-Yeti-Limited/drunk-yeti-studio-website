"""Generate platform indexes, cards and schema from the verified public manifest."""
from html import escape as E
import json
from pathlib import Path
import retro_maker

ROOT = Path(__file__).resolve().parents[1] / 'roms' / 'retro'
PATH = '/roms/retro/'
TITLE = 'Retro arcade'
INTRO = '16 games on nine consoles. Jump into any edition, compare real emulator screenshots or download the ROMs.'
GAMES = json.loads((ROOT / 'catalog.json').read_bytes())
BY_PAGE = {'/games/' + game['slug'] + '/': game for game in GAMES}
SYSTEMS = [
    ('z64', 'Nintendo 64', 'n64', 'Choose an eight-stage 3D campaign or the classic arcade game. In 3D, Z changes the view.'),
    ('sfc', 'Super Nintendo', 'snes', 'Mode 7 rotation and zoom. Hold L or R to turn the playfield and press Select to zoom.'),
    ('md', 'Sega Genesis', 'genesis', 'Animated line scrolling bends the playfield while the score stays fixed. Use A or C and B.'),
    ('exe', 'PlayStation', 'ps1', 'In 3D, use Cross for A, Circle for B, Square for L and Triangle to change the view. Open PS-X EXE files in a PS1 emulator.'),
    ('gg', 'Game Gear', 'game-gear', '160 × 144 color display with a compact scoreboard. Use buttons 1 and 2.'),
    ('gba', 'Game Boy Advance', 'gba', '240 × 160 bitmap graphics. Use A and B.'),
    ('sms', 'Master System', 'master-system', '256 × 192 display. Use the console Pause button to begin and 1 and 2 for actions.'),
    ('gb', 'Game Boy', 'game-boy', 'Four shades, compact sprites and a 160 × 144 display.'),
    ('gbc', 'Game Boy Color', 'game-boy-color', 'Eight color palettes and a compact 160 × 144 display.'),
]
ALIASES = dict(z64='N64', sfc='SNES Mode 7', md='Mega Drive Genesis', exe='PSX PS1', gg='GG', gba='GBA', sms='SMS', gb='GB DMG', gbc='GBC')
CAMPAIGNS = ('both', '3D campaigns', '3d', 'Each single-player campaign has eight stages on Nintendo 64 and PlayStation. Choose a stage, learn it in Practice or chase a high score on Expert.')
LINKS = f'<a href="{PATH}3d/">3D campaigns</a>' + ''.join(f'<a href="{PATH}{folder}/">{name}</a>' for _,name,folder,_ in SYSTEMS)
BANNER = f"""<section class="wide port-call"><div><strong>16 games · 144 console editions</strong>
<p>Play in the browser or download a ROM. Explore 16 eight-stage 3D campaigns on Nintendo 64 and PlayStation.</p>
<p class="arc-links">{LINKS}</p></div><a href="{PATH}">Open retro arcade →</a></section>"""


def product_link(url):
    if url not in BY_PAGE:
        return ''
    g = BY_PAGE[url]
    return (f'<section class="callout"><h2>Retro edition · {E(g["sub"].title())}</h2>'
            f'<p>{E(g["description"])} </p>'
            f'<p><a href="{PATH}3d/#{g["slug"]}">Play {E(g["course"]["name"])} in 3D</a> · 8 stages on N64 and PS1</p>'
            f'<p><a href="{PATH}#{g["slug"]}">Play or download all nine console versions →</a></p></section>')


def pack(folder, title):
    name = 'drunk-yeti-' + folder + '.zip'
    kb = round((ROOT / name).stat().st_size / 1024)
    return f'<a href="{PATH}{name}" download>{title}<small>ZIP · {kb:,} KB ↓</small></a>'


def versions(g, platforms):
    for ext, name, folder, feature in platforms:
        entry = g['files'][ext]
        for three in ([True, False] if 'three' in entry else [False]):
            if len(platforms) == 2 and not three:
                continue
            f = entry['three'] if three else entry
            key = ext + ('-3d' if three else '')
            variant = (' · 3D' if three else ' · Arcade') if 'three' in entry else ''
            mode = '&mode=arcade' if not three and 'three' in entry else ''
            url = PATH + 'play/?game=' + g['slug'] + '&system=' + ext + mode
            if three:
                note = g['course']['name'] + ' · ' + g['course']['help']
            else:
                note = g['description']
            yield key, name + variant, f, url, note, feature


def card(i, g, platforms):
    name,slug = E(g['name']),g['slug']
    choices = list(versions(g, platforms))
    options, panes = '', ''
    for key,label,f,url,note,feature in choices:
        options += f'<option value="{key}">{label}</option>'
        image = PATH + f['image']
        suffix = 'PS1 ZIP' if key.startswith('exe') else '.' + key.split('-')[0]
        alt = E(f'{g["name"]} on {label}')
        controls = g['controls']
        stages = ''
        if key.endswith('-3d'):
            controls = g['course']['keys']
            links = ''.join(f'<li><a href="{E(url)}&amp;stage={j}">{E(stage)}</a></li>' for j,stage in enumerate(g['course']['levels'], 1))
            stages = f'<details><summary>Choose a stage · 8</summary><ol>{links}</ol></details>'
        panes += f"""
          <section class="arc-edition" data-build="{key}">
            <h3>{label}</h3>
            <a href="{image}" class="arc-shot" aria-label="Enlarge {alt}"><img src="{image}" alt="{alt}" loading="lazy" width="320" height="240"><span>Screenshot ↗</span></a>
            <div class="arc-buttons"><a href="{E(url)}" aria-label="Play {alt}">▶ Play</a>
            <a href="{PATH}{f['path']}" download aria-label="Download {alt}">↓ {suffix}</a></div>
            <p>{E(note)}</p><details><summary>Controls and features</summary><p>{E(controls)} {E(feature)}</p></details>{stages}
          </section>"""
    return f"""<article class="arc-game" id="{slug}" data-text="{name} {E(g['genre'])} {E(g['sub'])} {E(g['course']['name'])} {E(' '.join(g['course']['levels']))}">
        <div class="arc-kicker"><span>{i:02d} / {E(g['genre'])}</span><span>{E(g['sub'])}</span></div>
        <h2><a href="/games/{slug}/">{name}</a></h2>
        <select hidden aria-label="Choose edition of {name}">{options}</select>{panes}</article>"""


def build(page, write, origin):
    packs = pack('3d-campaigns','All 32 campaigns') + pack('retro-collection','Complete collection') + ''.join(pack(folder,name) for _,name,folder,_ in SYSTEMS)
    urls = []
    for platform in [None,CAMPAIGNS,*SYSTEMS]:
        is3d = platform == CAMPAIGNS
        platforms = [p for p in SYSTEMS if p[0] in ('z64','exe')] if is3d else ([platform] if platform else SYSTEMS)
        path = PATH + (platform[2]+'/' if platform else '')
        title = platform[1]+' arcade' if platform else TITLE
        intro = 'Play all 16 games in your browser or download the files. '+platform[3] if platform else INTRO
        if is3d:
            title = '3D campaigns'
        featured = ''
        if is3d:
            featured = f'<p class="arc-systems"><a href="{PATH}drunk-yeti-3d-campaigns.zip" download>Download all 32 builds ↓</a><a href="{PATH}play-guide.txt">Controls and stage guide</a></p>'
        cover = next(versions(GAMES[0],platforms))[2]['image']
        options = ''.join(f'<option value="{key}">{label}</option>' for key,label,*_ in versions(GAMES[0],platforms))
        cards = ''.join(card(i,g,platforms) for i,g in enumerate(GAMES,1))
        body = f"""
        <div class="wide arcade">
          <nav aria-label="Browse by console" class="arc-systems"><a href="{PATH}">All consoles</a>{LINKS}</nav>{featured}
          <details class="arc-packs"><summary>Download all games or choose a console pack</summary>
            <div class="arc-pack-grid">{packs}</div>
            <p>The full ZIP includes 144 arcade ROMs and 32 additional 3D games. N64 and PlayStation packs include both modes. Files marked .3d are the extra campaigns. Open PS-X EXE files in a PS1 emulator.</p>
            <p>Tested in ParaLLEl N64, Snes9x, Genesis Plus GX, mGBA and PCSX-ReARMed. Physical consoles are untested. Browser versions use the same game logic with web graphics and audio. Timing can differ.</p>
            <p><a href="{PATH}play-guide.txt">Read the controls</a> · <a href="{PATH}drunk-yeti-3d-original.zip" download>Original three-course games (archive)</a> · <a href="{PATH}catalog.json">File checksums</a> · <a href="/roms/">Original NES and Game Boy games</a></p>
          </details>
          <div class="arc-tools" hidden>
            <label>Find a game<input type="search" id="arc-filter" placeholder="Title, stage or genre"></label>
            <label>Show edition<select id="arc-choose">{options}</select></label>
            <output aria-live="polite">16 games</output><button type="button">Reset</button>
          </div>
          <div class="arc-grid">{cards}</div>
          <p class="arc-empty" hidden>No matching games. Try another title or reset the filter.</p>
          <a href="#main" class="arc-top">Back to the top ↑</a>
          <dialog class="arc-zoom" aria-label="Emulator screenshot"><form method="dialog"><button>Close ×</button></form><img alt=""><p></p></dialog>
        </div>{retro_maker.CALLOUT}<script src="{PATH}library.js?v=9" defer></script>"""
        if platform:
            body = body.replace(f'href="{path}"',f'href="{path}" aria-current="page"',1)
        else:
            body = body.replace(f'href="{PATH}"',f'href="{PATH}" aria-current="page"',1)
        items = []
        for g in GAMES:
            picks = list(versions(g,platforms))
            items.append({'@type':'VideoGame','name':g['name'],'description':g['course']['help'] if is3d else g['description'],
                'url':origin+path+'#'+g['slug'],'gamePlatform':[platform[1] for platform in platforms],
                'screenshot':[origin+PATH+p[2]['image'] for p in picks],
                'downloadUrl':[origin+PATH+p[2]['path'] for p in picks],
                'potentialAction':[{'@type':'PlayAction','target':origin+p[3]} for p in picks]})
        schema={'@context':'https://schema.org','@type':'CollectionPage','url':origin+path,'name':title,'description':intro,'hasPart':items}
        html=page(path,title,intro,body,schema,image=PATH+cover)
        html=html.replace('</head>', f'<link rel="stylesheet" href="{PATH}library.css?v=9"></head>')
        write(path.strip('/')+'/index.html', html)
        urls.append(path)
    return urls
