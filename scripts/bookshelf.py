"""Online editions live independently of storefront listings."""
from pathlib import Path
from html import escape
import json
ROOT = Path(__file__).resolve().parents[1]
PATH = '/comics/'
TITLE = 'Comics & illustrated stories'
DESCRIPTION = 'Read Drunk Yeti comics online. Find a game, turn the page and pick up where you left off.'
def editions():
    return json.loads((ROOT/'comics/reader/editions.json').read_text(encoding='utf8'))
def entry(b):
    return dict(url=PATH+'reader/?book='+b['id'], title=b['title'],
                description=f'Read online · {b["pages"]} pages',kind='product',label='Comic',
                terms='book reader graphic novel comic illustrated game 3ichael 7ambert')
def build(page,origin):
    books = editions()
    cards = []
    for b in books:
        ident,title=b['id'],escape(b['title'])
        url=entry(b)['url']
        game = f'<a class="tie" href="{escape(b["game"])}">Play game</a>' if b.get('game') else ''
        cards.append(f'<article class="issue" data-id="{ident}"><a class="cover" href="{url}">'
                     f'<img src="/comics/reader/covers/{ident}.webp" loading="lazy" decoding="async" alt="">'
                     f'<h2>{title}</h2></a><div><a class="read" href="{url}">Read <span>{b["pages"]} pages</span></a>{game}</div></article>')
    body = ('<link rel="stylesheet" href="/comics/shelves.css"><script src="/comics/shelves.js" defer></script>'
            '<div class="comic-menu"><label>Find a story <input type="search" placeholder="Try XERO or Klay Karts"></label>'
            '<button type="button" id="shuffle">Surprise me</button><a href="/comics/web/">Webcomic</a></div>'
            '<div class="resume" hidden></div>'
            f'<p id="count" role="status">{len(books)} online editions</p><div class="shelves">{"".join(cards)}</div>'
            '<section class="more-stories"><h2>Beyond the bookshelf</h2><p><a href="/comics/web/">Drunk Yeti Webcomic</a> · Alpine misadventures with Yeti and his raccoon hiking buddy.</p>'
            '<p><a href="/comics/moly-bart-skid/">Moly, Bart &amp; Skid</a> · Find the original release and more editions.</p>'
            '<p><a href="https://3ichael7ambert.com/books/odonis-orphane-the-unwritten-line/">Odonis Orphane: The Unwritten Line</a> · Find a print edition or '
            '<a href="/games/odonis-orphane-event-horizon/">explore Event Horizon</a>.</p>'
            '<p>Raiders · Explore the story in <a href="https://drunkyeti.itch.io/raiders-sunday-lines">Sunday Lines</a> and <a href="https://drunkyeti.itch.io/raiders-margin-play">Margin Play</a>.</p>'
            '<p><a href="https://3ichael7ambert.com/books/">Explore the author’s art, photography and memoirs</a></p></section>')
    items=[{'@type':'ListItem','position':i,'name':b['title'],'url':origin+entry(b)['url']} for i,b in enumerate(books,1)]
    schema={'@context':'https://schema.org','@type':'CollectionPage','name':TITLE,'description':DESCRIPTION,
            'url':origin+PATH,'mainEntity':{'@type':'ItemList','numberOfItems':len(items),'itemListElement':items}}
    return page(PATH,TITLE,DESCRIPTION,body,schema)
