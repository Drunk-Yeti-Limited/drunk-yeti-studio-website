"""Public start places owned by drinkyetistudio."""
from html import escape

PATH = '/roblox/'
GAMES = (
    ('Yeti Crossroads', 94566099766527, 'roblox/Crossroads.webp', 'Meet the waving Yeti in the snowy plaza. Pick a gate to explore ten worlds, collect passport stamps or jump into a full game.'),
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


def anchor(name):
    return name.lower().replace(' ', '-')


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
    body = ('<aside class="collection-intro"><p><strong>Ages 16+ on Roblox.</strong> '
            'Choose a game below or explore the plaza. Use Lodge in any game to return to Yeti Crossroads.</p></aside>'
            '<div class="grid">' + ''.join(cards) + '</div><p><a href="/games/">Browse all studio games</a></p>')
    return page(PATH, 'Drunk Yeti on Roblox',
                'Meet the Yeti in the snowy plaza or jump straight into one of ten games. Race a kart, round up cloud calves or track down a hidden Meepmop. Each game has five stages and three stars to earn per stage.',
                body, image='/assets/roblox/Crossroads.webp')
