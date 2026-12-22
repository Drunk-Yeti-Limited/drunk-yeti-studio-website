# Studio website editorial content

The public site is organized around Play, Tabletop & Toys, Create, Worlds & Media, Studio, and Support. The complete collections and interactive homepage catalog remain available.

## Studio credit

Credit public website work to Drunk Yeti Studio and describe it as a team effort. Do not add personal bylines to visible studio pages, footers, or press materials. Existing personal attribution may remain in metadata only.

## Updating the pages

- Edit product copy and exact browser hosts in `studio-content.json`.
- Edit hub copy and homepage featured cards in `scripts/studio_pages.py`.
- Run `python scripts/build-search-pages.py`. This produces the collections, hubs, eight project pages, studio/about, help, press, and sitemap. It also refreshes the marked homepage feature block.
- `scripts/prepare-assets.py` calls this generator after its catalog update. The scheduled refresh commits the homepage, hubs, and nested project pages too.
- Do not label browser experiences as the complete downloadable game. AR3NA Open Arena is distinct from All-Stars; Avalanca and A Rocket's Intensity use their own browser builds.

## Evidence and imagery

Editorial product descriptions were checked against the official itch.io release pages on 2026-11-14. Current live server roots were also retrieved successfully over HTTPS:

- https://ar3na.drunkyetistudio.com/
- https://avalanca.drunkyetistudio.com/
- https://arocketsintensity.drunkyetistudio.com/

The server check establishes that each serves its game client, not that multiplayer, purchases, every device, or every mode passed an end-to-end test. The Rockets host was also present in the 1.0.1 Lite release's arena configuration.

Official release-gallery image origins and dimensions are recorded in `assets/studio/sources.json`. Covers are labeled as cover artwork. Galleries may show previous builds; the pages tell visitors to check release notes. Avoid invented prices, ratings, awards, platforms, release dates, download counts, or universal Frostpass claims.

## Checks

```sh
python scripts/build-search-pages.py
python -m unittest discover -s scripts/tests -p 'test_search_pages.py'
python -m unittest discover -s scripts/tests -p 'test_studio_routes.py'
node scripts/tests/catalog-badge.mjs
node scripts/tests/frostpass-filter.mjs
node scripts/tests/buddy-client.mjs
```

Check the homepage, Play, Create, a project page, and navigation on phone and desktop widths before publishing. Keep the Google verification meta tag, AdSense loader, account routes, Buddy pairing policy, and catalog filter IDs intact.

## Publishing toys and action figures

Add one entry per available physical product in `tabletop/toys/catalog.json`. The first entry is featured on the homepage and tabletop page. Follow Xero Classic for the fields. The stable slug becomes the product URL. Use a public vendor link and include search aliases in `keywords`. Keep unpublished prototypes, production geometry, vendor dashboards and manufacturing costs out of this public repository.

Store preview images in `assets/toys/<slug>/`. The first view should reflect what arrives. Label any examples of custom finishes. For optional rotation, supply sequential `turn-00.webp` through `turn-NN.webp` images and the total frame count in `frames`. Other views need just the image, label, alt text and caption. A related link to a studio game page adds a link back to the toy on that page.

Run `python scripts/build-search-pages.py`, then `python -m unittest discover -s scripts/tests -p 'test_toys.py'`. Review the generated homepage, toy collection, product pages, sitemap and search index together. The toy category adds a search field automatically when there are multiple entries. Keep existing card IDs, board-game slugs and sales links stable.

## Card games and trading card galleries

Use `tabletop/card-games/catalog.json` for available MPC editions. Verify each public marketplace URL before adding a listing. Keep the original slug stable. Put the small front and back previews and player rules in the matching game folder. The deck editions reuse the merchant's ace previews. The studio catalog links directly to MPC for current pricing and shipping.

`tabletop/ar3na-three-lanes/cards.json` records one entry per design. Starter values are copy counts. Booster values are slot numbers. The gallery and downloadable checklist use this same file. AR3NA Three Lanes has two starters and three boosters. Keep `products.json` in sync with the public DrunkYetiStudio store. All booster QR codes point to `/tabletop/ar3na-three-lanes/`. Preserve the route, printable court, rules and checklist. Match Point is the fixed-deck game. Keep print masters and merchant workspaces private. Riftbreak still uses `assets/tabletop/catalog.json` and existing tabletop anchors.

After editing, run `python scripts/build-search-pages.py` and `python -m unittest discover -s scripts/tests -p 'test_card_games.py'`. Check the card filters, enlarged art, printed rules, shop links, site search, and mobile layout.

## Storefront retention and reviewed removals

The daily refresh merges fresh itch.io profile cards with the previous known catalog rather than inferring delisting from a missing card. Fresh cards replace matching URLs; manually curated Steam/Microsoft Store and Google Play rows remain authoritative. Redbubble similarly retains previously seen product IDs. A real, intentional retirement belongs in `catalog-retirements.json` as an `{"id": "exact canonical itch URL or Redbubble product ID", "reason": "verified removal and review context"}` record in the appropriate source list. Confirm the actual public release status before retiring; don't delete generated rows to remove a product. Itch display identity corrections and verified platform labels live in `itch-edition-overrides.json`; category overrides live in `category-overrides.json`.

Hand-authored pages such as `magazines/` remain intact and are included in the sitemap and search when their canonical route matches. Edit shared homepage/press/worlds editorial content in `scripts/studio_pages.py`, not just generated HTML. The daily workflow validates protected storefront links and refuses to commit incomplete generation or unexpected generated paths. A failed external source retains its prior data and reports a warning once generation completes; a generator failure blocks all publication. Concurrent main updates cause a safe retry on the next refresh.

## Public press kits
The public `/press-kit/` area and game-specific `/press-kit/a-rockets-intensity/` are generated by `scripts/press_kit.py`. Edit editorial facts, image labels and asset references there, using only confirmed studio-owned/publicly supplied media. The game and artist/music EPK are separate. Download ZIPs use deterministic timestamps and contain the same editable facts, editorial permission and locally verified image files; the A Rocket’s Intensity screenshot origins are recorded in `press-kit/media/ari-sources.json`. The daily generator registers both routes in the sitemap, internal search and directory and validates downloads without downloading media again.
