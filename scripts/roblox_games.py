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
            'Choose a starting place below. In each of the five games, use Lodge to return to Yeti Crossroads.</p></aside>'
            '<div class="grid">' + ''.join(cards) + '</div><p><a href="/games/">Browse all studio games</a></p>')
    return page(PATH, 'Drunk Yeti on Roblox',
                'Start in Yeti Crossroads or go straight to Avalanca, Dillingham, Squirrel Tycoon, Klay Karts or AR3NA. Each game has five stages and three stars to earn per stage.',
                body, image='/assets/roblox/Crossroads.webp')
