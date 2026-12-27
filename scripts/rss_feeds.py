"""Build subscriptions from the same public content as the studio site."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape
import json
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET

from itch_profiles import HOSTS
from news_pages import article_path
from web_comics import PATH as COMICS_PATH, art_path, episode_path

DIRECTORY = '/news/feeds/'
ATOM = 'http://www.w3.org/2005/Atom'
MEDIA = 'http://search.yahoo.com/mrss/'


@dataclass(frozen=True)
class Entry:
    title: str
    url: str
    summary: str
    category: str = ''
    image: str = ''
    date: str = ''


def build(root, page, write, origin, cards, products, posts, product_titles, destination, categories, category_cards):
    groups = defaultdict(list)
    ET.register_namespace('atom', ATOM)
    ET.register_namespace('media', MEDIA)

    def address(url):
        return urljoin(origin + '/', url)

    def register(group, title, slug, section, description, entries=None):
        path = f'{DIRECTORY}{slug}.xml' if slug else '/news/feed.xml'
        if entries is not None:
            if not entries:
                return
            rss = ET.Element('rss', version='2.0')
            channel = ET.SubElement(rss, 'channel')
            ET.SubElement(channel, 'title').text = f'Drunk Yeti Studio · {title}'
            ET.SubElement(channel, 'link').text = address(section)
            ET.SubElement(channel, 'description').text = description
            ET.SubElement(channel, 'language').text = 'en-US'
            ET.SubElement(channel, f'{{{ATOM}}}link', href=address(path), rel='self', type='application/rss+xml')
            seen = set()
            for entry in entries:
                link = address(entry.url)
                if link in seen:
                    continue
                seen.add(link)
                item = ET.SubElement(channel, 'item')
                for key, value in [('title', entry.title), ('link', link), ('guid', link), ('description', entry.summary)]:
                    ET.SubElement(item, key).text = value
                if entry.category:
                    ET.SubElement(item, 'category').text = entry.category
                if entry.image:
                    ET.SubElement(item, f'{{{MEDIA}}}thumbnail', url=address(entry.image))
                if entry.date:
                    published = datetime.fromisoformat(entry.date).replace(tzinfo=timezone.utc)
                    ET.SubElement(item, 'pubDate').text = format_datetime(published)
            write(path.lstrip('/'), ET.tostring(rss, encoding='unicode', xml_declaration=True))
        groups[group].append((title, path, section, description))

    def news_entry(post):
        return Entry(post['title'], article_path(post), post['summary'],
                     post.get('category', 'News'), post.get('image', ''), post['date'])

    register('Studio news', 'Studio news', None, '/news/', 'Official studio news and development notes.')
    register('Studio news', 'Devlogs', 'devlogs', '/news/', 'Development notes and behind-the-scenes stories.',
             [news_entry(post) for post in posts if post.get('category') == 'Devlog'])
    register('Studio news', 'Announcements', 'announcements', '/news/', 'Studio announcements and release updates.',
             [news_entry(post) for post in posts if post.get('category') != 'Devlog'])
    platforms = [
        ('android', 'Google Play', 'play.google.com'),
        ('apple', 'Apple App Store', 'apps.apple.com'),
        ('windows', 'Microsoft Store', 'apps.microsoft.com'),
        ('steam', 'Steam', 'store.steampowered.com'),
        ('itch', 'itch.io', 'drunkyeti.itch.io'),
        ('crazygames', 'CrazyGames', 'www.crazygames.com'),
    ]
    for slug, title, host in platforms:
        entries = [news_entry(post) for post in posts if any(
            urlsplit(link['url']).hostname in (HOSTS if slug == 'itch' else (host,)) or urlsplit(link['url']).path == f'/{slug}/'
            and urlsplit(link['url']).hostname == urlsplit(origin).hostname
            for link in post.get('links', []))]
        register('Studio news', f'{title} news', f'news-{slug}', '/news/',
                 f'Studio news posts with {title} links.', entries)

    by_product = defaultdict(list)
    for post in posts:
        if post.get('product'):
            by_product[post['product']].append(news_entry(post))
    for route, entries in sorted(by_product.items()):
        slug = route.strip('/').replace('/', '-')
        register('Project updates', product_titles[route], f'updates-{slug}', route,
                 f'News and development updates for {product_titles[route]}.', entries)

    def catalog_entry(card, *, storefront=False):
        return Entry(card['title'].replace('\u200b', '').strip(),
                     card['url'] if storefront else destination(card),
                     card.get('description') or 'See the official listing for release details.',
                     card['category'], card['image'])

    for slug, category, title, description in categories:
        register('Studio catalog', title, slug, f'/{slug}/', description,
                 [catalog_entry(card) for card in category_cards if card['category'] == category])
    register('Studio catalog', 'Browser games', 'browser-games', '/play/', 'Games with a browser-playable version.',
             [catalog_entry(card) for card in cards if card['category'] == 'Games' and card.get('browser')])
    register('Studio catalog', 'Yeti Frostpass catalog', 'frostpass', '/#work',
             'Public listings that mention Yeti Frostpass. Check each project for current inclusion.',
             [catalog_entry(card) for card in cards if card.get('frostpass')])
    for slug, store, section in [('android', 'Google Play', '/android/'), ('windows', 'Microsoft Store', '/windows/'),
                                 ('steam', 'Steam', '/steam/')]:
        register('Store catalogs', store, slug, section, f'Drunk Yeti Studio listings on {store}.',
                 [catalog_entry(card, storefront=True) for card in cards if card.get('storefront') == store])
    register('Store catalogs', 'itch.io', 'itch', '/games/', 'Drunk Yeti Studio listings on itch.io.',
             [catalog_entry(card, storefront=True) for card in cards if urlsplit(card['url']).hostname in HOSTS])
    apple = [Entry(product['name'], product['appStoreUrl'], product['tagline'], 'Apple App Store')
             for product in products if product.get('appStoreUrl')]
    apple.extend(Entry(release['name'], release['url'], release['description'], 'Apple App Store', release['image'])
                 for release in json.loads((root / 'apple-releases.json').read_text()))
    register('Store catalogs', 'Apple App Store', 'apple', '/apple/', 'iPhone and iPad games and apps.', apple)

    tabletop = json.loads((root / 'assets/tabletop/catalog.json').read_text())
    tabletop_entries = [
        Entry(product['title'], product['buy_url'], product['description'], 'Tabletop product',
              product['image'], tabletop['updated'])
        for product in tabletop['products']
    ]
    tabletop_entries.extend(
        Entry(f"{card['id']} · {card['title']}", f"/tabletop/#{card['id']}",
              f"{card['title']} — {card['kind']} card art from {card['world']} in Yeti Crossroads: Riftbreak Series 1.",
              'Card gallery', card['image'], tabletop['updated'])
        for card in tabletop['cards']
    )
    register('Studio catalog', 'Yeti Crossroads: Riftbreak', 'tabletop', '/tabletop/',
             'Riftbreak Series 1 printed products and card art from Drunk Yeti Studio.', tabletop_entries)

    episodes = json.loads((root / 'comics/web/episodes.json').read_text())
    comic_entries = [Entry(episode['title'], episode_path(episode), episode['description'], 'Webcomic', art_path(episode))
                     for episode in reversed(episodes)]
    register('Studio catalog', 'Drunk Yeti Webcomic', 'webcomic', COMICS_PATH, 'Episodes of the original Drunk Yeti Webcomic.', comic_entries)
    register('Studio news', 'Studio digest', 'digest', DIRECTORY, 'News, webcomic episodes, games, and creative tools in one feed.',
             [news_entry(post) for post in posts] + comic_entries + [catalog_entry(card) for card in cards] + tabletop_entries)

    opml = ET.Element('opml', version='2.0')
    ET.SubElement(ET.SubElement(opml, 'head'), 'title').text = 'Drunk Yeti Studio RSS subscriptions'
    body = ET.SubElement(opml, 'body')
    sections = []
    alternate = []
    for group, subscriptions in groups.items():
        outline = ET.SubElement(body, 'outline', text=group)
        rows = []
        for title, path, section, summary in subscriptions:
            ET.SubElement(outline, 'outline', type='rss', text=title, title=title,
                          xmlUrl=address(path), htmlUrl=address(section))
            rows.append(f'<li><a href="{path}">{escape(title)}</a> — {escape(summary)}</li>')
            if path != '/news/feed.xml':
                alternate.append(f'<link rel="alternate" type="application/rss+xml" title="{escape(title, quote=True)}" href="{path}">')
        sections.append(f'<section class="callout"><h2>{escape(group)}</h2><ul>{"".join(rows)}</ul></section>')
    write((DIRECTORY + 'subscriptions.opml').lstrip('/'), ET.tostring(opml, encoding='unicode', xml_declaration=True))
    html = page(DIRECTORY, 'RSS subscriptions', 'Follow releases, devlogs, platforms, projects, and webcomic episodes from Drunk Yeti Studio.',
                '<p><a class="button ink" href="/news/feeds/subscriptions.opml" download>Download all feeds (OPML)</a></p>'
                '<p><a href="https://3ichael7ambert.com/feeds/">3ichael 7ambert feeds</a></p>' + ''.join(sections))
    write((DIRECTORY + 'index.html').lstrip('/'), html.replace('</head>', ''.join(alternate) + '</head>', 1))
    return DIRECTORY
