"""Build permanent comic pages alongside the interactive reader."""
from pathlib import Path
from html import escape
import json

ROOT = Path(__file__).resolve().parents[1]
PATH = '/comics/'
TITLE = 'Comics & illustrated stories'
DESCRIPTION = ('Read original comics online, from XERO and Snowlight to Moly, Bart & Skid. '
               'Explore the stories behind Drunk Yeti games and pick up where you left off.')
STORIES = json.loads((ROOT/'comics/stories.json').read_text(encoding='utf8'))


def editions():
    books = json.loads((ROOT/'comics/reader/editions.json').read_text(encoding='utf8'))
    return [{**b, **STORIES[b['id']]} for b in books]


def entry(b):
    return dict(url=PATH + b['id'] + '/', title=b['title'], description=b['summary'],
                kind='product', label='Comic', terms='book reader graphic novel ' + b.get('creator','3ichael 7ambert'))


def cover(b):
    return PATH + 'reader/covers/' + b['id'] + '.webp'


def reader(b):
    return PATH + 'reader/?book=' + b['id']


def book_page(b, origin):
    path = entry(b)['url']
    url = origin + path
    author = b.get('creator', '3ichael 7ambert')
    read = reader(b)
    catalog = 'https://3ichael7ambert.com/books/' + b['catalog'] + '/'
    entity = {
        '@type':'Book', '@id':url + '#book', 'name':b['title'], 'url':url,
        'image':origin + cover(b), 'description':b['summary'], 'numberOfPages':b['pages'],
        'author':{'@type':'Person','name':author}, 'inLanguage':'en', 'isAccessibleForFree':True,
        'publisher':{'@type':'Organization','name':'Drunk Yeti','url':origin+'/'},
        'mainEntityOfPage':url, 'sameAs':catalog,
        'potentialAction':{'@type':'ReadAction', 'target':origin + read}
    }
    if author == '3ichael 7ambert':
        entity['author']['url'] = 'https://3ichael7ambert.com/'
    trail = [('/', 'Studio'), (PATH, 'Comics'), (path, b['title'])]
    crumbs = {'@type':'BreadcrumbList','itemListElement':[
        {'@type':'ListItem', 'position':i, 'name':title, 'item':origin + link}
        for i,(link,title) in enumerate(trail,1)]}
    graph = {'@context':'https://schema.org', '@graph':[entity, crumbs]}
    game = f'<a href="{escape(b["game"])}">{escape(b["gameLabel"])}</a>' if b.get('game') else ''
    title = escape(b['title'])
    body = (
        '<nav aria-label="Breadcrumb"><a href="/">Studio</a> / <a href="/comics/">Comics</a> / ' + title + '</nav>'
        '<section class="project-lead"><div>'
        f'<h2>Read online</h2><p>{escape(author)} · {b["pages"]} pages</p>'
        f'<p>{escape(b["detail"])}</p><div class="product-actions">'
        f'<a class="button ink" href="{read}">Open comic</a>{game}</div>'
        f'<p><a href="{catalog}">View the book listing</a></p></div>'
        f'<a href="{read}" aria-label="Read {title}"><img src="{cover(b)}" alt="Cover of {title}" '
        'style="display:block;width:100%;height:auto;max-height:62vh;object-fit:contain" fetchpriority="high"></a></section>')
    return body, graph


READING_PATHS = (
    ('Races on the road and on the mountain', ('klay-karts', 'snowlight', 'xero')),
    ('Adventures on the drawing table', ('penpals', 'penpals-midnight', 'riggins', 'mikeyland')),
    ('When the page becomes a world', ('kingdom-kitty', 'hope-and-despair', 'collision-course')),
    ('A day in someone else’s shoes', ('figure', 'dillingham', 'drunk-yeti')),
    ('Unexpected traveling companions', ('ex-can-spray', 'moly-bart-skid', 'hope-and-despair')),
    ('Stories in line and gesture', ('deathwish', 'figure', 'mikeyland')),
    ('Up in the mountains', ('snowlight', 'drunk-yeti', 'riggins')),
)


def more_stories(b, books):
    by_id = {book['id']: book for book in books}
    sections = []
    for theme, group in READING_PATHS:
        if b['id'] not in group:
            continue
        links = []
        for key in group:
            if key != b['id']:
                other = by_id[key]
                links.append(f'<li><a href="{entry(other)["url"]}">{escape(other["title"])}</a>'
                             f' · {other["pages"]} pages</li>')
        sections.append(f'<h3>{escape(theme)}</h3><ul>{"".join(links)}</ul>')
    if not sections:
        return ''
    return '<section class="callout"><h2>Read next</h2>' + ''.join(sections) + '</section>'


