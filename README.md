# Drunk Yeti portfolio — v1.1

A self-contained, buildless Three.js portfolio for desktop and mobile layouts.

## Publish on GitHub Pages

The delivery ZIP contains the website at its root. Extract it first; do not upload the ZIP itself.

1. Create a **public** repository on GitHub Free. For an account homepage, name it `YOUR-USERNAME.github.io`. Any other repository name creates a project site at `https://YOUR-USERNAME.github.io/REPOSITORY/`.
2. Upload the extracted **contents**, including `index.html`, `style.css`, `catalog.js`, `scene.js`, `assets/`, and `.nojekyll`, to the repository root. Keep the `assets` folder and its subfolders intact. GitHub Desktop is convenient for uploading the complete tree, including `.nojekyll`.
3. Open **Settings → Pages**. Select **Deploy from a branch**, branch **main**, folder **/(root)**, and save.
4. Open the URL GitHub supplies after deployment finishes.

No npm install, build command, workflow YAML, API key, backend, or paid hosting plan is needed. GitHub runs its own deployment workflow internally even with branch publishing. The free address is included; a purchased custom domain is optional. This is a studio portfolio linking to external storefronts. GitHub's Pages usage policies and quotas still apply.

## Preview locally

Opening `index.html` directly with a `file://` URL will block module/model fetches in many browsers. Serve the website folder with any static HTTP server, for example:

    python3 -m http.server 8080

Then visit `http://localhost:8080`. This GitHub Pages repository serves the website from its root.

## What's included

- Original Drunk Yeti mascot extracted from Collision Karts v0.33, with its 78 skinned meshes and 19 animation clips preserved in GLB.
- Toon materials, idle/blink behavior, a custom bone-driven greeting, turntable spin, and pointer response.
- Glossy inflated logo, derived from the studio's original itch.io logo silhouette, with rounded front/back geometry, moving lighting, and touch rotation.
- 78 public itch.io entries plus the verified Hover Rancher soundtrack on Steam, with local artwork, categories, search, browser-demo filtering, and progressive display.
- Six actual videos discovered on the supplied YouTube channel, with click-to-open privacy-enhanced YouTube embeds.
- Dedicated mod, soundtrack and merch panels; Redbubble shop and Facebook community links alongside Steam, itch.io, YouTube, X, and the Google Sites archive.
- Responsive CSS, reduced-motion behavior, static image fallbacks, keyboard controls, mobile frame-rate limits, and offscreen animation suspension.
- All Three.js dependencies self-hosted, pinned to r170. YouTube is contacted for playback only after a video is selected. Store and social links are external destinations.

## Edit the collection

Update `assets/catalog.json`. Fields are `title`, `url`, `image`, `description`, `category` (`Games`, `Tools`, `Assets`, `Mods`, `Soundtracks`, `Comics`), and `browser` (boolean). `frostpass` (boolean) adds the Yeti Frostpass card label across every category; it is detected from the full itch.io product description, not its short profile summary. An optional `storefront` labels external store destinations. Prices and operating-system promises are left to the storefront pages, where current download availability is authoritative.

Update `assets/videos.json` with each video's `id` and `title`. Put a matching thumbnail at `assets/VIDEO-ID.jpg`.

The games and merch galleries are snapshots. Refresh both when releases change:

    python3 -m pip install Pillow
    python3 scripts/prepare-assets.py

The same command also refreshes the public Redbubble shop into `assets/merch.json`, `assets/merch-meta.json`, and compressed product images under `assets/merch/`. It reads public shop-page data, follows exposed next-page links, verifies artist ownership, and preserves the last saved catalog if the shop response is blocked, empty or incomplete. If the image CDN rejects downloading, existing local thumbnails are retained; new products use the exact public image URL from the shop. Such fallbacks are reported in merch metadata. Browsers contact Redbubble's CDN for those images, which can still fail independently; the studio logo is the last-resort display fallback. A failed source refresh exits with an error while still allowing the other source to update. No login or private API is used. Run `python3 scripts/refresh_merch.py` to refresh merch alone.

