"""Editorial studio pages. Store listings stay authoritative for builds and pricing."""
from pathlib import Path
from urllib.parse import urlsplit
import json, html, re
import bookshelf
import toys
import board_games
import retro_games
import retro_collection
import retro_maker
import navigation

from game_coverage import PATH as GAME_COVERAGE_PATH
from news_pages import latest_updates
from storefronts import store_link
from web_comics import PROMO as WEB_COMICS_PROMO

R = Path(__file__).resolve().parents[1]
E = html.escape
DISCORD_INVITE = 'https://discord.gg/Euxqepsq8T'
PATREON_CREATOR = 'https://www.patreon.com/DrunkYeti'
APPLE_DEVELOPER = 'https://apps.apple.com/us/developer/drunk-yeti-studio/id6834707333'
JOYSTUMBLE_GAMES = (
    ('AR3NA: All-Stars', 'be2qiqew'),
    ('Avalanca: Downhill Riot', 's239y4r7'),
    ('A Rocket’s Intensity', '6752urss'),
    ('Block Battler', 'thyz85fx'),
    ('Carnival Collision', 'kk9rv8yj'),
    ('MANA', 'hw464wv6'),
    ('Mosswake', '45az8sr4'),
    ('Xero: Endless City', '4e62nkpc'),
    ('Allsport Anarchy', 'venh3t4b'),
    ('DeathWish: The Hour That Would Never End', 'usjahf85'),
    ('Hexfold', 'aw9rfms6'),
    ('Klay Karts', 'e5esbp94'),
    ('Pocket Bellworks', 'tqhewmx3'),
    ('Pocket Pandemonium', '7qsuk6dm'),
    ('Riggins', 'qqyxkafj'),
    ('Riggins and the Borrowed Sun', 'rggq8n47'),
    ('Tidebreak Desktop Platformer', 'zy687vkf'),
    ('Cornerfall: Chaos Circuit', 'cs74ana9'),
    ('Harvest Havoc', 'a7fjead5'),
    ('Winter Gift Run', 'p4vxiqem'),
    ('The Missing Last Call', 'ngdjdn6s'),
    ('Moly, Bart & Skid: The Lost Spring (Demo)', 'jr7cqvgu'),
    ('Snowball Showdown', 'i6xknk3w'),
    ('AR3NA: Foosball Circuit', '5z7w9pf6'),
    ('Midnight Festival (Demo)', '7whgm383'),
    ('Lantern Run', 's4gd6the'),
    ('Witching Hour', 'f8p7ipny'),
    ('Heartpost: Cupid’s Crossing (Demo)', '9yx4uvr9'),
    ('Combined Arms: Tactics Showcase', 'htcvwprh'),
    ('Harvest Home', 'nx2pugji'),
)

def storefront_section():
    links = (
        ('https://drunkyeti.itch.io/', 'itch.io'),
        ('https://drunkyetistudio.itch.io/', 'itch.io asset packs'),
        ('/steam/', 'Steam'),
        ('/steam/#steam-addons', 'Steam add-ons'),
        ('/windows/', 'Microsoft Store'),
        ('/android/', 'Google Play'),
        ('/apple/', 'Apple App Store'),
    )
    return (
        '<section class="callout" aria-labelledby="game-stores-title">'
        '<h2 id="game-stores-title">Find us on your store</h2><p class="studio-links">'
        + ' · '.join(store_link(url, label, 'release') for url, label in links)
        + '</p></section>'
    )

FOOTER = (
    '<a href="/explore/">Directory</a><a href="/tools/retro-maker/">Retro Maker</a><a href="/roms/">ROMs &amp; emulation</a>'
    '<a href="/play/">Play</a><a href="/tabletop/">Tabletop &amp; toys</a><a href="/create/">Create</a><a href="/worlds/">Worlds &amp; media</a>'
    '<a href="/desktop-buddy/">Desktop Buddy</a><a href="/about/">Studio</a><a href="/press/">Press &amp; contact</a>'
    '<a href="/news/">News</a><a href="https://play.google.com/store/apps/developer?id=Drunk+Yeti+Studio">Google Play</a>'
    f'<a href="{DISCORD_INVITE}">Discord</a><a href="{PATREON_CREATOR}">Patreon</a>'
    '<a href="/help/">Support</a><a href="/privacy/">Privacy</a>'
    '<a href="/delete-account/">Account deletion</a><p>Drunk Yeti Studio</p>'
)

def path(p):
    return f'/{p["section"]}/{p["slug"]}/'

def read_products():
    return json.loads((R/'studio-content.json').read_text())['products']

def product_titles(products):
    return {path(product): product['name'] for product in products} | {'/desktop-buddy/': 'Desktop Buddy'}

