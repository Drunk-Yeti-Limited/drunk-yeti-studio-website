"""Build the studio ROM collection and its search and video metadata together."""
from html import escape
import retro_collection

PATH = '/roms/'
TITLE = 'ROMs & emulation'
INTRO = 'Play Arena Circuit for Game Boy and AR3NA Circuit for NES in your browser, or explore 144 editions of 16 games across nine consoles.'
# Publication time of both gameplay recordings on the studio site (763ef8c3).
DATE = '2026-12-15T09:40:22-07:00'
GAMES = (
    dict(slug='game-boy', name='Arena Circuit', platform='Game Boy', player='/roms/play/', media='gb', youtube='pyYPECueySo',
         file='play/rom/arena-circuit.gb', size='256 KB', stats='15 arenas · 8 tours',
         description='Survive 120 rounds. Shoot through walls, save a burst for tight corners and earn 50 extra points for a flawless round.',
         controls=[('D-pad', 'Move and aim'), ('A', 'Fire forward'), ('B', 'Fire in four directions'), ('Start', 'Begin or check your stats')],
         tip='Each round starts with a save. Choose Continue on the title screen to resume in the same browser.',
         video='A black-and-white run through the first tour, from the open floor of First Light to the narrow passages of The Crown.',
         shots=['A burst between the pillars of The Crown', 'A shot across the walls of Overlook',
                'A close encounter in Needles', 'Two guards closing in at The Crown']),
    dict(slug='nes', name='AR3NA Circuit', platform='NES', player='/roms/play-nes/', media='nes', youtube='OR6W_J-M6iI',
         file='ar3na-circuit.nes', size='24 KB', stats='16 rings · 4 wardens',
         description='Face a warden every fourth ring. Weave between sparks, hold your firing line and trigger a pulse to clear incoming shots.',
         controls=[('D-pad', 'Move and aim'), ('Hold A', 'Keep firing'), ('B', 'Use a pulse'), ('Start', 'Begin, pause or retry')],
         tip='Press Select on the title screen to switch between Normal and Expert. Lose your last heart and you can retry the same ring.',
         video='A run through the four colour zones, with moving guards, enemy sparks and warden encounters ending at The Crown.',
         shots=['A warden encounter in the purple Spillway arena', 'Two enemies at The Gate',
                'Dodging sparks in Breakwater', 'Four guards at The Crown']),
)

PROMO = ('<section class="callout"><h2>ROMs &amp; emulation</h2>'
         '<p>Try the 120-round Game Boy circuit or take on four wardens in the NES edition.</p>'
         '<p><a href="/roms/play/">Play Arena Circuit (Game Boy)</a> · '
         '<a href="/roms/play-nes/">Play AR3NA Circuit (NES)</a> · '
         '<a href="/roms/">Watch gameplay and download both ROMs</a> · '
         '<a href="/roms/retro/">Play 16 games across nine consoles</a></p></section>')


def video(game, origin):
    base = origin + PATH + 'media/' + game['media']
    return {'@type': 'VideoObject', 'name': f"{game['name']} · {game['platform']} gameplay",
            'description': game['video'], 'thumbnailUrl': base + '-1.png',
            'embedUrl': 'https://www.youtube.com/embed/' + game['youtube'],
            'sameAs': 'https://youtu.be/' + game['youtube'],
            'contentUrl': base + '.mp4', 'uploadDate': DATE, 'duration': 'PT30S'}


def video_sitemap_entry(origin):
    out = []
    for game in GAMES:
        clip = video(game, origin)
        fields = dict(thumbnail_loc=clip['thumbnailUrl'], title=clip['name'],
                      description=clip['description'], content_loc=clip['contentUrl'],
                      player_loc=clip['embedUrl'], duration=30, publication_date=DATE)
        out.append('<video:video>' + ''.join(
            f'<video:{key}>{escape(str(value))}</video:{key}>' for key, value in fields.items()
        ) + '</video:video>')
    return ''.join(out)