The merch gallery shows eight products initially, with a More merch button. Prices and options are left to Redbubble so cached prices are never presented as current. New products appear on the website after rerunning the script and committing the generated files. A daily GitHub Actions job now runs this same updater automatically; manual runs are also supported.

The script reads both public itch.io profiles (drunkyeti and drunkyetistudio), classifies the listings, downloads new or changed artwork, verifies cached images, and writes `assets/catalog.json` and `assets/catalog-meta.json`. It preserves the existing catalog if the profile response appears incomplete. Listings without cover artwork use the studio logo. It requires Python 3.9+, Pillow and network access. No API key or Actions workflow is required.

`catalog-extras.json` holds explicitly verified external store listings, currently the Hover Rancher Soundtrack on Steam. Do not populate it with guessed or unpublished page URLs. As of the October 23 refresh, no soundtracks appeared on the public itch.io profile; newly listed soundtracks will be classified automatically on the next refresh. The mod and music buttons clear other filters before opening their category.

After reviewing the result, commit `scripts/`, `catalog-extras.json`, the generated catalog metadata and changed images along with any page updates. Browser preview files are ignored by Git.

## Models

The separate **Drunk-Yeti-3D-Models.zip** includes:

- `drunk-yeti.glb`: original rig, materials, textures, expressions and animation clips.
- `drunk-yeti-mascot.obj` / `.mtl` plus textures: static bind-pose interchange export.
- `drunk-yeti-inflated-logo.glb`: compact web-ready rounded logo.
- `drunk-yeti-inflated-logo.obj` / `.mtl` / `logo.png`: rounded logo interchange export.

OBJ stores static geometry; motion is implemented in the website and the mascot's animation data is retained in GLB. Materials and textures must remain beside the corresponding OBJ/GLB when importing. The logo is an alpha-silhouette relief with rounded edges, not a manually sculpted full character model.

## Verification

The original release checked model loading, rig clips and logo topology. The v1.1 refresh checks JavaScript syntax, catalog categories, local asset references and image decoding. Browser preview was blocked by the browser URL security policy in this environment, so visual rendering and real-device behavior remain unverified for this update.

## Credits and licenses

Drunk Yeti branding, mascot, catalog imagery and projects belong to their respective rights holders. The mascot comes from the user's supplied Collision Karts project; the studio logo and project covers were sourced from the supplied itch.io profile. Video identifiers and titles come from the supplied YouTube channel. Three.js and its loaders are MIT licensed; see `assets/THREE-LICENSE.txt`. The dependency license does not relicense the studio's creative assets.

## Account avatars

The homepage has a persistent Your account button, including on phones. Profile
settings offer the existing Drunk Yeti logo by default, plus Raccoon, Fox, Beaver,
Seagull, Otter, and Owl portraits from the studio animation archives. There are no
player uploads: six shared images total 813,467 bytes, and each profile stores only
an allowlisted avatar ID. See `account/avatars/README.md` for source provenance.

The avatar migration was applied before the client rollout. Transactional database
checks verified all seven choices, default values, old-client preservation, invalid
value rejection, account isolation, authentication and app-scope enforcement.
`npm test` in `account/` covers save/reload, fallback and account-switch clearing.
Local Chromium could not launch in this environment, so responsive styling was
reviewed in code but visual browser verification remains outstanding.

## Shared account platform

`account/PLATFORM.md` documents the deployed v1 backend contract and rollout gates.
The Yeti world account tab displays Yeti Shards, separate game wallets, earned
achievements, unlocks, offers and planned Xbox/PlayStation connections. Public
configuration and per-account revision checks let compatible clients discover
updates; Google/Apple/Facebook buttons require backend and per-surface readiness.
JavaScript and Python integration clients live in `account/sdk/`. Native app
binaries, payment processing and console linking are not included in this release.


