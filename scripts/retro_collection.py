"""Generate platform indexes, cards and schema from the verified public manifest."""
from html import escape as E
import json
from pathlib import Path
import retro_maker
import genesis_games
import rom_releases
import flipper_riot

ROOT = Path(__file__).resolve().parents[1] / 'roms' / 'retro'
PATH = '/roms/retro/'
TITLE = 'Retro arcade'
INTRO = 'Explore 16 featured games on nine consoles. Open 3D campaigns for local multiplayer, or try 60 more games in Studio ports.'
GAMES = json.loads((ROOT / 'catalog.json').read_bytes())
SHORTS = json.loads((ROOT / 'brands/catalog.json').read_bytes())
BY_PAGE = {'/games/' + game['slug'] + '/': game for game in GAMES}
SYSTEMS = [
    ('z64', 'Nintendo 64', 'n64', 'Choose an eight-stage 3D campaign or the classic arcade game. In 3D, Z changes the view.'),
    ('sfc', 'Super Nintendo', 'snes', 'Use L or R for Mode 7 rotation and Select to zoom. Hold L and R to reset. In the browser use Q, E and C.'),
    ('md', 'Sega Genesis', 'genesis', 'New sprites sit over a separate backdrop. Some scenes use hardware line scrolling. Use A or C for the first action and B for the second.'),
    ('exe', 'PlayStation', 'ps1', 'In 3D, use Cross for A, Circle for B, Square for L and Triangle to change the view. Open PS-X EXE files in a PS1 emulator.'),
    ('gg', 'Game Gear', 'game-gear', '160 × 144 color display with a compact scoreboard. Use buttons 1 and 2.'),
    ('gba', 'Game Boy Advance', 'gba', 'Play at 240 × 160 with shaded sprites and a separate tiled background. Use A and B.'),
    ('sms', 'Master System', 'master-system', '256 × 192 display. Use the console Pause button to begin and 1 and 2 for actions.'),
    ('gb', 'Game Boy', 'game-boy', 'Four shades, compact sprites and a 160 × 144 display.'),
    ('gbc', 'Game Boy Color', 'game-boy-color', 'Eight color palettes and a compact 160 × 144 display.'),
]
ALIASES = dict(z64='N64', sfc='SNES Mode 7', md='Mega Drive Genesis', exe='PSX PS1', gg='GG', gba='GBA', sms='SMS', gb='GB DMG', gbc='GBC')
CAMPAIGNS = ('both', '3D campaigns', '3d', 'Play a quick match or an eight-stage solo campaign. Twelve games support local multiplayer. Each PlayStation game features an instrumental by A Rocket’s Intensity.')
LINKS = f'<a href="{PATH}full/">Genesis originals</a><a href="{PATH}brands/">Studio ports</a><a href="{PATH}3d/">3D campaigns</a>' + ''.join(f'<a href="{PATH}{folder}/">{name}</a>' for _,name,folder,_ in SYSTEMS)
BANNER = f"""<section class="wide port-call"><div><strong>16 games · 144 console editions</strong>
<p>Play in the browser or download a ROM. Try local multiplayer and 3D campaigns on N64 and PlayStation, plus 60 more titles in Studio ports.</p>
<p class="arc-links"><a href="{PATH}flipper-riot/">Flipper Riot · Browser game</a>{LINKS}</p></div><a href="{PATH}">Open retro arcade →</a></section>"""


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
        image = PATH + f['image'] + ('?v='+f['imageSha256'][:10] if 'imageSha256' in f else '')
        suffix = 'PS1 ZIP' if key.startswith('exe') else '.' + key.split('-')[0]
        alt = E(f'{g["name"]} on {label}')
        controls = g.get('guide',g['controls'])
        stages = ''
        if key.endswith('-3d'):
            controls = g['course']['keys']
            links = ''.join(f'<li><a href="{E(url)}&amp;stage={j}">{E(stage)}</a></li>' for j,stage in enumerate(g['course']['levels'], 1))
            c = g['course']
            music = f'<p>♫ {E(c["song"])} · A Rocket’s Intensity</p>' if key.startswith('exe') else ''
            modes = ''.join(f'<li><a href="{E(url)}&amp;match={j}">{E(m)}</a></li>' for j,m in enumerate(c['modes'],1))
            local = f'<p><a href="{E(url)}&amp;match=2">Play locally · {E(c["modes"][1])} →</a></p>' if len(c['modes'])>1 else ''
            stages = f'{local}<details><summary>Match rules and modes</summary><p>{E(c["how"])}</p><p>{E(" · ".join(c["rules"]))}</p><ul>{modes}</ul>{music}</details><details><summary>Solo campaign · 8 stages</summary><ol>{links}</ol></details>'
            note = c['how']
            controls = 'Solo campaign · ' + c['keys']
        panes += f"""
          <section class="arc-edition" data-build="{key}">
            <h3>{label}</h3>
            <a href="{image}" class="arc-shot" aria-label="Enlarge {alt}"><img src="{image}" alt="{alt}" loading="lazy" width="{240 if key=='gba' else 256 if key in ('md','sfc') else 320}" height="{160 if key=='gba' else 224 if key in ('md','sfc') else 240}"><span>Screenshot ↗</span></a>
            <div class="arc-buttons"><a href="{E(url)}" aria-label="Play {alt}">▶ Play</a>
            <a href="{PATH}{f['path']}" download aria-label="Download {alt}">↓ {suffix}</a></div>
            <p>{E(note)}</p><details><summary>Controls and features</summary><p>{E(controls)} {E(feature)}</p></details>{stages}
          </section>"""
    return f"""<article class="arc-game" id="{slug}" data-text="{name} {E(g['genre'])} {E(g['sub'])} {E(g['course']['name'])} {E(' '.join(g['course']['levels']))} {E(' '.join(g['course'].get('modes',[])))} {E(' '.join(g['course'].get('rules',[])))} {'multiplayer local' if len(g['course'].get('modes',[]))>1 else ''}">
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
        if is3d:
            featured += big_intro()
        elif not platform:
            featured += f'<p class="arc-systems"><strong>New arcade art</strong> <a href="{PATH}genesis/">Genesis</a> <a href="{PATH}snes/">Super Nintendo</a> <a href="{PATH}gba/">Game Boy Advance</a> <a href="{PATH}brands/">60 more games</a></p>'
        cover = next(versions(GAMES[0],platforms))[2]['image']
        options = ''.join(f'<option value="{key}">{label}</option>' for key,label,*_ in versions(GAMES[0],platforms))
        cards = ''.join(card(i,g,platforms) for i,g in enumerate(GAMES,1))
        body = f"""
        <div class="wide arcade"><p><a class="go" href="/roms/retro/releases/">Drunk Kitty Studio · 109 ROM releases →</a></p>
          <nav aria-label="Browse by console" class="arc-systems"><a href="{PATH}">All consoles</a>{LINKS}</nav>{featured}
          <details class="arc-packs"><summary>Download all games or choose a console pack</summary>
            <div class="arc-pack-grid">{packs}</div>
            <p>The featured ZIP includes 144 arcade ROMs and 32 additional 3D games. N64 and PlayStation packs include both modes. Files marked .3d are the extra campaigns. Open PS-X EXE files in a PS1 emulator.</p>
            <p>Tested in ParaLLEl N64, Snes9x, Genesis Plus GX, mGBA and PCSX-ReARMed. Physical consoles are untested. Browser versions use the same game logic with web graphics and audio. Timing can differ.</p>
            <p><a href="{PATH}play-guide.txt">Read the controls</a> · <a href="{PATH}drunk-yeti-3d-original.zip" download>Original three-course games (archive)</a> · <a href="{PATH}catalog.json">File checksums</a> · <a href="/roms/">Original NES and Game Boy games</a></p>
          </details>
          <p><a href="{PATH}flipper-riot/">Play Flipper Riot in your browser →</a> · <a href="{PATH}full/">{len(genesis_games.GAMES)} Genesis originals →</a> · <a href="{PATH}brands/">60 arcade adaptations on nine consoles →</a></p>
          <div class="arc-tools" hidden>
            <label>Find a game<input type="search" id="arc-filter" placeholder="Title, mode or genre"></label>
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
    urls.extend(genesis_games.render(page,write,origin))
    urls.append(flipper_riot.render(page,write,origin))
    urls.append(build_shorts(page,write,origin))
    urls.append(rom_releases.render(page,write,origin))
    return urls


