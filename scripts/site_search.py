"""Index public studio pages, release posts, support topics and catalog releases."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote
import board_games
import bookshelf
import toys
import card_games
import retro_games
import retro_collection
import retro_maker
import navigation
import roblox_games

from news_pages import article_path
from studio_pages import path as product_path
from support_page import SEARCH_TOPICS


class IslandIndex(HTMLParser):
    """Read the public cards. Preview links must never be interpreted as island codes."""

    def __init__(self):
        super().__init__()
        self.items = []
        self.outer = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set(attrs.get('class', '').split())
        if self.outer is None:
            if not attrs.get('id') or not (
                tag == 'article' or classes.intersection({'festival-card', 'table-preview', 'peak-feature'})
            ):
                return
            self.outer, self.depth, self.anchor = tag, 1, attrs['id']
            self.field, self.code = None, ''
            self.text = {'title': [], 'description': [], 'terms': []}
        elif tag == self.outer:
            self.depth += 1
        elif tag in ('h2', 'h3'):
            self.field = 'title'
        elif tag == 'p' and not classes and not self.text['description']:
            self.field = 'description'
        elif tag == 'li' or classes.intersection({'festival-meta', 'players'}):
            self.field = 'terms'
        elif tag == 'a' and 'release' in classes:
            match = re.fullmatch(r'https://www\.fortnite\.com/creative/island-codes/(\d{4}-\d{4}-\d{4})', attrs.get('href', ''))
            if not match:
                raise ValueError(f'Check the public Fortnite URL for {self.anchor}')
            self.code = match[1]

    def handle_data(self, text):
        if self.outer and self.field and text.strip():
            self.text[self.field].append(text.strip())

    def handle_endtag(self, tag):
        if tag in ('h2', 'h3', 'p', 'li'):
            self.field = None
        if tag != self.outer:
            return
        self.depth -= 1
        if self.depth:
            return
        title, description, terms = (' '.join(self.text[key]) for key in ('title', 'description', 'terms'))
        if not title or not description:
            raise ValueError(f'Incomplete Fortnite card for {self.anchor}')
        label = 'Fortnite island' if self.code else 'Fortnite preview'
        if self.code:
            description = f'Island code {self.code} · {description}'
        self.items.append(dict(url='/fortnite/#' + self.anchor, title=title + ' on Fortnite',
                               description=description, kind='product', label=label,
                               terms=f'drunkyetistudio {terms} {self.code.replace("-", "")}'.strip()))
        self.outer = None


def fortnite_islands():
    page = Path(__file__).resolve().parents[1] / 'fortnite' / 'index.html'
    parser = IslandIndex()
    parser.feed(page.read_text(encoding='utf-8'))
    parser.close()
    return parser.items


def arcade_games():
    """Read the same static catalog used by the player without evaluating JS."""
    source = Path(__file__).resolve().parents[1] / 'arcade' / 'games.js'
    data = source.read_text(encoding='utf-8').strip().removeprefix('export const games = ').removesuffix(';')
    for game in json.loads(data):
        desktop, mobile = game['desktop'], game['mobile']
        if not (desktop or mobile):
            continue
        device = 'Desktop and mobile' if desktop and mobile else 'Mobile' if mobile else 'Desktop'
        edition = game['edition']
        terms = ['play free browser game arcade', game['id'], game['genre'], edition, device]
        if mobile:
            terms.append('touch phone tablet')
        if edition == 'Online':
            terms.append('multiplayer websocket')
        if 'AR3NA' in game['title']:
            terms.append('arena')
        yield dict(url='/arcade/?game=' + quote(game['id'], safe=''), title=game['title'],
                   description=game.get('about') or f"{game['genre']} · {edition} · {device}",
                   kind='product', label='Play in arcade · ' + edition,
                   desktop=desktop, mobile=mobile, terms=' '.join(terms))


def build(page, write, pages, products, posts, catalog):
    index = []

    def add(url, title, description, kind, label, terms=''):
        result = dict(url=url, title=title, description=description, kind=kind, label=label)
        if terms:
            result['terms'] = terms
        index.append(result)

    curated = {product_path(p): p for p in products}
    articles = {article_path(post): post for post in posts}
    product_types = {'games': 'Game', 'tools': 'Tool', 'comics': 'Comic'}
    add('/', 'Drunk Yeti Studio', 'Independent games, creative software, comics and music.', 'page', 'Studio')
    add('/desktop-buddy/', 'Drunk Yeti Desktop Buddy', 'Download our desktop pet and connect it to the studio website.',
        'product', 'Tool', 'virtual companion desktop Windows Mac macOS Linux mascot')
    if '/arcade/' in pages:
        index.extend(arcade_games())
    if '/fortnite/' in pages:
        index.extend(fortnite_islands())
    for name, _, _, description in roblox_games.GAMES:
        add(roblox_games.PATH + '#' + roblox_games.anchor(name), name + ' on Roblox',
            description, 'product', 'Game', 'Roblox Yeti Crossroads drinkyetistudio')
    for game in retro_collection.SHORTS:
        add(retro_collection.PATH+'brands/#'+game['slug'], game['name']+' · Studio ports',
            game['description'], 'product', 'Retro game',
            'nine consoles retro ROM game download play browser Nintendo N64 Sega Genesis SNES PS1 Game Boy GBA Game Gear Master System '+game['genre']+' '+game['sub'])
    for game in retro_collection.GAMES:
        add(retro_collection.PATH + '#' + game['slug'], game['name'] + ' · Retro edition',
            game['description'], 'product', 'Game',
            'N64 Nintendo 64 SNES Super Nintendo Sega Genesis Mega Drive PS1 PSX Game Gear GBA Game Boy Color Master System 3D z64 sfc md ROM retro emulator play online browser playable download '
            + game['genre'] + ' ' + game['sub'])
        for ext, name, folder, feature in retro_collection.SYSTEMS:
            aliases = retro_collection.ALIASES[ext]
            for key, label, _, _, note, _ in retro_collection.versions(game, [(ext, name, folder, feature)]):
                add(retro_collection.PATH + folder + '/?edition=' + key + '#' + game['slug'],
                    game['name'] + ' · ' + label, note + ' ' + feature, 'product', 'Retro game',
                    'play download ROM emulation ' + aliases + ' ' + game['genre'] + ' ' + game['sub']
                    + (' 3D campaign ' + ' '.join(game['course']['modes']+game['course']['rules']) + (' local multiplayer ' if len(game['course']['modes'])>1 else ' ') + game['course']['name'] + ' ' + ' '.join(game['course']['levels']) if key.endswith('-3d') else ''))
    for game in retro_games.GAMES:
        add(retro_games.PATH + '#' + game['slug'], game['name'] + ' · ' + game['platform'],
            game['description'], 'product', 'Game',
            'arena ar3na retro rom emulator gameplay video youtube screenshots download ' +
            ('gameboy gb studio html5 browser' if game['media'] == 'gb' else 'nesmaker nintendo html5 browser playable'))
    comics = {bookshelf.entry(b)['url']: b for b in bookshelf.editions()}
    for url, (title, description) in pages.items():
        if url in comics:
            index.append(bookshelf.entry(comics[url]))
        elif url == '/arcade/':
            add(url, title, description, 'product', 'Play online', 'play arcade browser games html5 guest games library favorites multiplayer')
        elif url == '/arcade/creators/':
            add(url, title, description, 'product', 'Developer tools', 'developers creator studio publisher arcade submissions submit html5 SDK preview')
        elif url == '/roms/retro/flipper-riot/':
            add(url,title,description,'product','Browser game','Flipper Riot pinball Adventure Circuit Arena Workshop local multiplayer controller 12 players browser game play online')
        elif url == retro_maker.PATH:
            add(url,title,description,'product','Game development tool',retro_maker.KEYWORDS)
        elif url == navigation.GUIDE:
            add(url,title,description,'support','Maker guide','install setup tutorial instructions getting started scripting code commands 3D OBJ model import')
            add(url+'#scripting','Scripting in Retro Maker','Add rewards, triggers, timers and conditions with an editable example.','support','Script reference','retro maker 2.2 2.1 scripting event script programming variables')
            add(url+'#models','Import a 3D model into Retro Maker','Load a Wavefront OBJ and place props on an N64 island.','support','OBJ tutorial','retro maker n64 obj import models meshes 3d')
        elif edition := card_games.BY_URL.get(url):
            label = 'Playing deck' if 'suits' in edition else 'Card game'
            add(url, title, description, 'product', label, card_games.terms(edition))
        elif url == card_games.ARENA:
            add(url, title, description, 'page', 'Trading card game', 'arena tcg trading card game cards signal foundry fast break trap line')
            for item in card_games.PRODUCTS:
                add(url + '#' + item['slug'], 'AR3NA Three Lanes · ' + item['name'] + ' ' + item['kind'],
                    item['description'], 'product', item['kind'], 'arena ar3na trading cards tcg shop buy packs')
            for card in card_games.CARDS:
                add(url + '#' + card['id'], card['name'] + ' · ' + card['id'], card_games.rule(card),
                    'page', 'AR3NA card', ' '.join(['ar3na arena three lanes', card['type'],
                                                   *card['starters'], *card['boosters']]))
        elif toy := toys.BY_URL.get(url):
            add(url, title, description, 'product', toy['kind'], toys.terms(toy))
        elif game := board_games.BY_URL.get(url):
            add(url, title, description, 'product', 'Board game', board_games.terms(game))
        elif product := curated.get(url):
            terms = ' '.join((product['description'], product['edition']))
            add(url, title, description, 'product', product_types.get(product['section'], 'Project'), terms)
        elif post := articles.get(url):
            terms = ' '.join(post['body'])
            if related := curated.get(post.get('product')):
                terms += ' ' + related['name']
            add(url, title, description, 'news', 'News', terms)
        else:
            kind, label = ('support', 'Support') if url == '/help/' else ('page', 'Page')
            add(url, title, description, kind, label)

    for anchor, title, description in SEARCH_TOPICS:
        add(f'/help/#{anchor}', title, description, 'support', 'Support')
    for release in catalog:
        if release['url']==retro_maker.STORE:continue
        storefront = release.get('storefront') or release['category']
        terms = [release['category'], *(release.get('platforms') or [])]
        if release.get('browser'):
            terms.append('play in browser')
        if release.get('frostpass') is True:
            terms.append('Yeti Frostpass')
        add(release['url'], release['title'], release.get('description') or '', 'release',
            f'Release · {storefront}', ' '.join(terms))
    write('assets/site-search.json', json.dumps(index, ensure_ascii=False, separators=(',', ':')) + '\n')

    description = 'Find games, action figures, tools, studio news and support.'
    body = '''
    <form class="site-search-form" action="/search/" method="get" role="search" data-studio-search>
        <label class="sr-only" for="site-query">Search the studio</label>
        <input type="search" id="site-query" name="q" placeholder="Search games, tools, guides and support" maxlength="120" required>
        <button class="button ink" type="submit">Search</button>
    </form>
    <div class="dy-jumps"><a href="/arcade/">Play in the arcade</a><a href="/arcade/creators/">Developer portal</a><a href="/tools/retro-maker/">Retro Maker 2.2</a><a href="/roms/">ROMs &amp; emulation</a><a href="/play/">Play online</a><a href="/explore/">Browse the directory</a></div>
    <div data-search-results>
        <p role="status" data-search-status>Enter a title, topic, or platform.</p>
        <ol class="site-search-list" data-search-list></ol>
    </div>
    <noscript><p>Enable JavaScript to search, or browse <a href="/games/">Games</a>,
    <a href="/tools/">Tools</a>, <a href="/news/">News</a>, and <a href="/help/">Support</a>.</p></noscript>
    <script type="module" src="/studio-search.js?v=22"></script>
    '''
    write('search/index.html', page('/search/', 'Search the studio', description, body, indexable=False))