def entry(game):
    slug = game['slug']
    name = game['name']
    base = PATH + 'media/' + game['media']
    browser = (f'<a class="rom-play" href="{game["player"]}" '
               f'aria-label="Play {name} for {game["platform"]} in browser">▶ Play in browser</a>')
    actions = ''.join(f'<dt>{key}</dt><dd>{action}</dd>' for key, action in game['controls'])
    gallery = ''.join(
        f'<a href="{base}-{i}.png"><img src="{base}-{i}.png" alt="{escape(alt)}" loading="lazy"></a>'
        for i, alt in enumerate(game['shots'], 1))
    return f'''
    <article id="{slug}" class="rom-card" aria-labelledby="{slug}-name">
      <div class="rom-heading">
        <div class="rom-strip"><strong>{game['platform']}</strong><span>{game['stats']}</span></div>
        <h2 id="{slug}-name">{name}</h2>
        <p>{game['description']}</p>
        <div class="rom-actions">{browser}
          <a download href="{PATH}{game['file']}">↓ Download .{game['media']} <small>{game['size']}</small></a>
        </div>
      </div>
      <figure>
        <video controls playsinline preload="none" poster="{base}-1.png" aria-label="{name} gameplay" aria-describedby="{slug}-clip">
          <source src="{base}.mp4" type="video/mp4">
          <a href="{base}.mp4">Watch {name} gameplay</a>
        </video>
        <figcaption id="{slug}-clip"><span>Gameplay · 0:30</span>
          <span class="sr-only">{game['video']} Game sounds only.</span>
          <a href="https://youtu.be/{game['youtube']}" aria-label="Watch {name} on YouTube">Watch on YouTube ↗</a>
          <a href="{base}.mp4" download>Save video ↓</a></figcaption>
        <div class="rom-shots">{gallery}</div>
      </figure>
      <div class="rom-controls">
        <h3>Controls</h3><dl>{actions}</dl>
        <p>{game['tip']}</p>
      </div>
    </article>'''


def build(page, write, origin):
    url = origin + PATH
    games = [
        {'@type': 'VideoGame', 'name': g['name'], 'gamePlatform': g['platform'],
         'url': url + '#' + g['slug'], 'description': g['description'],
         'author': {'@type': 'Organization', 'name': 'Drunk Yeti Studio'},
         'downloadUrl': url + g['file'], 'video': video(g, origin),
         'potentialAction': {'@type': 'PlayAction', 'target': origin + g['player']},
         'screenshot': [f"{url}media/{g['media']}-{i}.png" for i in range(1, 5)]}
        for g in GAMES]
    schema = {'@context': 'https://schema.org', '@type': 'CollectionPage',
              'name': TITLE, 'url': url, 'description': INTRO, 'hasPart': games}
    body = retro_collection.BANNER + '<section class="wide rom-library" aria-label="Games">' + ''.join(map(entry, GAMES)) + '''
    </section>
    <section class="wide rom-help"><h2>How to play</h2>
    <div><h3>In your browser</h3><p>Choose <a href="/roms/play/">Game Boy</a> or
    <a href="/roms/play-nes/">NES</a> · <a href="/roms/play-nes/terms.txt">NES ROM release terms</a>. Press Enter to start, use the arrow keys to move, Z to fire,
    X for a burst or pulse and Space to pause. On a phone, use the on-screen controls.</p>
    <p>Game Boy progress saves in this browser. On NES, press Shift at the title to choose a difficulty.
    Keep the tab open to keep your run.</p></div>
    <div><h3>In an emulator</h3><p>Download the file for your system. Use your emulator’s Open or Load ROM command
    to select the .gb or .nes file, then map the D-pad, A, B, Start and Select. Enable battery saves for Game Boy.</p></div>
    </section>
    <section class="callout"><h2>Make your own game</h2><a href="/tools/retro-maker/">Explore Retro Maker for nine consoles →</a></section>
    <dialog id="rom-viewer" aria-label="Screenshot"><form method="dialog"><button>Close ×</button></form>
    <img alt=""><p></p></dialog><script src="/roms/gallery.js" defer></script>'''
    html = page(PATH, TITLE, INTRO, body, schema, image='/roms/media/nes-1.png')
    html = html.replace('</head>', '<link rel="stylesheet" href="/roms/library.css"></head>')
    write('roms/index.html', html)
    return PATH
