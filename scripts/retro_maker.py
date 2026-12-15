"""Public information and gallery for the commercial Retro Maker bundle."""
from html import escape
PATH = '/tools/retro-maker/'
TITLE = 'Retro Maker'
STORE = 'https://drunkyeti.itch.io/drunk-yeti-retro-maker'
LIVE = True
INTRO = ('Build a 2D adventure for six classic consoles or design a 3D island game for Nintendo 64. '
         'Both editors run offline in a desktop browser.')
CALLOUT = ('<section class="callout"><h2>Build your own retro game</h2>'
           '<p>Paint a room, give a character a line of dialogue or build a floating island. '
           'Retro Maker exports games for N64, SNES, Genesis, PlayStation, Game Gear and Game Boy Advance.</p>'
           '<p><a href="/tools/retro-maker/">Explore Retro Maker and see the editors →</a></p></section>')
screens = [
    ('01-3d-workshop', 'Sculpt an island', 'Set the height of each tile. Add trees, pits, spikes and springs, then place a gate.'),
    ('03-rooms', 'Give the gate a key', 'Paint a switch, hide a pickup or add a character who offers a hint. Link up to five rooms.'),
    ('04-sprite-studio', 'Draw a character', 'Start with an eight-by-eight grid or load a PNG. Edit the palette and paint a second animation frame.'),
    ('05-sound', 'Write a short loop', 'Build a melody from 16 steps, five pitches and rests. Set the tempo and listen as you edit.'),
    ('06-mode7', 'Rotate the playfield', 'Choose a starting angle for SNES Mode 7. Turn the view with L and R and zoom with Select.'),
    ('02-3d-play', 'Test the jump', 'Run through the level, change camera angles and check your path to each gem before exporting.'),
]
targets = [
    ('Nintendo 64', '.z64', '2D games or a 3D platform game with up to eight islands. 320 × 240 output.', 'ParaLLEl N64 with Angrylion'),
    ('Super Nintendo', '.sfc', '256 × 224 LoROM with Mode 1 or Mode 7 rotation and scaling.', 'Snes9x'),
    ('Sega Genesis', '.md', '256 × 224 with 9-bit colors, PSG sound and an optional line-scroll ripple.', 'Genesis Plus GX'),
    ('PlayStation', '.exe', 'PS-X EXE for direct loading in a PS1 emulator. Open it inside the emulator. No disc image is included.', 'PCSX-ReARMed'),
    ('Game Gear', '.gg', 'A 160 × 144 display with a compact HUD and a 12-bit palette.', 'Genesis Plus GX'),
    ('Game Boy Advance', '.gba', '240 × 160 in Mode 3 with RGB555 color.', 'mGBA'),
]


def build(page, write, origin):
    images = ''.join(
        f'<figure><a href="{PATH}{file}.png"><img src="{PATH}{file}.png" width="1536" height="1080" loading="lazy" alt="{title} in Retro Maker"></a>'
        f'<figcaption><h3>{title}</h3><p>{caption}</p></figcaption></figure>'
        for file, title, caption in screens)
    rows = ''.join(f'<tr><th scope="row">{console}</th><td><code>{ext}</code></td><td>{info}</td><td>{emu}</td></tr>'
                   for console, ext, info, emu in targets)
    button = 'Buy on itch.io · $24.99' if LIVE else 'Visit the studio on itch.io'
    pricing = 'One purchase · $24.99 USD' if LIVE else 'Planned price · $24.99 USD'
    body = f"""
    <div class="wide rm">
      <section class="rm-hero"><div>
       <strong>{pricing}</strong><h2>Start with a room or an island.</h2>
       <p>Build from a blank map or explore 18 editable projects. Save your work as JSON, play it in the editor and export a game for your chosen console.</p>
       <div class="rm-actions"><a href="{escape(STORE)}">{button} ↗</a><a href="/roms/retro/">Play 48 examples</a></div>
       <p class="rm-fine">The bundle includes both offline editors, all six export targets and a license to sell your own original games.</p>
      </div><img src="{PATH}cover.png" alt="Retro Maker with a floating 3D island and pixel characters" width="1260" height="1000"></section>
      <section><h2>Inside the editors</h2>
      <p>Open any screenshot for a closer look.</p><div class="rm-grid">{images}</div></section>
      <section><h2>Choose an export</h2><p>Every system supports 2D games. The 3D workshop builds N64 games. We tested the files in emulators. Physical hardware compatibility is unverified.</p>
      <div class="rm-tbl" tabindex="0" role="region" aria-label="Export formats"><table><thead><tr><th>Console</th><th>File</th><th>What it builds</th><th>Test player</th></tr></thead><tbody>{rows}</tbody></table></div>
      </section>
      <section class="rm-special"><div><h2>Mode 7 on SNES</h2><p>These two Snes9x captures show the same scene after turning the playfield and changing the scale. Mode 7 rotates the HUD along with the action.</p></div>
       <img src="{PATH}rotate.png" alt="Rotated SNES playfield" width="256" height="224"><img src="{PATH}zoom.png" alt="Zoomed SNES playfield" width="256" height="224"></section>
      <section><h2>Before you build</h2>
      <details open><summary>What do I need?</summary><p>Extract the ZIP and open Retro Maker.html in Chrome or Edge on a desktop. Keep N64 3D.html in the same folder. Compiling works offline. Use an emulator to check the final display, sound and controls.</p></details>
      <details><summary>Can I sell my games?</summary><p>Yes. Use your own titles, artwork and game content. You can distribute the compiled runtime in your games. The license reserves the editors, studio examples, branding and sample artwork.</p></details>
      <details><summary>How much can I customize?</summary><p>The 2D editor offers 16 rule templates and a room-based adventure builder. The 3D workshop uses a 12 × 12 height grid and built-in geometry. The editors have no general-purpose scripting or external 3D model import.</p></details>
      <p><a href="{PATH}guide.txt">Read the complete guide</a> · <a href="/roms/retro/">Play the studio games</a> · <a href="/help/">Get support</a></p></section>
    </div>"""
    schema = {'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': TITLE, 'url': origin + PATH,
              'applicationCategory': 'DeveloperApplication', 'operatingSystem': 'Desktop browser',
              'description': INTRO, 'screenshot': [origin + PATH + key + '.png' for key, _, _ in screens]}
    if LIVE:
        schema['offers'] = {'@type': 'Offer', 'price': '24.99', 'priceCurrency': 'USD', 'url': STORE}
    html = page(PATH, TITLE, INTRO, body, schema, image=PATH + 'cover.png')
    write('tools/retro-maker/index.html', html.replace('</head>', f'<link rel="stylesheet" href="{PATH}maker.css"></head>'))
    return PATH