def big_intro():
    return """<details class="arc-packs"><summary>Local multiplayer and controls</summary>
    <p>Choose a game, a mode and a rule. Player 1 uses arrows, Z, X and Q. Player 2 uses WASD, F, G and R. You can also connect two standard gamepads. On a console, press B at the title to choose a mode, L for a rule, then Start. On PlayStation use Circle and Square.</p>
    <p>Race in split screen, share a court or work together at the cannery. Schmuck Deluxe supports up to four people sharing one controller. These compact adaptations use local play. The original online services and account features are separate.</p></details>"""


def build_shorts(page,write,origin):
    path=PATH+'brands/'
    title='Studio ports'
    features={
        'md':'Two hardware planes keep the controls steady when the scenery moves. Use A or C and B.',
        'sfc':'Mode 7 rotation and zoom. Hold L or R to turn the playfield and press Select to zoom.',
        'gba':'Two tiled layers at 240 × 160. Use A and B.',
    }
    ordered=sorted([(ext,name,folder,features.get(ext,feature)) for ext,name,folder,feature in SYSTEMS],key=lambda row:row[0]!='md')
    intro='Play 60 compact arcade adaptations across nine consoles. The Genesis games based on the original projects have their own collection.'
    buttons=''.join(f'<a href="{path}shorts-{key}.zip" download>{name}<small>ZIP ↓</small></a>' for key,name in [('all','All 540 editions')]+[(folder,name) for _,name,folder,_ in ordered])
    options=''.join(f'<option value="{ext}">{name}</option>' for ext,name,_,_ in ordered)
    cards=[]
    for i,g in enumerate(SHORTS,1):
        c=card(i,{**g,'course':{'name':'','levels':[]}},ordered)
        c=c.replace('play/?game=', 'play/?collection=arcade&amp;game=')
        c=c.replace('Enlarge ','Open screenshot of ')
        c=c.replace(f'<a href="/games/{g["slug"]}/">{E(g["name"])}</a>',E(g['name']))
        c=c.replace('</h2>',f'</h2><p>{g["stages"]} stages · {E(g["guide"])}</p>' if g['stages']>1 else f'</h2><p>78-card deal · {E(g["guide"])}</p>')
        if g['slug']=='flipper-riot':
            c=c.replace('<select hidden',f'<p><a href="{flipper_riot.PATH}">Play Adventure Circuit and Arena Workshop in the browser →</a></p><select hidden',1)
        if g['slug']=='orbitbreak':
            c=c.replace('data-text="','data-text="Orbitbreak ',1)
        for _,slug,name,*_ in genesis_games.GAMES:
            if name==g['name'] or slug==g['slug'] or (slug=='bottled-tuesdays' and g['slug']=='bottle-tuesdays') or (slug=='mothlight-commons' and g['slug']=='moonlight-commons'):
                c=c.replace('<select hidden',f'<p><a href="{PATH}full/{slug}/">Play the Genesis edition based on the original game →</a></p><select hidden',1)
        cards.append(c)
    body=f"""
    <div class="wide arcade"><p><a class="go" href="/roms/retro/releases/">Drunk Kitty Studio · 109 ROM releases →</a></p>
      <nav aria-label="Arcade library" class="arc-systems"><a href="/roms/">ROMs and emulation</a><a href="{PATH}">Featured games</a><a href="{PATH}3d/">3D campaigns</a><a href="{path}" aria-current="page">Studio ports</a></nav>
      <p><a href="{PATH}full/">Play {len(genesis_games.GAMES)} Genesis games built from the original projects →</a></p>
      <p>New arcade art for all 60 games on Genesis, SNES and GBA. Choose a console to see its screenshots or download a pack below.</p>
      <p>Build the fish processing line in Dillingham, cast a spell by tracing a loop in MANA or bank a marble through the bells in Pocket Bellworks. Each 2D port focuses on selected mechanics from the original game. Maps, physics, campaigns and player counts differ from the full releases.</p>
      <p><a href="{path}shorts-genesis.zip" download>Download all 60 Genesis ROMs ↓</a> · <a href="{path}play-guide.txt">Read the controls</a> · <a href="{PATH}3d/">Featured 3D games</a></p>
      <details class="arc-packs"><summary>Download all 540 editions or choose a console</summary><div class="arc-pack-grid">{buttons}</div>
      <p>Extract each ZIP. PS-X EXE files open inside a PlayStation emulator. <a href="{path}play-guide.txt">Controls</a> · <a href="{path}catalog.json">Checksums</a></p></details>
      <div class="arc-tools" hidden><label>Find a game<input id="arc-filter" type="search" placeholder="Title or genre"></label>
      <label>Show console<select id="arc-choose">{options}</select></label><output aria-live="polite">60 games</output><button type="button">Reset</button></div>
      <div class="arc-grid">{''.join(cards)}</div><p class="arc-empty" hidden>No matching games. Clear the filter to see all games.</p>
      <a class="arc-top" href="#main">Back to the top ↑</a>
      <dialog class="arc-zoom" aria-label="Game screenshot"><form method="dialog"><button>Close ×</button></form><img alt=""><p></p></dialog>
    </div><script src="{PATH}library.js?v=9" defer></script>"""
    items=[{'@type':'VideoGame','name':g['name'],'description':g['description'],'url':origin+path+'#'+g['slug'],
            'gamePlatform':[n for _,n,_,_ in SYSTEMS],
            'downloadUrl':[origin+PATH+v['path'] for v in g['files'].values()],
            'screenshot':[origin+PATH+v['image'] for v in g['files'].values()],
            'potentialAction':[{'@type':'PlayAction','target':origin+PATH+'play/?collection=arcade&game='+g['slug']+'&system='+e} for e in g['files']]} for g in SHORTS]
    schema={'@context':'https://schema.org','@type':'CollectionPage','name':title,'url':origin+path,'description':intro,'hasPart':items}
    html=page(path,title,intro,body,schema,image=PATH+SHORTS[0]['files']['md']['image'])
    write(path.strip('/')+'/index.html',html.replace('</head>',f'<link rel="stylesheet" href="{PATH}library.css?v=9"></head>'))
    return path