def build_stories(page, write, origin):
    books = editions()
    paths = []
    for b in books:
        path = entry(b)['url']
        if b['id'] == 'moly-bart-skid':
            continue  # This title also has a storefront page in studio_pages.
        body, graph = book_page(b, origin)
        body += more_stories(b, books)
        write(path.strip('/')+'/index.html',page(path,b['title'],b['summary'],body,graph,image=cover(b)))
        paths.append(path)
    return paths


def game_links(path):
    titles = [b for b in editions() if b.get('game') == path]
    if not titles:
        return ''
    links = ''.join(f'<li><a href="{entry(b)["url"]}">{escape(b["title"])}</a> · {b["pages"]} pages</li>' for b in titles)
    return f'<section class="callout"><h2>Read the comics</h2><ul>{links}</ul></section>'


def sitemap_images(origin):
    images = {entry(b)['url']:cover(b) for b in editions()}
    for ep in json.loads((ROOT/'comics/web/episodes.json').read_text(encoding='utf8')):
        images[f'/comics/web/{ep["slug"]}/'] = f'/comics/web/art/{ep["id"]}-{ep["slug"]}.jpg'
    for image in images.values():
        if not (ROOT / image.lstrip('/')).is_file():
            raise ValueError('Missing comic art ' + image)
    return {url:'<image:image><image:loc>' + origin + src + '</image:loc></image:image>'
            for url,src in images.items()}


def build(page,origin):
    books = editions()
    cards = []
    for i,b in enumerate(books):
        ident,title=b['id'],escape(b['title'])
        url=entry(b)['url']
        game = f'<a class="tie" href="{escape(b["game"])}">Play game</a>' if b.get('game') else ''
        loading = 'lazy' if i >= 3 else 'eager'
        cards.append(f'<article class="issue" data-id="{ident}"><a class="cover" href="{url}">'
                     f'<img src="{cover(b)}" loading="{loading}" decoding="async" alt="">'
                     f'<h2>{title}</h2></a><div><a class="read" href="{reader(b)}" aria-label="Read {title} online">Read <span>{b["pages"]} pages</span></a>{game}</div></article>')
    body = ('<link rel="stylesheet" href="/comics/shelves.css"><script src="/comics/shelves.js" defer></script>'
            '<div class="comic-menu"><label>Find a story <input type="search" placeholder="Try XERO or Klay Karts"></label>'
            '<button type="button" id="shuffle">Surprise me</button><a href="/comics/web/">Webcomic</a></div>'
            '<div class="resume" hidden></div>'
            f'<p id="count" role="status">{len(books)} online editions</p><div class="shelves">{"".join(cards)}</div>'
            '<section class="more-stories"><h2>Beyond the bookshelf</h2><p><a href="/comics/web/">Drunk Yeti Webcomic</a> · Alpine misadventures with Yeti and his raccoon hiking buddy.</p>'
            '<p>Follow the letter in <a href="/comics/penpals/">PenPals</a>, then return to the drawing table for <a href="/comics/penpals-midnight/">The Midnight Makeover</a>.</p>'
            '<p>Race with Odonis in <a href="/comics/snowlight/">Snowlight</a> or take a lap with Skip in <a href="/comics/klay-karts/">Klay Karts</a>. '
            'For music from the studio, browse the <a href="/soundtracks/">game soundtracks</a>.</p>'
            '<p><a href="/comics/moly-bart-skid/">Moly, Bart &amp; Skid</a> · Find the original release and more editions.</p>'
            '<p><a href="https://3ichael7ambert.com/books/odonis-orphane-the-unwritten-line/">Odonis Orphane: The Unwritten Line</a> · Find a print edition or '
            '<a href="/games/odonis-orphane-event-horizon/">explore Event Horizon</a>.</p>'
            '<p>Raiders · Explore the story in <a href="https://drunkyeti.itch.io/raiders-sunday-lines">Sunday Lines</a> and <a href="https://drunkyeti.itch.io/raiders-margin-play">Margin Play</a>.</p>'
            '<p><a href="https://3ichael7ambert.com/books/">Explore the author’s art, photography and memoirs</a></p></section>')
    items=[{'@type':'ListItem','position':i,'name':b['title'],'url':origin+entry(b)['url']} for i,b in enumerate(books,1)]
    schema={'@context':'https://schema.org','@type':'CollectionPage','name':TITLE,'description':DESCRIPTION,
            'url':origin+PATH,'mainEntity':{'@type':'ItemList','numberOfItems':len(items),'itemListElement':items}}
    return page(PATH,TITLE,DESCRIPTION,body,schema,image=cover(books[0]))
