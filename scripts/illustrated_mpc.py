"""Promote each standalone edition once MPC serves the approved product at its own URL."""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen
import json
import re

EDITION = json.loads(Path(__file__).with_suffix('.json').read_text())
PRODUCT_URL = re.compile(r'https://www\.makeplayingcards\.com/sell/marketplace/[a-z0-9-]+-illustrated-edition\.html')


class Listing(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = {}
        self.active = {}
        self.items = []
        self.cart = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'h1' and attrs.get('id') == 'div_project_name':
            self.active[tag] = 'title'
        if tag == 'span' and attrs.get('itemprop') in ('identifier', 'price'):
            self.active[tag] = attrs['itemprop']
        if tag == 'li':
            self.active[tag] = 'item'
            self.fields['item'] = ''
        if attrs.get('id') == 'divAddToCart':
            self.cart = True

    def handle_endtag(self, tag):
        key = self.active.pop(tag, None)
        if key == 'item':
            self.items.append(' '.join(self.fields['item'].split()))

    def handle_data(self, data):
        for key in self.active.values():
            self.fields[key] = self.fields.get(key, '') + data


def matches(body, item):
    # An unpublished MPC destination can be a soft 404 with HTTP status 200.
    page = Listing()
    page.feed(body)
    page.close()
    fields = page.fields
    return (page.cart
            and fields.get('identifier', '').strip() == item['id']
            and fields.get('title', '').strip().lower().endswith('illustrated edition')
            and fields.get('price', '').strip() == '$' + item['usd']
            and 'Number of cards: ' + str(item['total']) in page.items)


def published(item):
    address = item['url']
    if not PRODUCT_URL.fullmatch(address):
        return False
    try:
        req = Request(address, headers={'User-Agent': 'DrunkYetiStudio/1.0 (+https://www.drunkyetistudio.com/tabletop/card-games/)'})
        with urlopen(req, timeout=8) as response:
            if response.status != 200 or response.geturl() != address:
                return False
            return matches(response.read(1_000_000).decode('utf-8', 'replace'), item)
    except (OSError, ValueError, EOFError, HTTPException) as exc:
        print(f'MPC check deferred for {item["id"]} ({type(exc).__name__})')
        return False


def is_live(game):
    return game['shop'] == EDITION.get(game['slug'], {}).get('url')


def activate(games, check=published):
    """Only replace exact original links. Keep all published and manually changed links."""
    pending = [(game, EDITION[game['slug']]) for game in games
               if 'suits' not in game and game['slug'] in EDITION
               and EDITION[game['slug']].get('original')
               and game['shop'] == EDITION[game['slug']]['original']]
    if not pending:
        return 0
    count = 0
    with ThreadPoolExecutor(max_workers=3) as workers:
        results = workers.map(check, [item for _, item in pending])
        for (game, item), ready in zip(pending, results):
            if ready:
                game.update(shop=item['url'], count=item['total'])
                print(f'Activated {game["slug"]} on MPC ({item["id"]})')
                count += 1
    return count