def catalog_slug(url):
    from itch_profiles import catalog_key
    return catalog_key(url)

def asset(c):
    return '/' + c['image'].removeprefix('./')

def card(p, catalog):
    c = catalog[p['catalogSlug']]
    return f'<article class="spotlight-card"><a href="{path(p)}"><img src="{asset(c)}" alt="{E(p["name"])} cover artwork" width="315" height="250" loading="lazy"><div><span class="eyebrow">{E(p["section"])}</span><h3>{E(p["name"])}</h3><p>{E(p["tagline"])}</p><span class="card-link">Explore the project →</span></div></a></article>'

def browser_cards(products, catalog):
    return '<div class="browser-grid">' + ''.join(
        f'<article class="browser-card"><span class="eyebrow">BROWSER EXPERIENCE</span><h3>{E(p["browserName"])}</h3><p>{E(p["browserNote"])}</p><a class="button ink" href="{E(p["browser"],quote=True)}" target="_blank" rel="noopener noreferrer">Play in browser ↗<span class="sr-only"> — {E(p["browserName"])} (opens a new tab)</span></a><a class="card-link" href="{path(p)}">About {E(p["name"])} →</a></article>'
        for p in products if p.get('browser')) + '</div>'

def screenshot_gallery(screenshots):
    if not screenshots:
        return ''
    figures = []
    for shot in screenshots:
        image = E(shot['image'], quote=True)
        alt = E(shot['alt'], quote=True)
        caption = E(shot['caption'])
        width, height = shot['width'], shot['height']
        figures.append(
            f'<figure><a href="{image}"><img src="{image}" alt="{alt}" '
            f'width="{width}" height="{height}" loading="lazy"></a><figcaption>{caption}</figcaption></figure>'
        )
    return (
        '<section class="wide gameplay-gallery"><h2>Gameplay screenshots</h2>'
        f'<div class="gameplay-images">{"".join(figures)}</div></section>'
    )

