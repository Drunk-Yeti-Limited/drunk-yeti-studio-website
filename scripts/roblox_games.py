"""Public start places owned by drinkyetistudio."""
from html import escape

PATH = '/roblox/'
GAMES = (
    ('Yeti Crossroads', 94566099766527, 'roblox/Crossroads.webp', 'Meet the waving Yeti in the snowy plaza. Explore the ten gates, collect passport stamps or open Map and choose Arcade for ten more games.'),
    ('Avalanca', 137103264907111, 'roblox/Avalanca.webp', 'Carve through slalom gates and hit the ramps before the snow catches you. String clean turns together for a burst of speed.'),
    ('Dillingham', 128180451157611, 'roblox/Dillingham.webp', 'Match the catch to its sorting belt, then drive the forklift to the waiting truck. Can you finish your shift before the ferry leaves?'),
    ('Squirrel Tycoon', 110273165067230, 'roblox/SquirrelTycoon.webp', 'Hire squirrels to help mine ice. Spend your earnings on a faster drill or ship water now to fill the next order.'),
    ('Klay Karts', 87373883610777, 'roblox/KlayKarts.webp', 'Chase the blue kart around the clay circuit. Dodge cones and time your jumps as the boost pads change each lap.'),
    ('AR3NA', 110286012664947, 'roblox/AR3NA.webp', 'Gather gold orbs, hold the moving crown and line up shots in a neon arena. Each stage tests a different skill.'),
    ('Hover Rancher', 80517982452596, 'roblox/HoverRancher.webp', 'Pilot a hovercraft through cloud gates and round up calves before the fuel runs out.'),
    ('Riggins', 116252881651393, 'roblox/Riggins.webp', 'Track down the pink Meepmops hiding in a clay village. New hiding places keep each search different.'),
    ('PenPals', 131129013449409, 'roblox/PenPals.webp', 'Remember the ink colors, stamp them in order and cross a giant desk to post your letter.'),
    ('Emu Empire', 83897126569944, 'roblox/EmuEmpire.webp', 'Harvest grain and hatch emus. Trade with the caravan while keeping enough birds for the next harvest.'),
    ('The Lost Spring', 139730346978008, 'roblox/TheLostSpring.webp', 'Time a flip, flight and dive over the river, then start the pump to bring water back to the valley.'),
)


ARCADE_PREVIEWS = (
    ("Yeti Below", "yeti-below", "Dig beneath the cabin, collect amber fossils and find your way home. Blue crystals give your lamp four more moves."),
    ("Parcel Junction", "parcel-junction", "Rotate rails to connect the gold depots. Trace the mint route and make sure it passes every priority stop."),
    ("Bubble Buddies", "bubble-buddies", "Combine matching bubbles to pack a gift. Plan each merge to reach the right size before your moves run out."),
    ("Oddly Stacked", "oddly-stacked", "Time each drop to build a tower. Overhanging edges break away, and perfect landings widen the next block."),
    ("Comet Kettle", "comet-kettle", "Launch a comet into a golden cup. Adjust elevation and power, watch the flight path and use the planet’s gravity to bend the next shot."),
    ("Pocket Patch", "pocket-patch", "Plant carrots, corn and berries. Time your watering around the rain and fill the market order before closing time."),
    ("Chainfall", "chainfall", "Copy a cyan piece or jump two spaces to flip nearby rivals. Outnumber the coral team across eight island boards."),
    ("A Rocket's Intensity", "a-rockets-intensity-classic", "Steer between incoming asteroids and collect gold beacons. Keep your shields intact on the flight home."),
    ("Tidebreak", "tidebreak-desktop-platformer", "Guide a tide buddy through the reefs. Push driftwood onto every brass anchor while leaving yourself an escape route."),
    ("Quadrift", "quadrift", "Fire gems toward four walls and turn gravity to collect groups of four. Chain the bursts to beat your best score."),
)


ARCADE_PLACES = {
    'yeti-below': 95397473813893,
    'parcel-junction': 72967362684229,
    'bubble-buddies': 81538162581230,
    'comet-kettle': 81195313450629,
    'pocket-patch': 117795957643912,
    'oddly-stacked': 129200890730657,
    'chainfall': 112336864660901,
    'a-rockets-intensity-classic': 75227648151700,
    'tidebreak-desktop-platformer': 140708753668625,
    'quadrift': 84984018793940,
}
GAMES += tuple(
    (name, ARCADE_PLACES[key], f'roblox/{key}-icon.png', description)
    for name, key, description in ARCADE_PREVIEWS if key in ARCADE_PLACES
)


def preview_section():
    published = {name for name, *_ in GAMES}
    previews = [
        f'<article id="preview-{key}"><img src="/assets/roblox/{key}-icon.png" '
        f'width="512" height="512" loading="lazy" alt="" style="height:auto;aspect-ratio:1">'
        f'<h3>{escape(name)}</h3><p>{escape(description)}</p>'
        f'<a class="release" href="https://www.roblox.com/games/{GAMES[0][1]}" '
        f'aria-label="Play {escape(name)} in Yeti Crossroads">Play in Yeti Crossroads ↗</a></article>'
        for name, key, description in ARCADE_PREVIEWS if name not in published
    ]
    if not previews:
        return ''
    return ('<section id="arcade"><h2>Inside the Yeti Arcade</h2>'
            '<p>Open <strong>Map → Arcade</strong> in Yeti Crossroads and choose a game below. '
            'Each has eight stages and up to three stars per stage. Your Arcade stars last for this visit.</p>'
            '<div class="grid">' + ''.join(previews) + '</div></section>')


def anchor(name):
    return name.lower().replace("'", '').replace(' ', '-')


def build(page):
    cards = []
    for name, place, cover, text in GAMES:
        url = f'https://www.roblox.com/games/{place}'
        cards.append(
            f'<article id="{anchor(name)}"><a href="{url}">'
            f'<img src="/assets/{cover}" width="512" height="512" alt="" style="height:auto;aspect-ratio:1;object-fit:cover">'
            f'<h2>{name}</h2></a><p>{escape(text)}</p>'
            f'<a class="release" href="{url}">Play {name} on Roblox ↗</a></article>'
        )
    arcade = preview_section()
    guide = ('Choose a game below or <a href="#arcade">see which games to play inside Yeti Crossroads</a>. '
             if arcade else 'Choose any game below to play it on Roblox. ')
    body = ('<aside class="collection-intro"><p><strong>Ages 16+ on Roblox.</strong> ' + guide +
            'Use Lodge in a standalone game to return to Yeti Crossroads.</p></aside>'
            '<div class="grid">' + ''.join(cards) + '</div>' + arcade
            + '<p><a href="/games/">Browse all studio games</a></p>')
    return page(PATH, 'Drunk Yeti on Roblox',
                'Play twenty games with Drunk Yeti on Roblox. Race a kart, round up cloud calves or open the Arcade in Yeti Crossroads for eighty stages of puzzles and challenges.',
                body, image='/assets/roblox/Crossroads.webp')