### Yeti Frostpass description labels

The refresh checks every linked public itch.io product page, including games,
tools, mods and assets. Put **Yeti Frostpass** anywhere in the page description;
matching is case-insensitive, tolerates whitespace/line breaks and inline markup,
and ignores navigation, comments and scripts. A successful later check removes
the badge if the phrase is removed. Failed requests or missing descriptions retain
the previous verified flag and report a warning (`frostpassCheck: unavailable`).
New, unverified pages receive no badge. External storefront extras are not scraped.
The original short card description stays unchanged. Searching “Yeti Frostpass”
also finds labeled cards. The label is catalog metadata, never proof of paid access;
subscription authorization remains a separate server-side check.

For offline fixtures, `--pages-dir DIR` reads each product's `<slug>.html`.
Run `python3 -m unittest discover -s scripts/tests` for description checks and
`node scripts/tests/catalog-badge.mjs` for card rendering. New labels appear after
refreshing and publishing the generated catalog alongside the website files.

## Automatic daily content refresh

The public portfolio, Assets collection, search and itch.io feed include both
[Drunk Yeti](https://drunkyeti.itch.io/) and [Drunk Yeti Studio](https://drunkyetistudio.itch.io/).
A missing profile retains previously seen URLs until a reviewed retirement.
The studio profile uses a separate cover filename prefix. To replay stored
profiles locally, pass both `--html primary.html` and `--studio-html studio.html`.
The two Godot packs also have entries in `itch-releases.json`. Their empty
channel lists select devlog checks only because these ZIPs use direct uploads.
New posts follow the existing news draft review process.

`.github/workflows/refresh-content.yml` runs every day at 13:23 UTC
(6:23 AM Denver standard time / 7:23 AM daylight time). GitHub may delay
scheduled jobs. Use **Actions → Daily website content refresh → Run workflow**
to refresh immediately. Editing the workflow also triggers a verification run.

The job uses a standard Ubuntu runner and Python 3.12, installs Pillow, and
runs `python scripts/prepare-assets.py` to refresh publicly listed itch.io
products, Frostpass labels, artwork, and Redbubble merch. It validates saved
catalogs and local image references, commits only changed catalog files and
artwork, and explicitly requests a branch-based GitHub Pages build. This last
step is necessary because commits made with `GITHUB_TOKEN` do not automatically
trigger Pages builds. Keep Pages configured to **Deploy from a branch → main → /(root)**.

No personal token, paid service, or additional secrets are required. The workflow
uses the repository's automatic token with contents/write and pages/write.
Standard runners in public repositories are free. No caches or artifacts are
uploaded, and the entire job is limited to 20 minutes. A blocked storefront
retains its previous catalog; valid changes from other sources can still be
published, and the run reports the failed source. Existing thumbnail/CDN
fallback behavior remains in effect.

GitHub can disable schedules on public repositories after 60 days with no
repository activity. If that happens, re-enable the workflow in Actions.
To run weekly instead, change the cron expression to `23 13 * * 1` (Mondays).

## Operating systems

The OS catalog filter, OS badges, and dedicated Operating Systems showcase all
read the same `assets/catalog.json` data. Tools & apps retain their own filter.
`os-projects.json` is the curated list of public itch.io slugs classified as OS
before any title/tag heuristics. PlaySpace and Prismatic are registered here, so daily refreshes
keep its OS category even without tags or after title/description changes.
To add another OS, add its published itch.io slug to that list and run the updater
(or let the daily job run). OS projects must still be publicly listed on the
itch.io profile; this list does not invent or fetch unpublished listings.

## Public Yeti Frostpass tab

The portfolio's Yeti Frostpass tab filters across all catalog categories using
strict `frostpass: true` flags. Search, Browser demos, and More work as usual.
The existing daily updater derives these flags from public itch.io descriptions
and retains previous flags if a description cannot be fetched. The public tab
links to `/account/#frostpass` for authoritative subscription pricing and
Included / Integration planned status; a storefront label does not override
backend access readiness. No second hand-maintained inclusion list is used.

## Android releases and studio news

Google Play is a separate verified storefront in the catalog. The homepage Android
filter and launch panel link to the official Android edition without replacing
existing itch.io/browser editions.

```sh
python3 scripts/refresh_google_play.py
```

This standard-library Python command reads the public studio developer page and
checks the publisher, app ID, Android metadata, and install or purchase button
on each listing. It accepts Android IDs in any namespace on the verified profile.
On first discovery of a public release, it updates the Android catalog and
publishes one launch post to `news.json`. The post links to the official listing
and includes a screenshot when one can be downloaded from the store gallery.
Pre-registration and unavailable listings wait until the store offers the app.
The app ID identifies the launch, so reruns and title changes keep the same post.

A blocked, empty, or unverifiable response preserves saved releases. Releases
missing from a later response stay in the catalog. The checker uses the public
US listing and cannot see private Play Console tracks or release version history.

`prepare-assets.py` also calls this checker, so the existing daily content-refresh
workflow includes Google Play. It commits the catalog and announcements and deploys
them with the refreshed homepage, RSS, sitemap, and search index. If running the
script locally, commit and push the changed files to deploy.

### Publish a release update

Published posts live in `news.json`. For an editorial post or an update to an
existing game, create a draft in `news-drafts.json` using the same fields as the
House of Wilds entry. Drafts stay out of the News index, RSS, and sitemap until
published. Use the title, date, summary, body paragraphs, local `/assets/` image,
and labeled HTTPS links to add original screenshots, trailers, and release details.
Set `product` to the existing official page (for example, `/games/house-of-wilds/`)
to add the post to that page’s **Latest updates** and link readers back to the
product. Product paths come from `studio-content.json`; `/desktop-buddy/` also works.
Leave the field out for studio-wide announcements.

```sh
python3 scripts/publish-news.py reviewed-draft-slug
```

The publisher validates the draft and rebuilds `/news/`, its article, homepage
and product updates, RSS at `/news/feed.xml`, the sitemap, and the studio search index.
Review the diff and commit/push to deploy.
Use `python3 scripts/build-search-pages.py` after editing an existing published
post. Keep slugs stable so links and RSS identifiers keep working. No mailing,
social posting, or automatic publication of drafts is performed.

### Community release announcements

The **Announce live Studio News on Discord** workflow reads the public RSS after a
successful Pages build. A daily check picks up releases after a delayed deploy.
Each new article includes its title, screenshot, and store link when available.
The House of Wilds and Schmuck Deluxe launch articles predate this workflow.

1. In the Drunk Yeti Studio Discord server, create an incoming webhook in
   `#announcements` under **Edit Channel → Integrations → Webhooks**.
2. Add the webhook URL as `DISCORD_RELEASE_WEBHOOK` in this repository’s
   **Settings → Secrets and variables → Actions**.
3. Run the workflow with **Preview** checked to verify the feed. Run it with
   **Preview** unchecked to validate the saved webhook and process new articles.

Delivery status is recorded by RSS item ID on the `discord-news-deliveries`
branch. If a delivery is unconfirmed, check the channel before clearing its
`pending` entry in `.github/discord-deliveries.json` on that branch and retrying.

In Metricool, link `https://www.drunkyetistudio.com/news/feed.xml` to an
Autolist for the studio brand. Enable **Add disabled posts** and leave
**Include previous posts** off. Edit the caption and media for each network
before activating an entry.

Use Patreon’s Discord integration under **Settings → Connected apps**.
Map paid tiers to separate supporter roles below the Patreon bot and keep
staff roles above it. Announcements and public playtests stay open to everyone.
For the first Discord Scheduled Event, link players to
[AR3NA Open Arena](https://ar3na.drunkyetistudio.com/) and collect notes on
joining, controls, and match flow. Share a recap once the studio has feedback.