def build(page, write, cards, products, posts):
    catalog = {c.get('packageId') or catalog_slug(c['url']): c for c in cards}
    for p in products:
        if p.get('releaseUrl'):
            catalog[p['catalogSlug']] = {'url': p['releaseUrl'], 'image': p['image'], 'title': p['name']}
    lookup = {p['slug']: p for p in products}
    urls = []
    for p in products:
        c = catalog[p['catalogSlug']]
        url = path(p)
        media = R/'assets/studio'/f'{p["catalogSlug"]}.webp'
        screenshots = p.get('screenshots', [])
        gallery = screenshot_gallery(screenshots)
        if not gallery and media.exists() and not p.get("releaseUrl"):
            sizes=json.loads((R/'assets/studio/sources.json').read_text())
            dims=next(x for x in sizes if x['slug']==p['catalogSlug'])
            gallery = f'<figure class="project-gallery"><img src="/assets/studio/{p["catalogSlug"]}.webp" alt="{E(p["name"])} — image from the official release gallery" width="{dims["width"]}" height="{dims["height"]}" loading="lazy"><figcaption>From the official release gallery. Images may show an earlier build; see release notes for current details.</figcaption></figure>'
        browser = ''
        if p.get('browser'):
            browser = f'<section class="callout"><h2>{E(p["browserName"])}</h2><p>{E(p["browserNote"])}</p><a class="button ink" href="{p["browser"]}" target="_blank" rel="noopener noreferrer">Play in browser ↗<span class="sr-only"> (opens a new tab)</span></a></section>'
        facts = p.get('releaseFacts')
        release = ''
        if facts:
            video_label = E(facts.get('videoLabel', 'Watch official gameplay / demo ↗'))
            video = f'<a class="button ink" href="{E(facts["video"],quote=True)}" target="_blank" rel="noopener noreferrer">{video_label}<span class="sr-only"> (opens a new tab)</span></a>' if facts.get('video') else ''
            release = f'<section class="release-details" aria-labelledby="release-details-title"><h2 id="release-details-title">Before you start</h2><dl><dt>Current listing</dt><dd>{E(facts["status"])}</dd><dt>Platforms & requirements</dt><dd>{E(facts["requirements"])}</dd><dt>Release notes</dt><dd>{E(facts["notes"])}</dd></dl>{video}<p class="release-source">Checked {E(facts["checked"])} against the <a href="{E(facts["source"],quote=True)}">official release listing</a>. See the listing for newer builds and full release details.</p></section>'
        features = ''.join(f'<section><h2>{E(h)}</h2><p>{E(t)}</p></section>' for h,t in p['features'])
        related = ''.join(card(lookup[x],catalog) for x in p['related'])
        store_url = E(c['url'], quote=True)
        release_label = p.get('releaseLabel', 'Official release & downloads ↗')
        actions = store_link(c['url'], release_label, 'button ink')
        if microsoft_url := p.get('microsoftUrl'):
            actions = store_link(microsoft_url, 'Get it from Microsoft', 'button ink')
            if c['url'] != microsoft_url:
                actions += store_link(c['url'], release_label, 'button')
        if app_store_url := p.get('appStoreUrl'):
            actions += store_link(app_store_url, 'Download on the App Store ↗', 'button')
        if browser_edition := p.get('browserEdition'):
            actions += f'<a class="button browser-edition" href="{E(browser_edition, quote=True)}">Play in browser ↗</a>'
        if steam_url := p.get('steamUrl'):
            actions += store_link(steam_url, p['steamLabel'], 'button')
        if crazygames_url := p.get('crazyGamesUrl'):
            actions += f'<a class="button store-link" href="{E(crazygames_url, quote=True)}" target="_blank" rel="noopener noreferrer">Play on CrazyGames ↗</a>'
        for link in p.get('featuredLinks', []):
            actions += f'<a class="button" href="{E(link["url"], quote=True)}">{E(link["label"])}</a>'
        support = '<a href="/help/">Get support</a>'
        if not browser_edition:
            more = E(p.get('releaseLabel', 'See current downloads and release details ↗'))
            support = f'<a href="{store_url}">{more}</a> · {support}'
        if privacy_url := p.get('privacyUrl'):
            support += f' · <a href="{E(privacy_url, quote=True)}">Game privacy policy</a>'
        body = (
            '<div class="project-lead"><div>'
            f'<p class="project-tagline">{E(p["tagline"])}</p><p>{E(p["intro"])}</p>'
            f'<div class="product-actions">{actions}</div></div>'
            f'<img src="{asset(c)}" width="630" height="500" alt="{E(p["name"])} cover artwork"></div>'
            f'{browser}<div class="feature-columns">{features}</div>{gallery}'
            f'<section class="callout"><h2>Choose your edition</h2><p>{E(p["edition"])}</p>'
            f'<p>{support}</p></section>'
            f'{release}{latest_updates(posts, url)}'
            f'<section class="related"><h2>Keep exploring</h2><div class="spotlight-grid">{related}</div></section>'
        )
        if url == '/games/rockets-intensity/':
            body += '<section class="callout"><h2>Game press kit</h2><p><a href="/press-kit/a-rockets-intensity/">Game facts, logo, cover and Steam gallery screenshots →</a></p></section>'
        if url == '/games/klay-karts/':
            body = body.replace('<section class="callout product-updates">', '<section class="callout"><h2>Indie Spotlight</h2><p>Klay Karts is listed in <a href="https://playfox.org/indie/">PlayFox’s Indie Spotlight ↗</a>. Discover more independent games on PlayFox.</p></section><section class="callout product-updates">', 1)
        body += retro_collection.product_link(url)
        if url == '/games/ar3na/':
            body += retro_games.PROMO
            body += ('<section class="callout"><h2>AR3NA at the table</h2>'
                     '<p>Play eight modes with the 108-card Match Point deck, or build a team with a Three Lanes starter deck.</p>'
                     '<p><a href="/tabletop/card-games/match-point-rc4/">Match Point RC4</a> · '
                     '<a href="/tabletop/ar3na-three-lanes/">Three Lanes starters, boosters and cards</a></p></section>')
        for toy_url, toy in toys.BY_URL.items():
            if any(link['url'] == url for link in toy.get('related', [])):
                body += (f'<section class="callout"><h2>{E(toy["name"])} {E(toy["kind"].lower())}</h2>'
                         f'<p>{E(toy["summary"])}</p><a class="button ink" href="{toy_url}">See the figure</a></section>')
        schema = {'@context':'https://schema.org','@graph':[
            {'@type':'WebPage','name':p['name'],'description':p['description'],'url':'https://www.drunkyetistudio.com'+url,'about':{'@type':'CreativeWork','name':p['name'],'url':c['url'],'creator':{'@type':'Organization','name':'Drunk Yeti Studio'}}},
            {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Home','item':'https://www.drunkyetistudio.com/'},{'@type':'ListItem','position':2,'name':p['section'].title(),'item':'https://www.drunkyetistudio.com/'+p['section']+'/'},{'@type':'ListItem','position':3,'name':p['name'],'item':'https://www.drunkyetistudio.com'+url}]}]}
        image = screenshots[0]['image'] if screenshots else None
        title = p['name']
        if url == '/comics/moly-bart-skid/':
            book = next(b for b in bookshelf.editions() if b['id'] == 'moly-bart-skid')
            opening, schema = bookshelf.book_page(book, 'https://www.drunkyetistudio.com')
            title, image, body = book['title'], bookshelf.cover(book), opening + body
        elif url.startswith('/games/'):
            body += bookshelf.game_links(url)
        write(url.strip('/')+'/index.html', page(url,title,p['description'],body,schema,image=image));urls.append(url)

    def publish(slug,title,description,body,intro=None):
        write(slug+'/index.html',page('/'+slug+'/',title,description,body,intro=intro));urls.append('/'+slug+'/')

    play_intro = '<section><h2>A quick game. A longer adventure. Your call.</h2><p>Start in your browser or find a downloadable game for your next session. Explore party arenas, downhill adventures, card games, and original worlds. Each project page connects you to its official release, with current editions and requirements.</p></section>'
    play_intro += storefront_section()
    joystumble = (
        '<section class="wide" id="joystumble"><h2>Play on Joystumble</h2>'
        '<p>Open a Drunk Yeti game directly in your browser.</p><ul class="tool-links">'
        + ''.join(f'<li><a href="https://joystumble.com/g/{game_id}">{E(title)} ↗</a></li>'
                  for title, game_id in JOYSTUMBLE_GAMES)
        + '</ul></section>'
    )
    crazygames = (
        '<section class="wide" id="crazygames"><h2>Play on CrazyGames</h2><ul class="tool-links">'
        '<li><a href="https://www.crazygames.com/game/carnival-collision">Carnival Collision ↗</a></li>'
        '<li><a href="https://www.crazygames.com/game/xero-from-xero-to-xero">Xero: From Xéro to Xēro ↗</a></li>'
        '<li><a href="https://www.crazygames.com/game/snowlight">Snowlight ↗</a></li>'
        '<li><a href="https://www.crazygames.com/game/cross-world-overdrive">Cross World Overdrive ↗</a></li>'
        + ''.join(f'<li><a href="{E(p["crazyGamesUrl"], quote=True)}">{E(p["name"])} ↗</a></li>'
                  for p in products if p.get('crazyGamesUrl'))
        + '</ul></section>'
    )
    play = '<section class="wide"><h2><a href="/arcade/">Drunk Yeti Arcade →</a></h2><p>Play as a guest or keep a library of favorites with your studio account.</p><p><a href="/arcade/?category=Online">Online arenas</a> · <a href="/arcade/?edition=Genesis">Genesis games</a> · <a href="/arcade/?local=1">Local multiplayer</a> · <a href="/arcade/creators/">Submit a browser game</a></p></section>'+play_intro+retro_games.PROMO+'<section class="wide"><h2>Arcade gameplay clip</h2><p><a href="/play/rocket-clip/">Watch A Rocket&rsquo;s Intensity</a></p></section><section class="wide"><h2>Play on our game servers</h2><p><a href="/arcade/">Drunk Yeti Arcade</a> · <a href="https://arcade.drunkyetistudio.com/play/yeti-brawl/">Play Yeti Brawl: Ice Ring 3D</a> · <a href="/arcade/?category=Retro">Retro collection</a> · <a href="/play/websocket/">WebSocket games</a> · <a href="/arcade/creators/">Developer portal</a> · <a href="https://developers.drunkyetistudio.com/sdk/">Accounts SDK</a> · <a href="/jams/">Game jams</a> · <a href="https://itch.io/jam/drunk-yeti-arcade-jam-1?utm_source=studio&amp;utm_medium=website&amp;utm_campaign=arcade_jam_1">Drunk Yeti Arcade Jam #1</a></p><p>Play as a guest or sign in to sync your library. The arcade filters games for your device. Browser and download editions may have different controls.</p>'+browser_cards(products,catalog)+'</section>'+joystumble+crazygames+'<section class="wide"><h2>Featured games</h2><div class="spotlight-grid">'+''.join(card(p,catalog) for p in products if p['section']=='games')+'</div></section><section class="callout"><h2>More ways to play</h2><p><a href="/games/">Browse every game</a> · <a href="/tabletop/board-games/">Browse physical board games</a> · <a href="/tabletop/card-games/">Shop card games</a> · <a href="/tabletop/ar3na-three-lanes/">AR3NA card gallery</a> · <a href="/tabletop/toys/">Toys &amp; action figures</a> · <a href="/mods/">Explore mods</a></p><p>For membership access, check the current Included or Integration planned status on <a href="/account/#frostpass">Yeti Frostpass</a>. Store editions and browser builds can include different content.</p></section>'
    publish('play','Find your next game','Play Drunk Yeti browser games and discover original arena, downhill, snowboarding, and card-game adventures.',play)

    def links(slugs):
        return '<ul class="tool-links">'+''.join(f'<li><a href="{catalog[s]["url"]}">{E(catalog[s]["title"])} ↗</a></li>' for s in slugs)+'</ul>'
    makers = [c for c in cards if c['category']=='Tools' and 'Maker' in c['title'] and c['title'] not in ('eBook Maker','Pattern Maker','BrushMakerPro')]
    create = '<section><h2>Make the thing you want to see in the world.</h2><p>Our software spans game creation, visual art, music, motion, and the everyday work around a project. Start with the job you want to do, then choose a tool. Some releases are full desktop apps; others are previews or source editions. Their release pages explain what is ready today.</p></section><div class="feature-columns"><section><span class="eyebrow">01 / BUILD</span><h2>Create a game</h2><p>Explore genre-focused makers for platformers, top-down adventures, fighters, racers, strategy, and more.</p>'+links(['platform-maker','top-down-maker','fighter-maker','racing-maker'])+'<a href="#makers">See the maker collection ↓</a></section><section><span class="eyebrow">02 / EXPRESS</span><h2>Art, sound & motion</h2><p>Draw and shape visual work, develop musical ideas, or explore video and animation tools.</p>'+links(['the-adventures-of-moly-bart-skid-crystal-run','yheti-studio','yflux','soloist-forge'])+'</section><section><span class="eyebrow">03 / FINISH</span><h2>Prepare & organize</h2><p>Prepare game assets, organize your creative reserve, and keep a home for projects and tools.</p>'+links(['yeti-forge','yault','y-hub','yeti-browser'])+'</section></div><section class="wide"><h2>A closer look at the tools</h2><div class="spotlight-grid">'+''.join(card(p,catalog) for p in products if p['section']=='tools')+'</div></section><section class="wide" id="makers"><h2>The maker collection</h2><p>Choose a genre and explore the current editor, demo, export options, and requirements on its official release page.</p><div class="maker-links">'+''.join(f'<a href="{c.get("studioPath",c["url"])}">{E(c["title"])} ↗</a>' for c in makers)+'</div></section><section class="callout"><h2>Build out your workspace</h2><p><a href="/assets/">Game assets</a> · <a href="/os/">PlaySpace & Prismatic Linux</a> · <a href="/desktop-buddy/">Desktop Buddy</a> · <a href="/tools/">Every tool & app</a></p><p>A Drunk Yeti account connects supported apps and services. Product pages explain which account, cosmetic, and Frostpass features each build currently supports.</p></section>'
    create = navigation.PROMO + create
    publish('create','Tools for your next idea','Explore Drunk Yeti game makers, art and animation apps, music tools, asset preparation software, and creative workspaces.',create)

    comic=lookup['moly-bart-skid']
    worlds='<div class="project-lead"><div><span class="eyebrow">ORIGINAL STORIES</span><h2>Moly, Bart & Skid</h2><p>A missing spring. An ancient machine. Three friends whose different abilities bring a world into reach. Begin with <em>The Heart Under the Mountain</em>.</p><a class="button ink" href="/comics/moly-bart-skid/">Meet the trio →</a></div><img src="'+asset(catalog[comic['catalogSlug']])+'" alt="The Heart Under the Mountain cover" width="630" height="500"></div><section class="callout"><h2>Take a world to the table</h2><p>Yeti Crossroads brings characters and places from across the Drunk Yeti catalog into a tabletop card game. Shop Riftbreak Series 1 and browse the complete 60-card gallery.</p><p><a href="/tabletop/">Visit the tabletop and card game page →</a></p></section><div class="feature-columns"><section><h2>Music beyond the game</h2><p>Stay in a world a little longer through its soundtrack. Explore music releases from across the studio.</p><a href="/soundtracks/">Browse soundtracks →</a></section><section><h2>Short Films</h2><p>Watch <em>Yeti Lost &amp; Found</em>, a five-minute animated short from Drunk Yeti Studio.</p><a href="/short-films/yeti-lost-and-found/">Watch Yeti Lost &amp; Found →</a><p><a href="/#watch">Gameplay &amp; studio videos →</a> · <a href="/gifs/">Gameplay GIFs →</a></p></section><section><h2>Take the Yeti with you</h2><p>Explore original studio designs on available clothing, prints, stickers, and other products.</p><a href="/#merch">Discover official merch →</a></section></div><section class="callout"><h2>One studio. Many ways into a world.</h2><p>Games, illustrated stories, sound, and playful software share a creative home at Drunk Yeti. Meet the projects on their own terms, whether you have a few minutes to read, a game to play, or an idea to make.</p><p><a href="/comics/">All comics</a> · <a href="/worlds/field-guide/">Meet the characters</a> · <a href="/play/">Explore games</a> · <a href="/about/">Meet the studio</a></p></section>'
    publish('worlds','Original worlds, beyond the screen','Explore Drunk Yeti comics, original characters, soundtracks, gameplay videos, and official merchandise.','<section class="callout" aria-labelledby="worlds-magazine-title"><p class="eyebrow">MONTHLY INDIE GAMES MAGAZINE</p><h2 id="worlds-magazine-title">Play / Signal</h2><p>Discover indie games and see what Drunk Yeti Studio is building. Read the latest issue online, download the PDF, or buy it in print.</p><a class="button ink" href="/magazines/">Browse magazine issues →</a></section>' + WEB_COMICS_PROMO + worlds)

    about='''<section><h2>Design with a technical mind.</h2><p>Drunk Yeti is an independent game, software, and multimedia studio. Our team brings playful ideas into games, creative tools, illustrated stories, and music.</p><p>Our mission is to make memorable worlds to explore and useful tools that help other people build their own. The work moves between art and engineering: a character can inspire a game, a production problem can become a tool, and a soundtrack can give a world another life.</p></section><div class="feature-columns"><section><h2>Play with personality</h2><p>Original characters, expressive worlds, and room for experimentation give our games their identity.</p><a href="/play/">Explore games →</a></section><section><h2>Make room for creators</h2><p>Our software covers game creation, art, music, asset preparation, and project organization.</p><a href="/create/">Explore creative tools →</a></section><section><h2>Build beyond one medium</h2><p>Comics, soundtracks, video, and desktop companions extend the studio beyond a single kind of release.</p><a href="/worlds/">Explore worlds & media →</a></section></div><section class="callout"><h2>A connected creative home</h2><p>Your studio account is a home for supported services, social connections, Shards, and eligible Frostpass benefits. Desktop Buddy brings a little of that personality onto your computer. Integrations depend on the product and build; each release explains what is supported.</p><p><a href="/account/">Your account</a> · <a href="/desktop-buddy/">Meet Desktop Buddy</a> · <a href="/help/">Account support</a></p></section><section><h2>Follow the work</h2><p>Find official releases on <a href="https://drunkyeti.itch.io">itch.io</a> and <a href="https://store.steampowered.com/curator/45875400">Steam</a>, on <a href="https://play.google.com/store/apps/developer?id=Drunk+Yeti+Studio">Google Play</a>, and gameplay on <a href="https://www.youtube.com/channel/UCT4krkccy2JVXcyzIQi8ZPw/">YouTube</a>. Follow <a href="https://www.instagram.com/drunkyetistudios/">Instagram</a> for more from the studio.</p><h2>Start a conversation</h2><p>For support, press, or collaboration inquiries, contact <a href="mailto:support@drunkyetistudio.com">support@drunkyetistudio.com</a>. Include the project and the purpose of your message so we can route it appropriately.</p><p><a href="/press/">Studio facts, brand assets & press contact →</a></p></section>'''
    publish('about','Meet Drunk Yeti Studio','Meet Drunk Yeti Studio: original games, creative software, comics, music, and worlds by Michael Lambert Jr, also known as 3ichael 7ambert.',about,intro='Meet the team behind Drunk Yeti Studio: original games, creative software, comics, music, and worlds shaped by art, engineering, and storytelling.')

    press='''<section class="callout"><p class="eyebrow">FOR JOURNALISTS, REVIEWERS &amp; CREATORS</p><h2>Official press kit &amp; editorial media</h2><p>Anyone is welcome to cover our studio and its work. Use the studio-owned materials in our press kit for editorial coverage without advance permission; please credit Drunk Yeti Studio.</p><p><a class="button ink" href="/press-kit/">Explore and download the press kit →</a> · <a href="/press-kit/a-rockets-intensity/">A Rocket’s Intensity game kit</a></p></section><section><h2>The studio, in a few words</h2><p>Drunk Yeti Studio is an independent game, software, and multimedia studio. The team’s work spans original games, creative applications, illustrated stories, music, and the Drunk Yeti Desktop Buddy. The studio’s guiding idea is “Design with a Technical Mind.”</p><p><a href="studio-facts.txt" download>Download studio facts & boilerplate</a></p><h2>Brand assets</h2><p><a href="/gifs/">Gameplay GIF gallery</a></p><p><a href="/assets/logo.png" download>Download the Drunk Yeti logo (PNG)</a> · <a href="/assets/social-preview-v1.png" download>Download the studio social image (PNG)</a></p><p>Use these assets to identify Drunk Yeti in editorial coverage. Keep the proportions and colors intact. Product covers are promotional artwork; use each official release gallery for project imagery and version context. Contact us for other uses or additional materials.</p></section><section><h2>Press coverage</h2><article><h3><a href="https://reviews.handdaily.com/games/ortega-sauce-alexandria/">Hand Daily Reviews — Ortega Sauce: Alexandria</a></h3><p>Coverage of the studio’s runway and DJ game.</p></article><article><h3><a href="https://appsforgood.directory/app/yhue-studio">Apps For Good — YHUE Studio</a></h3><p>Independent app directory listing for our iPad creative tool.</p></article><article><h3><a href="https://www.darkfaery-subculture.com/a-rockets-intensity-building-worlds-out-of-sound-an-interview-with-michael-lambert/">Darkfaery — A Rocket’s Intensity: Building Worlds Out of Sound</a></h3><p>An interview about the studio’s games and music.</p></article><article><h3><a href="https://pandalargo.com.br/blog/dillingham-simulador-de-pescado">PandaLargo — Dillingham</a></h3><p>Brazilian coverage of the seafood simulation.</p></article><article><h3><a href="https://pemo.jp/dev-now-mochikomi-mail-14/">Pemo — Klay Karts (Dev Now, Mail #14)</a></h3><p>Japanese indie-game roundup featuring Klay Karts and its shared clay shortcuts.</p></article><article><h3><a href="https://steamturkey.com/forage-ahead-android-25-ada/">SteamTurkey — Explore 25 islands offline in Forage Ahead on Android</a></h3><p>Turkish mobile news feature, December 22, 2026, about what players can discover after their first bridge, from workshops to journal keepsakes.</p></article><article><h3><a href="https://tkc.kvinc.org/from-portraitography-to-playable-worlds-drunk-yeti-studio/">From Portraitography to Playable Worlds: The Creative Vision Behind Drunk Yeti Studio</a></h3><p>The KronicleS Collective interviews Michael Lambert about the studio’s origins and how photography, drawing, and hands-on design shape its games, including Klay Karts and Riggins.</p></article></section><section aria-labelledby="dillingham-coverage"><h2 id="dillingham-coverage">Dillingham coverage</h2><ul><li><a href="https://colouredstaticpress.com/switchboard_game/dillingham/">Coloured Static Press — The Switchboard</a></li><li><a href="https://gridspawn.net/indie/game/dillingham">Gridspawn — Indie Hub</a></li></ul></section><section class="callout"><h2>Press, creators & collaborators</h2><p>Email <a href="mailto:support@drunkyetistudio.com?subject=Press%20or%20collaboration%20inquiry">support@drunkyetistudio.com</a> with your publication or channel, the project you are covering, and your deadline. For a collaboration, include the scope and the best way to reach you.</p><p>For a game, app, account, or purchase problem, start with <a href="/help/">Help & support</a>.</p></section><section><h2>Explore the work</h2><p><a href="/play/">Games</a> · <a href="/create/#makers">Game makers</a> · <a href="/tools/">Software</a> · <a href="/worlds/">Comics & music</a> · <a href="/desktop-buddy/">Desktop Buddy</a></p><p>Release pages are the source for current editions, prices, supported platforms, and download availability. Please distinguish a preview or demo from a full edition when covering a project.</p></section>'''
    avalanca = next(product for product in products if product['slug'] == 'avalanca')
    igni_links = (
        link for link in avalanca['featuredLinks']
        if urlsplit(link['url']).hostname == 'igni-creators-hub.yumihiro.chatgpt.site'
    )
    press += (
        '<section><h2>Avalanca on IGNI Creator Hub</h2><p>Read the feature in English or Japanese.</p>'
        '<div class="studio-links">'
        + ''.join(store_link(link['url'], link['label'], 'release') for link in igni_links)
        + '</div></section>'
        + f'<p><a href="{GAME_COVERAGE_PATH}">Game listings &amp; Steam curator reviews</a></p>'
    )
    publish('press','Press & contact','Find Drunk Yeti Studio facts, official brand assets, product information, and contact details for press and collaboration inquiries.',press)
    write('press/studio-facts.txt','Drunk Yeti Studio\nIndependent games, creative software, and multimedia.\n\n'+html.unescape(re.sub('<[^>]+>','',about.split('<div class="feature-columns">')[0].replace('</p>', '\n\n').replace('</h2>', '\n\n'))).strip()+'\n\nOfficial website: https://www.drunkyetistudio.com\nReleases: https://drunkyeti.itch.io\nSteam: https://store.steampowered.com/curator/45875400\nContact: support@drunkyetistudio.com\n')

    home=R/'index.html'
    fragment='<section class="callout" id="xero-steam-release"><h2>Xero is out on Steam.</h2><p>Take on a futuristic action-platforming adventure in Xero: From Xéro To Xēro.</p><p><a class="button ink" href="https://store.steampowered.com/app/2440580/">View Xero on Steam ↗</a> · <a href="/games/xero/">Explore Xero’s browser experience →</a></p></section>'+'<section class="section browser-section" id="play-now"><div class="section-heading"><div><div class="eyebrow">STRAIGHT INTO THE ACTION</div><h2>Open a tab.<br><em>Enter a world.</em></h2></div><a class="text-link" href="/play/">Find your next game →</a></div>'+browser_cards(products,catalog)+'<a class="button ink" href="/roms/">ROMs &amp; emulation →</a></section><section class="section highlights" id="featured"><div class="section-heading"><div><div class="eyebrow">FEATURED PROJECTS</div><h2>A few places<br><em>to begin.</em></h2></div><p>Original games, useful tools, and stories with somewhere to go.</p></div><div class="spotlight-grid">'+''.join(card(lookup[s],catalog) for s in ['snowlight','ar3na','klay-karts','avalanca'])+'</div></section>'
    card_total = json.loads((R/'assets/tabletop/catalog.json').read_text())['card_count']
    fragment += (
        '<section class="section tabletop-promo" aria-labelledby="shop-title"><div class="section-heading">'
        '<h2 id="shop-title">Tabletop &amp; toys</h2>'
        '<a class="text-link" href="/tabletop/">Browse all collections</a></div>'
        + toys.showcase(len(board_games.GAMES), card_total, home=True) + '</section>'
    )
    fragment += storefront_section() + navigation.PROMO
    android = [c for c in cards if c.get('storefront') == 'Google Play']
    android_cards = []
    for release in android:
        project = next((p for p in products if p.get('releaseUrl') == release['url']), None)
        destination = path(project) if project else release['url']
        android_cards.append(
            '<article class="spotlight-card"><a href="' + E(destination, quote=True) + '">'
            '<img src="' + asset(release) + '" width="315" height="250" loading="lazy" alt="">'
            '<h3>' + E(release['title'].removesuffix(' — Android')) + '</h3></a>'
            '<p>' + E(release['description']) + '</p>'
            '<a href="' + E(release['url'], quote=True) + '">Get it on Google Play ↗</a></article>'
        )
    android_section = (
        '<section class="section" id="android-games"><div class="section-heading">'
        '<div><div class="eyebrow">ON GOOGLE PLAY</div><h2>Take the Yeti with you.</h2></div>'
        '<a href="/android/">All Android games &amp; apps →</a></div>'
        '<div class="spotlight-grid">' + ''.join(android_cards) + '</div></section>'
    )
    text=home.read_text();text,n=re.subn(r'<!-- STUDIO_FEATURES_START -->.*?<!-- STUDIO_FEATURES_END -->','<!-- STUDIO_FEATURES_START -->\n'+fragment+'\n<!-- STUDIO_FEATURES_END -->',text,flags=re.S)
    if n!=1:raise ValueError('Homepage requires exactly one editorial feature block')
    text, count = re.subn(
        r'<section class="steam-strip" aria-label="Android releases">.*?</section>',
        lambda match: android_section, text, flags=re.S,
    )
    if count == 0:
        text, count = re.subn(r'<section class="section" id="android-games">.*?</section>',
                             lambda match: android_section, text, flags=re.S)
    if count != 1:
        raise ValueError('Expected one homepage Android region')
    windows_cards = []
    for release in (c for c in cards if c.get('storefront') == 'Microsoft Store'):
        project = next((p for p in products if p.get('microsoftUrl') == release['url']), None)
        destination = path(project) if project else release['url']
        windows_cards.append(
            '<article class="spotlight-card"><a href="' + E(destination, quote=True) + '">'
            '<img src="' + asset(release) + '" width="315" height="250" loading="lazy" alt="">'
            '<h3>' + E(release['title']) + '</h3></a><p>' + E(release['description']) + '</p>'
            + store_link(release['url'], 'Get it from Microsoft', 'release') + '</article>'
        )
    windows_section = (
        '<section class="section" id="windows-games" aria-labelledby="windows-title"><div class="section-heading">'
        '<h2 id="windows-title">Windows PC games</h2><a href="/windows/">All Microsoft Store releases →</a></div>'
        '<div class="spotlight-grid">' + ''.join(windows_cards) + '</div></section>'
    )
    text, count = re.subn(r'<!-- WINDOWS_GAMES_START -->.*?<!-- WINDOWS_GAMES_END -->',
                          lambda match: '<!-- WINDOWS_GAMES_START -->' + windows_section + '<!-- WINDOWS_GAMES_END -->',
                          text, flags=re.S)
    if count != 1:
        raise ValueError('Expected one homepage Windows region')
    home.write_text(text)
    return urls
