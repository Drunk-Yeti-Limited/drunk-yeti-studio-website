"""Check the buyer-facing page before promoting each full-art edition."""
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen
import json
import re
from illustrated_mpc import Listing

EDITIONS = json.loads(Path(__file__).with_suffix('.json').read_text())
URL = re.compile(r'https://www\.makeplayingcards\.com/sell/marketplace/[a-z0-9-]+-full-art-playing-cards\.html')


def matches(body, edition):
    page = Listing()
    page.feed(body)
    page.close()
    return (page.cart and 'https://www.makeplayingcards.com/sell/drunkyetistudio' in body.lower()
            and page.fields.get('identifier', '').strip() == edition['id']
            and ' '.join(page.fields.get('title', '').split()) == edition['name']
            and page.fields.get('price', '').strip() == '$18.65'
            and 'Number of cards: 54' in page.items)


def available(edition):
    url = edition['url']
    if not URL.fullmatch(url):
        return False
    try:
        req = Request(url, headers={'User-Agent': 'DrunkYetiStudio/1.0 (+https://www.drunkyetistudio.com/tabletop/card-games/)'})
        with urlopen(req, timeout=8) as response:
            return (response.status == 200 and response.geturl() == url
                    and matches(response.read(1_000_000).decode('utf-8', 'replace'), edition))
    except (OSError, ValueError, EOFError, HTTPException) as error:
        print(f'MPC check deferred for {edition["id"]} ({type(error).__name__})')
        return False


def activate(decks, check=available):
    pending = [(deck, item) for deck in decks
               if deck.get('suits') == 4 and deck.get('style') == 'Full-art preview'
               and (item := EDITIONS.get(deck.get('code')))
               and deck['slug'] == item['slug'] and deck['shop'] == item['original']]
    count = 0
    with ThreadPoolExecutor(max_workers=3) as pool:
        for (deck, item), ready in zip(pending, pool.map(check, [pair[1] for pair in pending])):
            if ready:
                deck.update(shop=item['url'], mpc_id=item['id'], style='Full-art deck')
                print(f'Activated {deck["slug"]} on MPC ({item["id"]})')
                count += 1
    return count
