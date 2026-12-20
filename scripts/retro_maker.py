"""Public information and gallery for the commercial Retro Maker bundle."""
from html import escape
PATH = '/tools/retro-maker/'
TITLE = 'Retro Maker 2.2'
STORE = 'https://drunkyeti.itch.io/drunk-yeti-retro-maker'
LIVE = True
INTRO = ('Build a 2D adventure for nine classic consoles or design a 3D island game for Nintendo 64 or PlayStation. '
         'Both editors run offline in a desktop browser.')
CALLOUT = ('<section class="callout"><h2>Build your own retro game</h2>'
           '<p>Paint a room, give a character a line of dialogue or build a floating island. '
           'Retro Maker exports games for N64, SNES, Genesis, PlayStation, Game Gear, Game Boy Advance, Master System, Game Boy and Game Boy Color.</p>'
           '<p><a href="/tools/retro-maker/">Explore Retro Maker and see the editors →</a></p></section>')
screens = [
    ('sprite-workshop', 'Draw at 16 × 16', 'Load Color Trail. Give your player, enemy and collectible separate palettes on Genesis, SNES, GBA, N64 and PlayStation.'),
    ('model-workshop', 'Build a polygon model', 'Start with a beacon or crystal. Shape six rings, pick five band colors and test the result on a 3D island.'),
    ('08-scripting', 'Write a game event', 'Step right in Gate Run to earn a bonus. Change the score, watch variables and test the result before exporting.'),
    ('07-beacons', 'Import your own model', 'Bring a Wavefront OBJ into the 3D workshop. Place it on the map or assign it to the player.'),
    ('01-3d-workshop', 'Sculpt an island', 'Set the height of each tile. Add trees, pits, spikes and springs, then place a gate.'),
    ('03-rooms', 'Give the gate a key', 'Paint a switch, hide a pickup or add a character who offers a hint. Link up to five rooms.'),
    ('05-sound', 'Write a short loop', 'Build a melody from 16 steps, five pitches and rests. Set the tempo and listen as you edit.'),
    ('06-mode7', 'Rotate the playfield', 'Choose a starting angle for SNES Mode 7. Turn the view with L and R and zoom with Select.'),
    ('02-3d-play', 'Test the jump', 'Run through the level, change camera angles and check your path to each gem before exporting.'),
]
targets = [
    ('Nintendo 64', '.z64', '2D games or a 3D platform game with up to eight islands. 320 × 240 output.', 'ParaLLEl N64 with Angrylion'),
    ('Super Nintendo', '.sfc', '256 × 224 LoROM with Mode 1 or Mode 7 rotation and scaling.', 'Snes9x'),
    ('Sega Genesis', '.md', '256 × 224 with 9-bit colors, VDP tilemap DMA, PSG sound and an optional line-scroll ripple.', 'Genesis Plus GX'),
    ('PlayStation', '.exe', '2D or 3D PS-X EXE for direct loading in a PS1 emulator. Open it inside the emulator. No disc image is included.', 'PCSX-ReARMed'),
    ('Game Gear', '.gg', 'A 160 × 144 display with a compact HUD and a 12-bit palette.', 'Genesis Plus GX'),
    ('Master System', '.sms', '256 × 192 with 6-bit colors and PSG sound. Use Pause to begin.', 'Genesis Plus GX'),
    ('Game Boy', '.gb', '160 × 144 in four shades with a compact interface.', 'mGBA'),
    ('Game Boy Color', '.gbc', '160 × 144 with eight background palettes. Select color mode.', 'mGBA'),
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
       <strong>OFFLINE GAME EDITORS &nbsp; / &nbsp; 2D + 3D</strong><h1>{TITLE}</h1>
       <p>Build 2D games for nine classic consoles or make a 3D island adventure for Nintendo 64 or PlayStation. Start with 22 editable projects, write game events and import your own OBJ models.</p>
       <div class="rm-actions"><a href="{escape(STORE)}">{button} ↗</a><a href="/roms/retro/">Play the retro games</a></div>
       <p class="rm-fine">{pricing}. Includes both editors and a license to sell your own original games.</p>
      </div><img src="{PATH}cover.png" alt="Retro Maker with a floating 3D island and pixel characters" width="1260" height="1000"></section>
      <div class="dy-jumps"><a href="#features">New features</a><a href="#gallery">Screenshots</a><a href="#systems">Nine consoles</a><a href="#mode7">Mode 7</a><a href="{PATH}guide/">Getting started</a><a href="#faq">FAQ</a></div>
      <section id="features"><h2>New in 2.2</h2>
      <p>Choose the 2.2 ZIP on itch.io for the latest editors. Versions 2.0 and 2.1 remain available with the same purchase.</p>
      <div class="rm-demo"><div><h3>One 3D project, two consoles</h3>
      <p>Shape a model in the profile editor, place it in your world and export the same 3D island to Nintendo 64 or PlayStation. The Lighthouse example shows how the parts fit together. This capture comes from the PlayStation build.</p></div>
      <img src="{PATH}lighthouse.png" alt="Lighthouse on PlayStation with a mountain horizon, two towers and three gems" width="320" height="240" style="image-rendering:pixelated"></div>
      <p>Draw 16 × 16 sprites, import a PNG or paint a second player frame. Genesis, SNES, GBA, Nintendo 64 and PlayStation can use four 16-color palettes with a shared background. Try the new instrument choices for SNES, Genesis and 2D N64.</p>
      <p>Script a secret bonus, a jump or a timed challenge. The Script tab supports conditions, eight variables and events for buttons, pickups and grid positions. In the 3D workshop, import your own static OBJ models and set their color, size, rotation and collision.</p>
      <p><a href="{PATH}guide/#scripting">Read the scripting and model guide →</a></p></section>
      <section id="gallery"><h2>Inside the editors</h2>
      <p>Open any screenshot for a closer look.</p><div class="rm-grid">{images}</div></section>
      <section id="systems"><h2>Choose an export</h2><p>Every system supports 2D games. The 3D workshop builds games for N64 and PlayStation. We tested the files in emulators. Physical hardware compatibility is unverified.</p>
      <div class="rm-tbl" tabindex="0" role="region" aria-label="Export formats"><table><thead><tr><th>Console</th><th>File</th><th>What it builds</th><th>Test player</th></tr></thead><tbody>{rows}</tbody></table></div>
      </section>
      <section id="mode7" class="rm-special"><div><h2>Mode 7 on SNES</h2><p>These two Snes9x captures show the same scene after turning the playfield and changing the scale. Mode 7 rotates the HUD along with the action.</p></div>
       <img src="{PATH}rotate.png" alt="Rotated SNES playfield" width="256" height="224"><img src="{PATH}zoom.png" alt="Zoomed SNES playfield" width="256" height="224"></section>
      <section id="faq"><h2>Before you build</h2>
      <details open><summary>What do I need?</summary><p>Extract the ZIP and open Retro Maker.html in Chrome or Edge on a desktop. Keep N64 3D.html in the same folder. Compiling works offline. Use an emulator to check the final display, sound and controls.</p></details>
      <details><summary>Can I sell my games?</summary><p>Yes. Use your own titles, artwork and game content. You can distribute the compiled runtime in your games. The license reserves the editors, studio examples, branding and sample artwork.</p></details>
      <details><summary>How much can I customize?</summary><p>The 2D editor offers 16 rule templates and a room-based adventure builder. Both editors support a bounded game event language with up to 128 operations. The 3D workshop accepts four static Wavefront OBJ models of up to 144 triangles each. Use palette colors for shading. Textures, rigs and animation do not transfer.</p></details>
      <p><a href="{PATH}guide.txt">Read the complete guide</a> · <a href="/roms/retro/">Play the studio games</a> · <a href="/help/">Get support</a></p></section>
    </div>"""
    schema = {'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': 'Drunk Yeti Retro Maker', 'softwareVersion':'2.2', 'url': origin + PATH,
              'featureList':['Event scripting','Static Wavefront OBJ import','SNES Mode 7']+[t[0] for t in targets],
              'applicationCategory': 'DeveloperApplication', 'operatingSystem': 'Desktop browser',
              'description': INTRO, 'screenshot': [origin + PATH + key + '.png' for key, _, _ in screens]}
    if LIVE:
        schema['offers'] = {'@type': 'Offer', 'price': '24.99', 'priceCurrency': 'USD', 'url': STORE}
    html = page(PATH, TITLE, INTRO, body, schema, image=PATH + 'cover.png')
    write('tools/retro-maker/index.html', html.replace('</head>', f'<link rel="stylesheet" href="{PATH}maker.css?v=22"></head>'))
    return PATH

KEYWORDS = ('retro maker retromaker 2.2 2.1 16x16 palette PS1 polygon models scripting event scripts OBJ import 3D models N64 Nintendo 64 '
            'SNES Super Nintendo Mode 7 Sega Genesis Mega Drive Master System SMS PlayStation PS1 PSX '
            'Game Gear GG Game Boy Gameboy Color GB GBC Advance GBA ROM compiler editor pixel art music')

def include_release(cards):
    """Keep the local product card even if a storefront refresh is delayed."""
    release = next((c for c in cards if c['url']==STORE),{})
    release.update(title=TITLE, url=STORE, studioPath=PATH, category='Tools', browser=False,
                   image='./tools/retro-maker/cover.png', keywords=KEYWORDS,
                   description='Build games for nine classic consoles. Script events and import 3D models for N64.',
                   platforms=['Windows','macOS','Linux'])
    cards[:]=[release]+[c for c in cards if c['url']!=STORE]

def guide(page,write,origin):
    path=PATH+'guide/'
    title='Retro Maker guide'
    description='Get started with Retro Maker 2.2. Write a bonus event, import an OBJ model for Nintendo 64 and export your game.'
    body=f"""
    <div class="rm wide">
     <div class="dy-jumps"><a href="{PATH}">← Retro Maker</a><a href="#setup">Install</a><a href="#scripting">Script an event</a><a href="#models">Import a model</a><a href="#build">Export</a></div>
     <section id="setup"><h2>Open the editors</h2>
      <ol><li>Get the <a href="{STORE}">Retro Maker 2.2 ZIP from itch.io</a>. Versions 2.0 and 2.1 remain available for older projects.</li>
       <li>Extract the whole ZIP to a new folder. Keep both HTML files together. Open <strong>Retro Maker.html</strong> in desktop Chrome or Edge.</li>
       <li>Choose <strong>New game</strong> to make a room or <strong>3D workshop</strong> to design an island. Save your project as JSON before switching tools.</li></ol></section>
     <section id="scripting"><h2>Give the player a bonus</h2>
      <p>In the 2D editor, open <code>examples/gate-run.json</code>. Select Script, then Start. Walk one step right and watch the score change to 025. Change the points to 50 and try again.</p>
      <div class="rm-demo"><div><h3>Try a button event</h3><p>Replace the script with this example. Press Z three times in the preview to earn 25 points. The watch panel shows the variable resetting after the reward.</p>
      <pre><code>on a
  add v0 1
  if v0 >= 3
    points 25
    say BONUS
    sound 4
    set v0 0
  end
end</code></pre></div>
      <a href="{PATH}08-scripting.png"><img loading="lazy" alt="Gate Run showing the script, live variables and a 25-point bonus" width="1536" height="1080" src="{PATH}08-scripting.png"></a></div>
      <p>Both editors support eight variables, conditions, timers and up to 128 operations. Each stage resets the variables. <a href="{PATH}script-guide.txt">See every event and command</a>.</p></section>
     <section id="models"><h2>Bring a model to Nintendo 64 or PlayStation</h2>
      <div class="rm-demo"><div><ol><li>Open the 3D workshop and load <code>examples/beacons.json</code>. Move right to trigger the jump.</li>
       <li>Pick an empty slot in Model library. Choose Y up or Z up, click Import OBJ and select <code>examples/beacon.obj</code> or your own mesh.</li>
       <li>Click an empty tile to place a prop. Adjust its size, rotation and material. Turn on tile collision or select the mesh as the player model.</li></ol></div>
       <a href="{PATH}07-beacons.png"><img loading="lazy" src="{PATH}07-beacons.png" alt="Beacon Islands and the N64 model library" width="1536" height="1080"></a></div>
      <p>To build your own model, load <code>examples/lighthouse.json</code>. Select the first slot and expand Build a model from a profile. Load the profile, adjust its silhouette and colors, then click Build in slot. Choose Nintendo 64 or PlayStation in the toolbar.</p>
      <p>Use a static OBJ under 1 MiB. Four slots accept up to 144 triangles each. Use flat colors and keep your original file. Textures, rigging and animation do not transfer.</p></section>
     <section id="build"><h2>Save and export</h2>
      <p>Save project keeps the editable JSON. Choose a console and select Build ROM for the playable file. Load the PlayStation executable directly in a compatible PS1 emulator. For Master System, use the console Pause button to start.</p>
      <div class="dy-jumps"><a href="{PATH}#systems">Check file formats</a><a href="{PATH}guide.txt">Setup and controls</a><a href="{PATH}script-guide.txt">Script and model reference</a><a href="/help/">Support</a></div></section>
    </div>"""
    schema={'@context':'https://schema.org','@type':'TechArticle','headline':title,'description':description,
            'url':origin+path,'image':origin+PATH+'08-scripting.png','author':{'@type':'Organization','name':'Drunk Yeti Studio'}}
    html=page(path,title,description,body,schema,image=PATH+'08-scripting.png')
    write('tools/retro-maker/guide/index.html',html.replace('</head>',f'<link rel="stylesheet" href="{PATH}maker.css?v=22"></head>'))
    return path
