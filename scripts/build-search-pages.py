#!/usr/bin/env python3
"""Build crawlable collections from the same catalog as the interactive homepage."""
from pathlib import Path
import json, html, re
from urllib.parse import urlparse
import game_coverage
import press_kit
import short_films
import retro_games
import retro_collection
import retro_maker
import studio_pages
import news_pages
import rss_feeds
import site_search
import roblox_games
import navigation
import web_comics
import bookshelf
import tabletop_site
from android_lineup import development_section
from storefronts import MICROSOFT_PUBLISHER, store_link
from refresh_google_play import DEVELOPER
from support_page import BODY as SUPPORT_BODY
from html.parser import HTMLParser
R=Path(__file__).resolve().parents[1]; ORIGIN='https://www.drunkyetistudio.com'; esc=html.escape
CATEGORIES=[('games','Games','Indie games','Explore Drunk Yeti indie games, from arcade adventures to card games. Find official releases, downloads and supported devices.'),('tools','Tools','Game makers & creative tools','Find Drunk Yeti software for creating games, art, music and more. Each release page explains the current features, downloads and license.'),('assets','Assets','Game asset packs','Browse Drunk Yeti asset packs for your next project. Check each pack’s store page for included files, formats and licensing terms.'),('mods','Mods','Game mods','Explore Drunk Yeti mods and new ways to play. Read the release page for compatible game versions, requirements and installation instructions.'),('soundtracks','Soundtracks','Game soundtracks','Listen beyond the game with Drunk Yeti soundtrack releases. Follow a release to its official store for tracks, previews and purchase options.'),('os','OS','Linux operating systems','Explore PlaySpace and Prismatic, Drunk Yeti’s Linux projects for gaming and creative work. Find requirements, downloads and installation guides.'),('comics','Comics','Comics & illustrated stories','Discover illustrated stories and comics from Drunk Yeti. Visit each publication’s release page for previews and available editions.')]
METRICOOL = '<script>function loadScript(a){var b=document.getElementsByTagName("head")[0],c=document.createElement("script");c.type="text/javascript",c.src="https://tracker.metricool.com/resources/be.js",c.onreadystatechange=a,c.onload=a,b.appendChild(c)}loadScript(function(){beTracker.t({hash:"e890aba54a4994186f83bb6d7d77fe89"})});</script>'
nav='<a href="/desktop-buddy/">Desktop Buddy</a>'+''.join(f'<a href="/{slug}/">{esc(title)}</a>' for slug,_,title,_ in CATEGORIES)
def page(path,title,description,body,schema=None,intro=None,*,image=None,indexable=True):
    url=ORIGIN+path
    social_image = image if image and urlparse(image).scheme == 'https' else ORIGIN + (image or '/assets/social-preview-v1.png')
    robots = 'index,follow,max-image-preview:large' if indexable else 'noindex,follow'
    analytics = METRICOOL if indexable and path != '/explore/' else ''
    if indexable and path in {'/play/', '/news/', '/games/'}:
        analytics += '<link rel="stylesheet" href="/ads/studio-display.css?v=frostpass-v3"><script defer src="/ads/studio-display.js?v=20261223-frostpass-v3"></script>'
        body += '<aside class="studio-ad" data-studio-ad="studio_content" aria-label="Advertisement" hidden><span class="studio-ad-label">Advertisement</span><div id="studio-ad-studio_content" class="studio-ad-slot"></div></aside><button type="button" data-ad-privacy hidden>Privacy and cookie settings</button>'
    social_type = "article" if schema and schema.get("@type") == "BlogPosting" else "website"
    metadata={'@context':'https://schema.org','@type':'WebPage','name':title,'description':description,'url':url} if schema is None else schema
    data=json.dumps(metadata,ensure_ascii=False).replace('<','\\u003c')
    lead = (f'<p class="eyebrow">INDEPENDENT GAMES · CREATIVE SOFTWARE · ORIGINAL WORLDS</p><h1>{esc(title)}</h1>'
            f'<p class="intro">{esc(intro if intro is not None else description)}</p>')
    if path == retro_maker.PATH:
        lead = '<div class="dy-crumb"><a href="/">Studio</a> / <a href="/tools/">Tools</a> / Retro Maker</div>'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Drunk Yeti Studio</title><meta name="description" content="{esc(description,quote=True)}"><link rel="canonical" href="{url}"><meta name="robots" content="{robots}"><meta property="og:type" content="{social_type}"><meta property="og:site_name" content="Drunk Yeti Studio"><meta property="og:title" content="{esc(title,quote=True)}"><meta property="og:description" content="{esc(description,quote=True)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{esc(social_image,quote=True)}"><meta name="twitter:card" content="summary_large_image"><link rel="alternate" type="application/rss+xml" title="Drunk Yeti Studio News" href="/news/feed.xml"><link rel="alternate" type="application/rss+xml" title="Yeti Crossroads tabletop releases" href="/news/feeds/tabletop.xml"><link rel="icon" href="/favicon.ico"><link rel="stylesheet" href="/collections.css"><link rel="stylesheet" href="/studio.css?v=3"><script type="application/ld+json">{data}</script>{analytics}{navigation.ASSETS}</head><body class="studio-page"><a class="skip" href="#main">Skip to content</a>{navigation.header(path)}<main id="main">{lead}{body}</main><footer>{studio_pages.FOOTER}</footer></body></html>'''
def write(path,data):
    p=R/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(data)
class IndexMetadata(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.canonical = None
        self.noindex = self.in_title = False
        self.title = self.description = ''
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'title':
            self.in_title = True
        if tag == 'meta' and attrs.get('name', '').lower() == 'description':
            self.description = attrs.get('content', '').strip()
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonical = attrs.get('href')
        if tag == 'meta' and attrs.get('name', '').lower() in ('robots', 'googlebot'):
            self.noindex |= 'noindex' in attrs.get('content', '').lower()
    def handle_data(self, data):
        if self.in_title:
            self.title += data
    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False

def privacy_urls(root=R):
    # New app policies are published separately; catalog refresh must retain them.
    urls = []
    for file in sorted((root/'privacy').rglob('index.html')):
        url = '/' + file.parent.relative_to(root).as_posix() + '/'
        metadata = IndexMetadata(file.read_text())
        if not metadata.noindex and metadata.canonical == ORIGIN + url:
            urls.append(url)
    return urls

def main():
    cards=json.loads((R/'assets/catalog.json').read_text());urls=['/','/desktop-buddy/','/about/','/help/','/privacy/']
    products = studio_pages.read_products()
    product_titles = studio_pages.product_titles(products)
    posts = news_pages.read_posts(product_titles)
    studio_links = {p['catalogSlug']: studio_pages.path(p) for p in products}
    studio_links[retro_maker.STORE]=retro_maker.PATH
    studio_links.update({p['releaseUrl']: studio_pages.path(p) for p in products if p.get('releaseUrl')})
    studio_links.update({p["microsoftUrl"]: studio_pages.path(p) for p in products if p.get("microsoftUrl")})
    microsoft_by_game = {studio_pages.path(p): p["microsoftUrl"] for p in products if p.get("microsoftUrl")}
    def catalog_destination(card):
        return (studio_links.get(card['url']) or studio_links.get(card.get('packageId') or studio_pages.catalog_slug(card['url']))
                or card['url'])

    other_editions = {catalog_destination(c) for c in cards if c.get('storefront') != 'Microsoft Store'}
    category_cards = [c for c in cards if c.get('storefront') != 'Microsoft Store'
                      or catalog_destination(c) not in other_editions]

    search_pages = {}

    def recorded_page(path, title, description, body, schema=None, intro=None, **options):
        search_pages[path] = (title, intro if intro is not None else description)
        return page(path, title, description, body, schema, intro, **options)

    write('roblox/index.html', roblox_games.build(recorded_page))
    urls.append(roblox_games.PATH)
    guides = {
        'os': '<section><h2>Choose your Linux project</h2><p>PlaySpace focuses on gaming, while Prismatic is presented as a creative operating system. Open the project that fits your interests to read its current release notes and installation guidance.</p><h2>Before you install</h2><p>Check the listed hardware requirements, download format and supported installation method. Back up your files before changing an operating system. A project’s release page is the best place to check what is included in the current build.</p><p>Looking for an individual app instead of an operating system? Browse our <a href="/tools/">creative tools and game makers</a>. For account questions, visit <a href="/help/">Help & support</a>.</p></section>',
        'comics': '<section><h2>Meet Moly, Bart & Skid</h2><p>The Heart Under The Mountain is a comic based on Moly, Bart & Skid. Open its publication page to explore the story and check the available editions and reading formats.</p><h2>Explore the studio’s original worlds</h2><p>Our illustrated stories sit alongside a wider collection of <a href="/games/">independent games</a> and <a href="/soundtracks/">music releases</a>. Browse those collections to discover more work from the studio, or visit <a href="/about/">About Drunk Yeti</a> for official channels and contact information.</p><p>Check each publication’s release page before downloading or purchasing. It contains the current description, previews and file information for that edition.</p></section>'
    }
    android = (
        'android', 'Android', 'Android games & apps',
        'Find official Drunk Yeti Studio Android releases on Google Play, including card games, screenshots, and device compatibility links.',
    )
    steam = ('steam', 'Steam', 'Games on Steam', 'Explore official Drunk Yeti Steam releases, from idle games and factory management to hovercraft adventures and soundtracks.')
    windows = ("windows", "Microsoft Store", "Windows PC games", "Browse Drunk Yeti Studio Windows PC releases on the Microsoft Store.")
    storefronts = {"android": "Google Play", "steam": "Steam", "windows": "Microsoft Store"}
    for slug,category,title,description in [*CATEGORIES, android, steam, windows]:
        is_android = slug == 'android'
        if storefront := storefronts.get(slug):
            items = [c for c in cards if c.get('storefront') == storefront]
        else:
            items = [c for c in category_cards if c['category'] == category]
        markup = []
        listing_links = []
        for c in items:
            assert urlparse(c['url']).scheme=='https' and urlparse(c['url']).hostname in ('drunkyeti.itch.io','drunkyetistudio.itch.io','store.steampowered.com','play.google.com','apps.microsoft.com','www.crazygames.com','arcade.drunkyetistudio.com')
            img='/'+c['image'].removeprefix('./') if c['image'].startswith('./') else c['image']
            destination = catalog_destination(c)
            listing_links.append(destination)
            store_label = 'Wishlist on Steam' if c.get('storefront') == 'Steam' and c.get('releaseStatus') == 'Coming soon' else 'Get it on Google Play' if c.get('storefront') == 'Google Play' else 'View on Steam' if c.get('storefront') == 'Steam' else 'View on Microsoft Store' if c.get('storefront') == 'Microsoft Store' else 'Play in the arcade' if c.get('storefront') == 'Drunk Yeti Arcade' else 'View on itch.io'
            alternate = microsoft_by_game.get(destination) if slug == "games" and c.get("storefront") is None else None
            alternate_link = store_link(alternate, "Get it from Microsoft", "release") if alternate else ""
            if is_android and c.get('packageId') == 'com.drunkyeti.ortegasauce':
                alternate_link += '<p><a href="https://reviews.handdaily.com/games/ortega-sauce-alexandria/">Read the Hand Daily Reviews feature ↗</a></p>'
            markup.append(
                f'<article><a href="{esc(destination, quote=True)}"><img src="{esc(img, quote=True)}" '
                f'alt="" loading="lazy" width="315" height="250"><h2>{esc(c["title"])}</h2></a>'
                f'<p>{esc(c.get("releaseStatus", ""))}</p>'
                f'<p>{esc(c.get("description") or "See the official release page for details and downloads.")}</p>'
                + store_link(c['url'], store_label + ' ↗', 'release') + alternate_link + '</article>'
            )
        hub={'windows':'play','steam':'play','android':'play','games':'play','tools':'create','assets':'create','mods':'play','soundtracks':'worlds','os':'create','comics':'worlds'}[slug]
        intro=f'<aside class="collection-intro"><p>Looking for a place to start? <a href="/{hub}/">Explore our {"games" if hub=="play" else "creative software" if hub=="create" else "worlds and media"} guide →</a></p></aside>'
        if slug == 'assets':
            preview = '/assets/previews/'
            urls.append(preview)
            search_pages[preview] = ('Godot 4 kit previews', 'Watch Driftwing, Honeyfall, Gloamgate and Bramblekin in action. Compare the planned Core and Complete editions of four upcoming Drunk Yeti Studio asset packs.')
            intro += '<p><a href="/assets/previews/">Preview four upcoming Godot 4 kits →</a></p>'
            intro += ('<p class="studio-links">'
                      + store_link('https://drunkyeti.itch.io/', 'Drunk Yeti on itch.io ↗', 'release')
                      + ' · ' + store_link('https://drunkyetistudio.itch.io/', 'Drunk Yeti Studio on itch.io ↗', 'release')
                      + '</p>')
        if slug == 'tools':
            intro = navigation.PROMO
        if slug == 'soundtracks':
            intro += ('<p>Listen to individual tracks from <a href="https://3ichael7ambert.com/music/releases/the-paper-arcade-2023/">The Paper Arcade</a> '
                      'or explore the catalogs of <a href="https://3ichael7ambert.com/music/">3ichael 7ambert</a> and '
                      '<a href="https://3ichael7ambert.com/music/a-rockets-intensity/">A Rocket’s Intensity</a>.</p>')
        if slug == 'games':
            intro = ('<aside class="collection-intro"><p><a href="/windows/">Browse Microsoft Store releases</a> · <a href="/android/">Browse Android releases</a> · <a href="/steam/">Browse Steam releases</a> · <a href="/steam/#steam-addons">Steam add-ons</a> · <a href="/apple/">Browse App Store releases</a> · <a href="/play/">Find browser games</a> · <a href="/roms/">ROMs &amp; emulation</a> · <a href="/tabletop/board-games/">Browse board games</a></p><p>'
                     + store_link('https://drunkyeti.itch.io/', 'Browse our itch.io catalog ↗', 'release') + ' · '
                     + store_link('https://drunkyetistudio.itch.io/', 'Browse itch.io asset packs ↗', 'release') + '</p></aside>')
        if slug == 'games':
            intro = '<p class="studio-links"><a href="/fortnite/">Explore our Fortnite islands</a> &middot; <a href="/roblox/">Play Yeti Crossroads and ten games on Roblox ↗</a></p>' + intro
        if is_android:
            intro = (
                '<aside class="collection-intro"><p>Each app’s Google Play listing shows whether you can install it on your device. '
                + store_link(DEVELOPER, 'Visit our Google Play developer page ↗', 'release') + '</p>'
                '<p><a href="/games/">Browse all games</a> · <a href="/news/">Read the latest release news</a></p></aside>'
            )
        if slug == 'comics':
            write('comics/index.html', bookshelf.build(recorded_page, ORIGIN))
            urls.append('/comics/')
            continue
        android_development = development_section(items) if is_android else ""
        if android_development:
            intro = '<p class="studio-links"><a href="#android-in-development">Android games in development ↓</a></p>' + intro
        if slug == 'steam':
            intro += '<p class="studio-links"><a href="/drunk-yeti-world/">Drunk Yeti World · Bonus game preview →</a> · <a href="#steam-addons">Browse downloadable game add-ons ↓</a> · <a href="#steam-soundtracks">Soundtracks ↓</a></p>'
            intro += '<p>' + store_link('https://store.steampowered.com/curator/45875400/', 'Follow Drunk Yeti Studio on Steam ↗', 'release') + '</p>'
        if slug == 'windows':
            intro = '<aside class="collection-intro"><p>' + store_link(MICROSOFT_PUBLISHER, 'Browse the Microsoft Store publisher catalog', 'release') + '</p><p><a href="/games/">All games</a> · <a href="/steam/">Steam releases</a> · <a href="/android/">Google Play releases</a></p></aside>'
        if len(items) >= 7:
            intro += ('<div class="dy-filter" data-dy-filter hidden><label for="collection-filter">Filter this collection</label>'
                      '<input type="search" id="collection-filter" placeholder="Title or keyword" maxlength="100"><output aria-live="polite"></output></div>')
        body=intro+'<p class="note"> Availability, prices and platform support are listed on each official release page.</p><div class="grid">'+''.join(markup)+'</div>'+guides.get(slug,'')
        if slug == 'steam':
            # The store catalog remains authoritative for release status. Keep add-ons
            # out of the base-game grid and group by the Steam parent app.
            pairs = list(zip(items, markup))
            addons = [(c, m) for c, m in pairs if c.get('productType') == 'dlc']
            tracks = [(c, m) for c, m in pairs if c['category'] == 'Soundtracks']
            games = [m for c, m in pairs if c.get('productType') != 'dlc' and c['category'] != 'Soundtracks']
            groups = (
                ('The Paper Arcade', '2381810', ('2426480','2426490','2426491','2426510','2426540','2426541','2426542','2431420','2431421')),
                ('Avalanca', '2435520', ('2435550','2435551')),
                ('AR3NA', '2440590', ('2715150','5891010','5891020','5891000','5890990')),
            )
            def app_id(card):
                return urlparse(card['url']).path.split('/')[2]
            body = intro + '<p class="note">Availability, prices and platform support are listed on each official release page.</p>'
            body += '<h2>Base games &amp; standalone releases</h2><div class="grid">' + ''.join(games) + '</div>'
            body += '<h2 id="steam-addons">Steam game add-ons (DLC)</h2><p>These add-ons require their parent game; upcoming titles can be wishlisted on Steam.</p>'
            grouped = set()
            for name, parent, ids in groups:
                group = [(c, m) for c, m in addons if app_id(c) in ids]
                if not group:
                    continue
                grouped.update(app_id(c) for c, _ in group)
                body += f'<h3><a href="https://store.steampowered.com/app/{parent}/">{esc(name)}</a></h3>'
                for label, available in (('Released add-ons', True), ('Coming soon', False)):
                    selected = [m for c, m in group if (c.get('releaseStatus') == 'Released') == available]
                    if selected:
                        body += '<h4>' + label + '</h4><div class="grid">' + ''.join(selected) + '</div>'
            other = [m for c, m in addons if app_id(c) not in grouped]
            if other:
                body += '<h3>Other game add-ons</h3><div class="grid">' + ''.join(other) + '</div>'
            body += '<h2 id="steam-soundtracks">Soundtracks</h2><p>Music releases are listed separately from game add-ons.</p><div class="grid">' + ''.join(m for _, m in tracks) + '</div>'
        body += android_development
        schema={'@context':'https://schema.org','@type':'CollectionPage','name':title,'description':description,'url':ORIGIN+'/'+slug+'/','mainEntity':{'@type':'ItemList','numberOfItems':len(items),'itemListElement':[{'@type':'ListItem','position':i+1,'name':c['title'],'url':ORIGIN+url if url.startswith('/') else url} for i,(c,url) in enumerate(zip(items,listing_links))]}}
        write(slug+'/index.html',recorded_page('/'+slug+'/',title,description,body,schema));urls.append('/'+slug+'/')
    apple_cards = []
    by_slug = {studio_pages.catalog_slug(card['url']): card for card in cards if not card.get('storefront')}
    for product in products:
        if not product.get('appStoreUrl'):
            continue
        artwork = studio_pages.asset(by_slug[product['catalogSlug']])
        apple_cards.append(
            f'<article><a href="{studio_pages.path(product)}">'
            f'<img src="{esc(artwork, quote=True)}" alt="" loading="lazy" width="315" height="250">'
            f'<h2>{esc(product["name"])}</h2></a><p>{esc(product["tagline"])}</p>'
            + store_link(product['appStoreUrl'], 'Download on the App Store ↗', 'release')
            + '</article>'
        )
    for release in json.loads((R / 'apple-releases.json').read_text()):
        coverage = release.get('coverage')
        coverage_link = store_link(coverage['url'], coverage['label'], 'release') if coverage else ''
        apple_cards.append(
            f'<article><h2>{esc(release["name"])}</h2>'
            f'<img src="{esc(release["image"], quote=True)}" alt="" loading="lazy" width="315" height="250">'
            f'<p>{esc(release["description"])}</p>'
            + store_link(release['url'], 'Download on the App Store ↗', 'release')
            + coverage_link
            + '</article>'
        )
    apple_intro = '<p>' + store_link(studio_pages.APPLE_DEVELOPER, 'Browse Drunk Yeti Studio on the App Store ↗', 'release') + '</p>'
    apple_body = apple_intro + '<div class="grid">' + ''.join(apple_cards) + '</div>'
    write('apple/index.html', recorded_page(
        '/apple/', 'Apple App Store games & apps',
        'Browse official Drunk Yeti Studio releases for iPhone, iPad and Mac on the Apple App Store.',
        apple_body,
    ))
    urls.append('/apple/')
    write('help/index.html',recorded_page('/help/','Help & support','Get help with Drunk Yeti accounts, Apple sign-in, purchases, Frostpass, browser games, downloads and Desktop Buddy.', SUPPORT_BODY))
    urls.extend(privacy_urls())
    urls.extend(('/gifs/', '/worlds/field-guide/'))
    urls.append(short_films.build(recorded_page, write, ORIGIN))
    urls.append(game_coverage.build(page, write, cards))
    urls.extend(press_kit.build(recorded_page, write, ORIGIN))
    urls.extend(studio_pages.build(recorded_page, write, cards, products, posts))
    urls.extend(tabletop_site.build(recorded_page, write))
    urls.extend(bookshelf.build_stories(recorded_page, write, ORIGIN))
    urls.extend(web_comics.build(recorded_page, write, ORIGIN))
    urls.extend(news_pages.build(recorded_page, write, posts, product_titles, studio_pages.DISCORD_INVITE))
    urls.append(rss_feeds.build(R, page, write, ORIGIN, cards, products, posts, product_titles,
                               catalog_destination, CATEGORIES, category_cards))
    urls.append(retro_games.build(recorded_page, write, ORIGIN))
    urls.extend(retro_collection.build(recorded_page, write, ORIGIN))
    urls.append(retro_maker.build(recorded_page, write, ORIGIN))
    urls.append(retro_maker.guide(recorded_page,write,ORIGIN))
    # Discover hand-authored public pages on every sitemap and search rebuild.
    curated = [page for directory in ('magazines', 'jams') for page in (R/directory).rglob('index.html')]
    # Only public landing pages belong here. Never discover creator previews,
    # session URLs, sign-in pages or a submitted build by walking /arcade/.
    curated.extend(R/directory/'index.html' for directory in (
        'drunk-yeti-world', 'arcade', 'arcade/creators', 'play/websocket', 'play/rocket-clip',
        'roms/play', 'roms/play-nes', 'giphy'))
    for source_file in sorted(curated):
        if not source_file.is_file():
            continue
        url = '/' + source_file.parent.relative_to(R).as_posix() + '/'
        source = source_file.read_text(encoding='utf-8')
        meta = IndexMetadata(source)
        if not meta.noindex and meta.canonical == ORIGIN + url:
            title = re.sub(r' (?:·|\|) Drunk Yeti (?:Studio|Arcade)$', '', meta.title.strip())
            if title and meta.description:
                search_pages[url] = (title, meta.description)
                urls.append(url)
    if (R / "fortnite/index.html").is_file():
        urls.append("/fortnite/")
        search_pages["/fortnite/"] = ("Fortnite Island Portfolio", "Explore Drunk Yeti Studio islands and find public Fortnite island codes.")
    urls.append(navigation.directory(recorded_page,write,search_pages,ORIGIN))
    navigation.update_static()
    urls = list(dict.fromkeys(urls))
    site_search.build(page, write, search_pages, products, posts, cards)
    article_dates = {news_pages.article_path(post): post.get('updated', post['date']) for post in posts}
    # Keep dates for articles with known editorial updates. The generated
    # directory and tool guides can change independently of a release.
    comic_images = bookshelf.sitemap_images(ORIGIN)
    entries = [
        '<url><loc>' + ORIGIN + url + '</loc>'
        + (f'<lastmod>{article_dates[url]}</lastmod>' if url in article_dates else '')
        + comic_images.get(url, '')
        + short_films.video_sitemap_entry(url, ORIGIN)
        + (retro_games.video_sitemap_entry(ORIGIN) if url == retro_games.PATH else '')
        + '</url>'
        for url in urls
    ]
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">'
          + ''.join(entries) + '</urlset>\n')
    write('robots.txt','User-agent: *\nAllow: /\n\nSitemap: '+ORIGIN+'/sitemap.xml\n')
    print(f'Built {len(urls)} sitemap URLs and {len(CATEGORIES) + len(storefronts)} crawlable collections.')
if __name__=='__main__':main()
