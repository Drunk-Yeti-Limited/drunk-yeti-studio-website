# Tabletop catalog source

`catalog.json` is the editable catalog for Yeti Crossroads and future Drunk Yeti tabletop releases. It lists QPMN products, the cards in each public gallery, and the optimized images served by the site.

## Add a release

1. Add new optimized product, card-front, card-back, and packaging artwork under `assets/tabletop/`.
2. Add each purchasable product to `products` with its current QPMN product URL, product ID, title, image, and concise description. Check product availability and current options on QPMN before publishing.
3. Add every publicly revealed card front to `cards` with its ID, title, world, card type, and image path. Increase `card_count` and update the `updated` date.
4. Run `python3 scripts/build-search-pages.py`. The page, sitemap, searchable page index, RSS catalog, feed directory, and OPML file are built from this data.

The public site uses WebP copies for fast loading. The original print files remain in the versioned tabletop source and QPMN proof kit; this folder is the optimized website copy.
