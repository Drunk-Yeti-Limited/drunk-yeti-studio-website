"""Standalone Flipper Riot browser game. Cartridge distribution is independent."""
PATH = '/roms/retro/flipper-riot/'
TITLE = 'Flipper Riot'
INTRO = 'Guard your drain in a ring of flippers. Take on the 16-stage Adventure Circuit, build a table or invite friends into a local battle.'

def render(page,write,origin):
    images=[('multiplayer','Twelve sets of flippers circle the playfield'),
            ('circuit','The first eight stops in Adventure Circuit'),
            ('custom','A two-bumper table built in Arena Workshop')]
    gallery=''.join(f'<figure><a href="{PATH}{key}.png"><img width="320" height="224" src="{PATH}{key}.png" alt="{alt}"></a><figcaption>{alt}</figcaption></figure>' for key,alt in images)
    options=''.join(f'<option value="{i}">Player {i+1}</option>' for i in range(12))
    pad=''.join(f'<button data-pad="{k}" type="button">{v}</button>' for k,v in [(1,'↑'),(4,'←'),(2,'↓'),(8,'→'),(16,'A'),(32,'B'),(64,'C'),(128,'Start')])
    body=f"""<div class="wide cart">
    <nav aria-label="More games"><a href="/roms/">ROMs &amp; emulation</a><a href="/roms/retro/">Retro arcade</a><a href="/roms/retro/full/">Genesis downloads</a></nav>
    <div class="cab"><section class="desk" data-game="flipper" aria-label="Flipper Riot browser game">
      <canvas width="320" height="224" tabindex="0" aria-label="Flipper Riot. Press Enter or Start to play."></canvas>
      <div class="tools"><button class="pause">Pause</button><button class="sound" aria-pressed="true">Sound on</button><button class="expand">Fullscreen</button>
      <label>Touch controller <select>{options}</select></label></div>
      <div class="touch">{pad}</div><div role="status">Starting game…</div>
    </section>
    <aside><small>Browser edition · Local multiplayer</small><h2>How to play</h2>
    <p>Press Enter for a quick match. Use the left and right flippers to protect your opening and send the ball toward a rival. A pickup follows the last player whose ball touched it.</p>
    <dl><div><dt>Player 1</dt><dd>← and → or Z and X</dd></div><div><dt>Player 2</dt><dd>A and D or F and G</dd></div>
    <div><dt>Gamepad</dt><dd>A and B</dd></div><div><dt>Select / back</dt><dd>Z / X</dd></div>
    <div><dt>Pause match</dt><dd>Enter or Start</dd></div></dl>
    <p>Set Battle Seats first, then Local Players. Gamepads join in connection order. Up to 12 local players can join a table with 16 seats, depending on controller support.</p></aside></div>
    <div class="story"><div><h2>Adventure Circuit</h2>
    <p>Choose Adventure Circuit on the title screen. Win to unlock the next stop. Try three variations of each arena, from First Contact to Glacier Express. The game saves medals and best times in this browser.</p>
    <p>For a quick battle, choose Standard, Mayhem or Precision. Match Options includes rival difficulty, lives, team play and series length.</p></div>
    <div><h2>Arena Workshop</h2><p>Move the cursor with the arrows. Press C to change tools, Z to place and X to erase. Press Enter for playtesting, terrain, rotation, save slots, undo and redo.</p>
    <p>This browser edition saves progress on this device. <a href="/roms/retro/full/flipper-riot/">Get the Genesis ROM, cartridge controls and screenshots →</a></p></div></div>
    <h2>In the game</h2><div class="captures">{gallery}</div>
    </div><script defer src="{PATH}play.js?v=1"></script>"""
    info={'@context':'https://schema.org','@type':'VideoGame','name':TITLE,'description':INTRO,
          'gamePlatform':'Web browser','url':origin+PATH,'playMode':['SinglePlayer','MultiPlayer'],
          'screenshot':[origin+PATH+k+'.png' for k,_ in images],
          'potentialAction':{'@type':'PlayAction','target':origin+PATH}}
    html=page(PATH,TITLE+' · Play in your browser',INTRO,body,info,image=PATH+'multiplayer.png')
    write(PATH.strip('/')+'/index.html',html.replace('</head>','<link rel="stylesheet" href="/roms/retro/full/play.css?v=5"></head>'))
    return PATH
