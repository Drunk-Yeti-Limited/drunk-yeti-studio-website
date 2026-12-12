"""Generate the Drunk Yeti tabletop catalog from its editable JSON manifest."""
from __future__ import annotations

from pathlib import Path
import html
import json
import board_games
import toys
import card_games

ROOT = Path(__file__).resolve().parents[1]
E = html.escape


def build(page, write):
    catalog = json.loads((ROOT / "assets/tabletop/catalog.json").read_text())
    products = catalog["products"]
    cards = catalog["cards"]
    if len(cards) != catalog["card_count"]:
        raise ValueError("Tabletop card count does not match the catalog manifest")

    product_markup = []
    for product in products:
        image = E(product["image"], quote=True)
        buy_url = E(product["buy_url"], quote=True)
        image_alt = E(product["image_alt"], quote=True)
        secondary = ""
        if product.get("secondary_image"):
            secondary = (
                '<div class="tt-product-secondary">'
                f'<img src="{E(product["secondary_image"], quote=True)}" alt="{E(product.get("secondary_alt", product["title"] + " back panel"), quote=True)}" loading="lazy">'
                '<span>Back panel</span></div>'
            )
        product_markup.append(
            f'<article class="tt-product-card" id="product-{E(product["product_id"], quote=True)}">'
            f'<a class="tt-product-art" href="{buy_url}" target="_blank" rel="noopener noreferrer">'
            f'<img src="{image}" alt="{image_alt}" loading="lazy" decoding="async">'
            '<span class="tt-shop-overlay">Shop this release ↗</span></a>'
            f'<div class="tt-product-copy"><p class="tt-product-kind">{E(product["kind"])}</p>'
            f'<h3>{E(product["title"])}</h3><p>{E(product["description"])}</p>'
            f'{secondary}<a class="button ink tt-buy" href="{buy_url}" target="_blank" rel="noopener noreferrer">Buy on QPMN ↗</a>'
            f'</div></article>'
        )

    worlds = sorted({card["world"] for card in cards}, key=str.casefold)
    options = ''.join(f'<option value="{E(world, quote=True)}">{E(world)}</option>' for world in worlds)
    card_markup = []
    for card in cards:
        image = E(card["image"], quote=True)
        title = E(card["title"])
        world = E(card["world"])
        kind = E(card["kind"])
        card_markup.append(
            f'<figure class="tt-card" id="{E(card["id"], quote=True)}" data-world="{E(card["world"], quote=True)}" data-search="{E((card["id"] + " " + card["title"] + " " + card["world"] + " " + card["kind"]).casefold(), quote=True)}">'
            f'<a class="tt-card-art" href="{image}" aria-label="Open {E(card["id"] + " " + card["title"])} artwork">'
            f'<img src="{image}" alt="{E(card["id"] + " — " + card["title"] + ", " + card["world"])}" loading="lazy" decoding="async"></a>'
            f'<figcaption><span class="tt-card-id">{E(card["id"])}</span><strong>{title}</strong>'
            f'<span>{world}</span><span class="tt-card-kind">{kind}</span></figcaption></figure>'
        )

    description = (
        "Shop Drunk Yeti Studio toys and action figures, browse physical board games "
        "find card games and multi-suit decks, and explore AR3NA and Riftbreak cards."
    )
    items = [(toy['name'], toys.SITE + url) for url, toy in toys.BY_URL.items()]
    items.extend((game['title'], toys.SITE + url) for url, game in board_games.BY_URL.items())
    items.extend((g["title"], toys.SITE + url) for url, g in card_games.BY_URL.items())
    items.extend((p['title'], p['buy_url']) for p in products)
    schema = {
        "@context": "https://schema.org", "@type": "CollectionPage", "name": "Tabletop & toys",
        "description": description, "url": toys.SITE + "/tabletop/",
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(items),
            "itemListElement": [{"@type": "ListItem", "position": i, "name": name, "url": url}
                                for i, (name, url) in enumerate(items, 1)]}
    }
    body = ('<div class="dy-title"><h1>Tabletop &amp; toys</h1>'
            '<a href="/tabletop/toys/">All toys &amp; action figures</a></div>'
            + toys.showcase(len(board_games.GAMES), len(cards)) + card_games.gateway()) + (
        '<section id="riftbreak" class="tt-hero" aria-labelledby="tt-hero-title"><div class="tt-hero-copy">'
        '<p class="eyebrow">CARD GAMES · DRUNK YETI STUDIO</p>'
        '<p class="tt-brandline">YETI CROSSROADS</p><h2 id="tt-hero-title">Riftbreak<br><em>Series 1</em></h2>'
        '<p>Build a crew from worlds across the Drunk Yeti catalog. Play cards into three lanes, read the board, and race to eight points.</p>'
        '<div class="tt-hero-actions"><a class="button tt-bright" href="#shop">Shop the set ↓</a><a class="tt-rss" href="#how-to-play">Learn how to play ↓</a><a class="tt-rss" href="#card-gallery">Browse all 60 cards ↓</a>'
        '<a class="tt-rss" href="/news/feeds/tabletop.xml">Follow tabletop updates via RSS ↗</a></div>'
        '<ul class="tt-facts"><li><strong>60</strong><span>card designs</span></li><li><strong>3</strong><span>lanes</span></li><li><strong>8</strong><span>points to win</span></li></ul></div>'
        '<div class="tt-hero-fan" aria-label="Riftbreak Series 1 card artwork">'
        '<img class="tt-fan-back" src="/assets/tabletop/card-back.webp" alt="Shared Riftbreak card back">'
        '<img class="tt-fan-card tt-fan-left" src="/assets/tabletop/cards/YC-013.webp" alt="Xero card artwork">'
        '<img class="tt-fan-card tt-fan-right" src="/assets/tabletop/cards/YC-001.webp" alt="Drunk Yeti card artwork">'
        '<img class="tt-fan-card tt-fan-center" src="/assets/tabletop/cards/YC-032.webp" alt="Snowbound Shelter card artwork"></div></section>'
        '<section class="tt-shop" id="shop" aria-labelledby="tt-shop-title"><div class="tt-section-heading">'
        '<div><p class="eyebrow">SERIES 1 · PRINTED CARD PRODUCTS</p><h2 id="tt-shop-title">Choose your pack.</h2></div>'
        '<p>Choose an 8-card booster to expand your collection, a 24-card starter deck to get playing, or the <a href="#product-888530895">Fixed-Access Pack</a> for a set lineup. QPMN lists current options and prices.</p></div>'
        '<div class="tt-product-grid">' + ''.join(product_markup) + '</div></section>'
        '<section class="tt-rules" id="how-to-play" aria-labelledby="tt-rules-title"><div><p class="eyebrow">QUICK START</p>'
        '<h2 id="tt-rules-title">Three lanes.<br><em>One shifting battle.</em></h2>'
        '<p>Each player deploys Crew and Tactic cards across three lanes over five rounds. Win a lane to score, and reach eight points first.</p>'
        '<p>Start with a 24-card deck. Pick <a href="#product-896946236">Switchback Syndicate</a>, <a href="#product-891203644">Rift Scouts</a>, <a href="#product-890414403">Circuit Rivals</a>, or <a href="#product-889394528">Trail Crew</a>.</p></div>'
        '<figure class="tt-back-sample"><img src="/assets/tabletop/card-back.webp" alt="The shared back used throughout Riftbreak Series 1" loading="lazy">'
        '<figcaption>Shared card back · Riftbreak Series 1</figcaption></figure></section>'
        '<section class="tt-archive" id="card-gallery" aria-labelledby="tt-archive-title"><div class="tt-section-heading">'
        '<div><p class="eyebrow">THE COMPLETE SERIES 1 ART ARCHIVE</p><h2 id="tt-archive-title">Meet the cards.</h2></div>'
        '<p>Browse all 60 front designs from the release.</p></div>'
        '<div class="tt-filters"><label>Search cards <input id="tt-search" type="search" placeholder="Name, world, or card ID" autocomplete="off"></label>'
        f'<label>Filter by world <select id="tt-world"><option value="">All worlds</option>{options}</select></label>'
        f'<p id="tt-count" role="status" aria-live="polite">Showing {len(cards)} of {len(cards)} cards</p></div>'
        '<div class="tt-card-grid" id="tt-card-grid">' + ''.join(card_markup) + '</div>'
        '<noscript><p class="tt-note">All card designs are shown. Search and world filters need JavaScript.</p></noscript></section>'
        '<section class="tt-next" aria-labelledby="tt-next-title"><p class="eyebrow">THE TABLE HAS ROOM FOR MORE</p>'
        '<h2 id="tt-next-title">More releases are on the way.</h2>'
        '<p>Explore <a href="/tabletop/board-games/">board games</a> or meet the characters in our <a href="/tabletop/toys/">toys and action figures</a> collection.</p>'
        '<a href="/news/feeds/tabletop.xml">Subscribe to the tabletop and card RSS feed →</a></section>'
    )
    output = page(
        "/tabletop/", "Tabletop & toys", description, body, schema,
        image="/assets/tabletop/boosters/RB-S1-W01.webp",
    )
    start = output.index('<main id="main">') + len('<main id="main">')
    output = output[:start] + body + output[output.index('</main>'):]
    output = output.replace('class="studio-page"', 'class="studio-page tabletop-page"', 1)
    output = output.replace(
        '</head>',
        '<link rel="stylesheet" href="/tabletop/tabletop.css">' + toys.CSS + card_games.CSS + '<script defer src="/tabletop/tabletop.js"></script></head>',
        1,
    )
    write("tabletop/index.html", output)
    return ["/tabletop/", *board_games.build(page, write), *toys.build(page, write),
            *card_games.build(page, write, catalog)]
