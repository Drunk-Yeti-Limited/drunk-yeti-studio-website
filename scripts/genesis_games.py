"""Publish source-based Genesis builds independently of the arcade collection."""
from html import escape
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parents[1]
URL='/roms/retro/full/'
GAMES=[
 ('sun','riggins-and-the-borrowed-sun','Riggins and the Borrowed Sun','1 player · Clay puzzle adventure',
 'Riggins has a broken paper sun and a thread too fine for his hands. Bring Meepmop to the worktable and set off through six chapters.',
 'Find the bobbin, repair the bridge, align two shadows and play both bell phrases. In The Last Lamp, turn the reflectors from left to right. Your choice of window or bedside changes the blocks you print after the ferry crossing. Sign both editions by revisiting The Last Lamp from the Story Shelf.',
 [('Walk, slide, tilt, row or move a block','Arrows · D-pad'),('Select, jump or turn the page','Z · A'),('Use, pin, ring, catch or press','X · B'),('Switch hands or rotate a block','C'),('Pause or open the workbook menu','Enter · Start')],
 'The Genesis port uses sprites rendered from the original clay models, a fixed camera and chip arrangements of the three original cues. Pause in the garden to hear a phrase again. Open the workbook to review the six illustrated entries. Finishing a chapter saves a checkpoint locally.',
 [('crossing','Riggins and Meepmop at the paper bridge'),('garden','The three bells in the garden'),('ferry','Collecting the blue middle on the post ferry')]),
 ('punk','punk-skeleton','Punk Skeleton: The Last Nerve','1 player · Rhythm tour',
 'Follow Rattle, Knell and Fuse through Mercy Row. Play seven songs from the club to the bell tower and back for the cleanup benefit.',
 'Choose Garage, Club or Headliner in Soundcheck. Strike each lane as the note crosses its line and hold long notes through the tail. Reach 50% in each section to continue. Miss a section and you can retry from its checkpoint. Switch to Rehearsal on the briefing screen for a no-fail run.',
 [('Move through menus','Arrow keys · D-pad'),('Left, middle and right lanes','Z, X, C · A, B, C'),('Confirm or go back','Z or X · A or B'),('Pause song','Enter · Start')],
 'The Genesis edition pairs the original 21 charts and comic illustrations with new three-channel arrangements for the console sound chip. Use the eight-tap calibration in Soundcheck to adjust for display and audio delay. Tour progress, settings and best scores save locally.',
 [('bell','Holding a note in Split the Bell'),('sleeve','Rattle on the tour menu'),('rescue','Two on the Rope in the service tunnel')]),
 ('rig','riggins','Riggins','1 player · Clay puzzle adventure',
 'Guide Riggins and Meepmop through ten scenes in two stories. Collect eight field notes and hang both pictures in the bedroom.',
 'In The Impossible Lesson, pick up the crooked house and show it to Meepmop. Roll clay, paint three footprints, aim a pencil bridge and climb the unfinished cliff. In The Rain Garden, choose paper gutters or a sponge, then answer the bells as Meepmop.',
 [('Move and aim','Arrow keys · D-pad'),('Use or confirm','Z · A'),('Roll clay','Hold Z or A and move right'),('Jump or cancel','X · B'),('Field notebook','C'),('Pause or confirm','Enter · Start')],
 'The gold arrow marks your next task. Investigate mint marks for notebook entries. Story Shelf keeps separate checkpoints. Finish The Rain Garden and choose Try the Other Tool to earn the other watering mark. The Genesis cartridge uses the original sets and puppet poses with a new PSG score and bell tones. Use Genesis Plus GX with SRAM enabled.',
 [('river','Riggins aiming the pencil over Coffee-Stain River'),('cliff','Choosing handholds on the Unfinished Cliff'),('garden','Meepmop in the moonlit bell garden')]),
 ('fuse','splinter-fuse','Splinter & Fuse','1–2 local players · Delivery puzzle',
 'Deliver an arcade cabinet to Pixel Pit without flattening Dot’s fern. Play the three original jobs alone or with a partner.',
 'Break the three crates marked + and build the ramp on the blue pad. Flip the red lever to protect the fern, then swing at the brake marked ! below the cart. Follow the cabinet up the ramp and install it in the raised bay.',
 [('Move','Arrow keys · D-pad'),('Swing or select','Z · A'),('Use or install','X · B'),('Jump','C'),('Swap solo hero','X + C · B + C or use the pause menu'),('Confirm or pause','Enter · Start'),('Second keyboard player','WASD to move, F to swing, G to use, H to jump, R to pause')],
 'Choose Local Co-op on the title screen, then Start Odd Job. The Fragile Express requires the fern to survive. One Terrible Shift has a 90-second deadline. Jobs / Records keeps medals, best scores and seven achievement stamps in cartridge SRAM or this browser. The Genesis version projects the original yard onto a fixed camera with pixel sprites.',
 [('yard','Splinter and Fuse in the workshop yard with three crates and the arcade cabinet'),('team','Two players sending the cart toward Pixel Pit on the safe route'),('records','Gold medals and personal best scores for all three contracts')]),
 ('flipper','flipper-riot','Flipper Riot','1–8 local players · Battle pinball',
 'Defend your drain in a circle of rival flippers. Win the 16-stage Adventure Circuit or build a new table in Arena Workshop.',
 'Pick Standard, Mayhem or Precision. Set Battle Seats before choosing Local Players. Up to 16 seats share the arena. In Mayhem, eight balls can race through moving gates at once. Each pickup follows the last player to hit the ball that collected it.',
 [('Flippers','← and → or A and B on a pad'),('Select or place','Z · A'),('Back or erase','X · B'),('Change tool','C'),('Start or pause','Enter · Start'),('Second keyboard player','A and D or F and G')],
 'The cartridge supports two regular controllers or up to eight players with two Team Player adapters. Use Genesis Plus GX with SRAM enabled to keep medals and Workshop tables. The web player supports up to 12 local seats with compatible controllers. Its saves stay in this browser.',
 [('chaos','Eight-ball Mayhem on Chaos with two rotating gates'),('tidal','A late rally on Tidal with Heavy Ball active'),('circuit','The opening stage of Adventure Circuit and the locked arenas ahead')]),
 ('moth','mothlight-commons','Mothlight Commons','1 player · Rooftop puzzle',
 'Build a tiny rooftop garden for glowing moths. Play all 18 original contracts, grow a daily garden or design freely.',
 'Lanterns light rows and columns until they reach a chimney or roost. Each lit garden draws one visitor and earns one extra visitor beside a pond. A roost beside two or more lit gardens brings three more. Only shared edges count. A hint clears mismatched pieces and restores one piece of the reference design.',
 [('Select a roof','← → on Contract'),('Move on the roof','Arrow keys'),('Place selected piece','Z · A'),('Undo','X · B'),('Cycle tools, including Erase','C'),('Reveal a hint','Hold X, press C · B + C'),('Menu and photo mode','Enter · Start')],
 'All 18 roofs are selectable. Daily play uses your local date in the browser. On Genesis, set the date with the directional pad. The cartridge saves cleared contracts, high scores, settings and the most recent photo. In photo mode, use Save PNG in the browser. Press a game button to return.',
 [('garden','Lanterns lighting a rooftop garden by moonlight'),('photo','A completed rooftop with the controls hidden'),('all','All 18 campaign contracts complete')]),
 ('six','sixfold','Sixfold','1 player · Six-suit Klondike',
 'Play the original 78-card solitaire game with six matching foundations, alternate-color runs and Draw One or Draw Three.',
 'Build each foundation from Ace to King in the matching suit. Move alternating runs between the seven columns. Only a King-led run can fill an empty column. Recycle the stock as often as needed.',
 [('Browse piles','← →'),('Choose an exposed card','↑ ↓'),('Select or place','Z · A'),('Cancel','X · B'),('Draw or recycle','C'),('Pause and options','Enter · Start')],
 'Use the pause menu for Undo, Redo, Hint, To Foundation and Auto-Finish. Continue restores the current deal from the cartridge save or this browser. U denotes Cups and X denotes Shields.',
 [('deal','Opening tableau for the original seed-0 deal'),('midgame','A game in progress with foundations and stock'),('win','Victory after all six foundations reach King')]),
 ('snow','snowball-showdown','Snowball Showdown','1 player · Winter arena shooter',
  'Clear the original twelve-wave Winter Cup across Hearthlight Village, Glacier Gardens and Midnight Market. Face the Snow King, Frostbite Captain and Winter Warden.',
  'Choose Adventurer, Santa or Elf and stack nine upgrades. Endless keeps the arenas cycling. Daily Challenge seeds a new fight from the date without replacing your saved campaign wave.',
  [('Move and aim','Arrows'),('Throw','Hold Z · A'),('Dash','X · B'),('Avalanche','C'),('Pause','Enter · Start')],
  'The browser uses the UTC date. Set it manually on cartridge. Choose Continue Wave to restore the saved fighter, score and spawn seed. Settings includes aim lock while throwing.',
  [('menu','Fighter, campaign and difficulty selection'),('fight','The first wave in Hearthlight Village'),('avalanche','Avalanche projectiles around the Adventurer')]),
 ('lid','ex-can-spray','Ex, Can & Spray: The Great Lid-Off','1 player · Comic puzzle adventure',
  'Reunite Can with his original lid across twelve story routes and four after-hours jobs. Push carts with Ex, carry passengers with Can and cross single gaps with Spray.',
  'Dock each cart, bring every passenger to the blue shelter and reach the flag. Three routes end in timed beam relays. The final story route ends with the market lid catch. The optional washer and move target earn a gold badge.',
  [('Move','Arrows'),('Switch character','Z · A or C'),('Undo','X · B'),('Pause','Enter · Start'),('Engage relay','Z · A')],
  'The route book records the best move count and gold badges. Continue Story restores the active board and undo history. Use Options for assisted relay timing and the lid catch. This original is a single-player game.',
  [('shelter','Can on the passenger delivery route'),('relay','The original beam timing challenge'),('landing','Catching Can’s lid at the market')]),
 ('chain','chainfall','Chainfall Deluxe','1–16 local seats · Strategy',
  'Play Classic Square, Trinity Triangle, Hive Hexagon, Prism Cube, Nova Sphere, Summit Pyramid, Halo Cylinder, Atlas Volume Cube and Orbit Original Sphere. Each board preserves its original links, jumps and starting positions.',
  'Play the six original presets, all 24 solo challenges, the tutorial, or eight Quick Tables. Set each local seat to Human or CPU and customize teams, clocks, capture, placement, reserves and scoring.',
  [('Move','Arrows'),('Select / place','Z · A'),('Cancel / pass / end chain','X · B'),('Board view and hints','C'),('Pause, save, undo','Enter · Start'),('Second controller','WASD · F/G/H · R')],
  'Pass controller one to the active player. Seat two also accepts controller two. Use the view menu to rotate, zoom or inspect X, Y and Z slices. Use a slice on Atlas to reach interior cells. Save the table from Pause and choose Continue Table after a reset. Start a jump with a highlighted landing and continue along the gold markers.',
  [('atlas','Interior layer of the Atlas Volume Cube'),('multiplayer','Local players placing stones on the original square board'),('challenge','Solo challenge one with its original capture chain')]),
 ('foos','ar3na-foosball-circuit','AR3NA: Foosball Circuit','1–2 players · Spring football',
  'Flick an anchored striker or work a classic rod table. Play all five original arenas, including the closed angles of Neon Octagon and the momentum portals of Orbit Relay.',
  'Choose Arcade, Couch Versus, five-match Circuit Cup, Practice, Score Rush, Survival, Golden Goal or Bankshot. Bankshot awards two points after a wall or bumper rebound. In Survival, scoring adds time and conceding costs a life.',
  [('Select player or rod','Left / Right'),('Aim or slide','Up / Down'),('Flick','Z · A'),('Power flick','X · B'),('Aim on rods','Hold C and press Up / Down'),('Pause','Enter · Start'),('Player two','WASD · F/G/H · R')],
  'Use Couch Versus for two local players. The pause menu plays the last goal replay with C. In Practice, C re-serves and holding B enables CPU sparring. The Genesis pad replaces desktop mouse aiming.',
  [('lobby','Mode, arena and captain selection'),('versus','Local Spring Flick match on Sunset Circuit'),('rods','Local Classic Rod match on Neon Octagon')]),
 ('bell','pocket-bellworks','Pocket Bellworks','1 player · Billiards puzzle',
  'Ring every bell and dock the ball across 20 tables. Plan caroms around brass rails, bumpers and relay gates.',
  'Continue the five-chapter tour, pick any table from the Table Book, or play a date-seeded three-table daily set. Match or beat par for a gold seal.',
  [('Aim','Left / Right'),('Power','Up / Down'),('Strike','Z · A'),('Undo in tour','X · B'),('Shot guide','C'),('Pause','Enter · Start')],
  'The tour saves after each stroke. Rewatch your best route from the Table Book. Daily sets disable undo. The browser uses UTC, and the cartridge lets you set the date. Genesis controls use a directional pad.',
  [('workshop','Pocket Bellworks title menu and table tour'),('first-light','First Light with the shot guide active'),('roll','Opening shot on the first table')]),
 ('light','lastlight-battery','Lastlight Battery','1 player · Coastal defense',
 'Hold the lighthouse until dawn. Rotate the coastal battery, manage heat and choose a refit after each wave. Dreadnoughts arrive on waves four and eight.',
 'Select Night Patrol for the original eight waves, Daily Watch for a date-seeded run or Endless Tide to keep going. Lead fast boats with short bursts. A full heat gauge locks the cannon until it cools to 22 percent.',
 [('Turn','Left / Right'),('Fire','Hold Z · A'),('Pulse','X · B'),('Pause','Enter · Start'),('Select','Arrows'),('Confirm','Z · A')],
 'Pulse hits every boat, pushes the fleet back and vents 30 heat. It takes 16 seconds to recharge before upgrades. Assist slows boats and reduces damage but disables daily records. Set the date manually on cartridge. The browser starts with UTC. In the pause menu B opens the manual and C returns to harbor.',
 [('watch','Defending the light against approaching boats'),('pulse','A pulse expanding from the coastal battery'),('dock','Selecting a refit between waves')]),
 ('dark','blackout-salvage','Blackout Salvage','1 player · Exploration and survival',
 'Salvage a flooded power station over five contracts. Bring cargo back, restore the relays and find the extraction hatch before the tide reaches the switchgear.',
 'Walk to a gold crate, relay or supply and press A. Return to the teal cross at home and press A to bank your cargo. Each relay costs 12 battery. The light keeps shades away. A pulse spends 18 battery to stun them for three seconds.',
 [('Move','Arrows'),('Take or use','Z · A'),('Lamp at rest','X · B'),('Sprint','Move and hold B'),('Stun pulse','C'),('Map','Enter · Start')],
 'On the map, press C to drop your last crate or A to toggle the lamp. Bank credits to improve your battery, cargo rack, boots and lining. Daily shifts use the UTC date. Assist mode halves incoming damage and extends a shift from four to six minutes. Campaign progress saves at the end of a shift.',
 [('cargo','Collecting cargo in a flooded corridor'),('relay','A relay room with supplies'),('upgrades','The equipment shop')]),
 ('quad','quadrift-gravity-riot','Quadrift: Gravity Riot','1 player · Four-way puzzle',
 'Launch seven shapes toward any of four walls. Leave room for the next block in the center and complete rows or columns to clear them.',
 'Choose a direction and watch the landing outline. B rotates clockwise. Tap C and then Left or Right to shift a lane, or C then Down to turn counterclockwise. Launch with A. Reactor and Overdrive launch automatically when the timer expires. Freeflow gives you unlimited thinking time.',
 [('Aim','Arrows'),('Launch','Z · A'),('Rotate','X · B'),('Actions','C'),('Pause','Enter · Start')],
 'C then A uses Nova to clear the densest 5 by 5 region for 35 energy. C then B spends 50 on a Surge toward the selected wall. C then Up adds three seconds for 20 energy. Each placement restores 5 energy and each line restores 15. Your best score is shared across modes.',
 [('landing','Freeflow with a landing preview'),('powers','Lane and power controls'),('surge','A northward surge in Freeflow')]),
 ('tea','comet-kettle','Comet Kettle','1 player · Gravity puzzles',
 'Pour a tiny comet around two planets into a waiting cup. Try all 18 recipes, a daily brew or endless layouts. Each orbit holds three mint leaves.',
 'Left and right rotate the launch by one degree. Up and down change speed by five. Follow the dotted preview, then press A to pour. Press A once in flight to slow the comet by 35%. The last flight leaves a ghost to guide your next try.',
 [('Rotate','Left / Right'),('Speed','Up / Down'),('Pour or slow','Z · A'),('Retry','X · B'),('Recipe hint','C'),('Menu','Enter · Start')],
 'C shows a tested launch. A first-pour win earns gold, two or three pours earn silver and later wins earn bronze. The recipe book saves your campaign medals and leaves. Set the date on a cartridge or use the current browser date for the daily puzzle.',
 [('orbit','Setting a launch angle for a recipe'),('pour','A comet in flight'),('book','The completed recipe book')]),
 ('bands','rubberband-frenzy','Rubberband Frenzy','1–4 players · Local strategy',
 'Stretch bands across a board of 121 pegs. Close a triangle to claim it and keep your turn. Play solo, take on friends or mix human and computer seats.',
 'Choose one to four seats and how many are human. Pick three or four edges and straight or zigzag paths. Select one peg, then move to another. A gold route is legal. Close a triangle using a rival’s edges to score. A single band cannot form an entire triangle.',
 [('Move','Arrows'),('Select peg','Z · A'),('Cancel or hint','X · B'),('Power cards','C'),('Pause','Enter · Start')],
 'Each capture gives a 45% chance at an extra band, a steal or an edge removal. Cards can backfire. High score wins when no band fits. Pass one pad or share two between odd and even seats. Pad two uses WASD and F, G, H. Press B on the title screen to resume a saved match.',
 [('match','Four players claiming triangles'),('preview','The move preview'),('score','Round scores')]),
 ('mine','yeti-below','Yeti Below','1 player · Mining and exploration',
 'Take a shovel and a cart into a 64-row cave. Recover four lost relics, build a collection and hire moles, beetles and robots to help on the next descent.',
 'Walk through open tiles or turn toward a block. Hold A to dig. Press C to move a cursor anywhere in the cave and dig next to an open tunnel. Look in column nine for the relic at the marked row. Bank finds before your cart fills. Send the cart with B without ending your expedition.',
 [('Walk or aim','Arrows'),('Dig','Z · A'),('Bank finds','X · B'),('Toggle cursor','C'),('Pause','Enter · Start')],
 'Press Start twice to save and visit the cabin. Start then A ends the expedition, banks your haul and awards a bonus for the requested relic. Each run rotates through loose earth, lucky veins and sturdy stone. The mine saves every five seconds. Use Save PNG for a browser photo.',
 [('shaft','Following the central shaft toward the ancient sandwich'),('minerals','A dig through sturdy stone and crystal deposits'),('museum','All four relics in the treasure collection')]),
 ('fix','odd-fixes','Odd Fixes','1 player · Repair shop',
 'Open a neighborhood workshop for seven days. Meet four regulars, diagnose twelve faults in six kinds of appliances and bring all 21 jobs to the repair fair. Continue in endless mode.',
 'Remove four screws, then choose a component to test. Inspect the unstable one with B. Replace a part, reconnect the leads in order, clean five spots or time the soldering iron. A wrong repair or replacement costs three coins in tips. Soldering misses are free. Test the finished item before handing it back.',
 [('Choose','Arrows'),('Test or confirm','Z · A'),('Inspect or back','X · B'),('Shop','C'),('Menu','Enter · Start')],
 'Visit the shop for a scanner, a wider soldering window or plants that earn five more coins per job. Work in progress saves on this device. New Story replaces the current shop after confirmation. Save PNG captures the workbench in the browser.',
 [('scan','Scanning a device at the workbench'),('seal','Professor Bramble and the repair sequence'),('upgrades','Workshop upgrades')]),
 ('nexus','nexus-wars','Nexus Wars','1, 2 or 4 players · Strategy',
 'Take turns on 217 hexes. Capture a rival’s territory, set off energy crystals and race to connect three golden Nexuses. Choose Classic, Dominion or Nexus Rush.',
 'Start in your edge sector. Later pieces must touch land you own. A white anchor marks a legal move. Cover rival hexes to claim them. Complete a surround on four sides or all available sides at an edge to take another hex. Cyan bars show the reach of a crystal cascade.',
 [('Move','Arrows'),('Place / confirm','Z · A'),('Next shape','X · B'),('Rotate','C'),('Battle menu','Enter · Start')],
 'Choose solo, two or four local players, or watch a computer match. Pass one pad or enable Two Pads. The second keyboard uses WASD, F, G, H and R. Seats one and three share Pad 1. Open Start to pass, zoom or turn the board. Dominion requires 87 hexes, Nexus Rush requires three links, and either win works in Classic. Four passes end the match on territory.',
 [('dominion','Four factions in a Dominion match'),('couch','Four local players in couch mode'),('close','Board detail in the close view')]),
 ('patch','pocket-patch','Pocket Patch','1 player · Garden design',
 'Grow a garden for three visitors. Meet their requests for flowers, variety and a lily pond, or switch to free decorating. Keep an album of your favorite layouts.',
 'Open the catalog and choose from 12 decorations. Place an item on an empty square. Removing it returns the full seed cost. To complete a pond pair, put a flower beside the pond in the same row or column. Open the garden menu and welcome your visitor when all requests are met.',
 [('Move','Arrows'),('Place / confirm','Z · A'),('Remove / back','X · B'),('Catalog','C'),('Garden menu','Enter · Start')],
 'The garden saves after each change. Use Start for undo, sandbox or Take Photo. The cartridge album stores the last 20 layouts. In the browser, choose Save PNG while viewing a photo to download it.',
 [('garden','The third visitor and a garden ready for the visit'),('catalog','Twelve decorations from the original sprite set'),('photo','A saved garden in photo mode')]),
 ('brew','bottled-tuesdays','Bottled Tuesdays','1 player · Shop simulation',
 'Run a weather shop for 12 days. Bottle six kinds of weather and use the sky outside to speed up production. Try a three-day daily market or an endless workshop.',
 'Switch pages with Left and Right. On Stock, add two ingredients. On Mix, prepare a recipe in one step. Press C to brew, then deliver an entire order for bonus stars or sell a single jar on the Shelf page. Every sale changes the weather for 18 seconds.',
 [('Change page','← →'),('Choose row','↑ ↓'),('Add / prepare / sell','Z · A'),('Clear bottle','X · B'),('Brew','C'),('Pause / upgrades','Enter · Start')],
 'Pause or finish a day to improve your three collectors and storage. Orders have no deadline. Only the campaign saves, so you can try a daily market without replacing it. The daily market uses the local date in your browser. Set it manually on Genesis.',
 [('orders','Three weather orders on day eleven'),('mix','The six recipes during a thunderstorm'),('stock','Sun, rain and wind collectors')]),
 ('corner','cornerfall','Cornerfall','1–4 players · Strategy',
 'Claim territory with 21 shapes. Play a 12-round Blitz, a 30-round Circuit or Classic without powers. Pass a controller among friends or fill open seats with computer rivals.',
 'Cover your own corner on the first move. Connect later pieces diagonally without touching your own edges. Placing a piece earns two energy. You can use one power per turn in Circuit and Blitz. The most occupied squares win after the round limit, four passes or the final piece.',
 [('Move cursor','Arrows'),('Place','Z · A'),('Next shape','X · B'),('Rotate','C'),('Turn menu','Enter · Start')],
 'In the Turn menu you can flip pieces, ask for a suggestion, use a power or pass. Select two pads for alternating seats. Players 1 and 3 use the first pad. Players 2 and 4 use WASD, F, G, H and R or a second gamepad. A match saves automatically after each turn. Choose Continue on the title screen to load it.',
 [('table','A four-way contest for territory'),('shapes','The 21 shapes in a fresh hand'),('powers','The six powers and their energy costs')]),
 ('parcel','parcel-junction','Parcel Junction','1 player · Rail puzzle',
 'Route parcels through 24 contracts in three chapters. Rotate rails, stagger departures and hold carts at signals. Try the daily dispatch or build and save a custom yard.',
 'A dark tile with a bright symbol is an outbound depot. Find the matching symbol on a light tile. Use the directional pad to select a tile. Turn track or change an outbound delay with A and B. Press Start and select Dispatch to run the yard. Two carts cannot share a square or swap places on the same beat. Clear at par without hints to earn three stars.',
 [('Move cursor','Arrows'),('Turn / increase','Z · A'),('Reverse / decrease','X · B'),('Undo / step','C'),('Dispatch menu','Enter · Start')],
 'Pick Step One Beat to inspect the crossing. During dispatch A pauses, B stops and C advances a beat. In the workshop use Start to change tools, batch size or signal holds and to save or load your yard. Daily Dispatch uses UTC. Set the date manually on Genesis. Stores one yard and 160 daily results.',
 [('traffic','Three routes in Evening Rush'),('plan','Preparing the first route'),('yard','The Yard tools palette')]),
 ('office','clock-out-ghost-in','Clock Out, Ghost In','1 player · Puzzle',
 'Record your route to a letter pad, clock out and work alongside your past self. Clear all 18 original office contracts, then try the daily desk.',
 'Every ghost replays your moves from the start of the shift. Park one on each pad so your final worker can pass the matching doors. Collect all the stamps on that last trip. Cross an audit tile on an even turn or undo the move.',
 [('Move','Arrows'),('Clock out / select','Z · A'),('Wait / back','X · B'),('Undo','C'),('Menu','Enter · Start')],
 'The browser uses your local date. On the cartridge, select Daily Desk and set the date manually. Contract scores, options and up to 150 daily results are saved. Undo stores up to 8,192 actions.',
 [('floor','A late contract with the office staff'),('first','Planning a route in the first office'),('report','The final performance report')]),
 ('block','block-battler','Block Battler','2–4 players · Local',
 'Take turns dropping one piece at a time. Clear two or more lines to send junk to every opponent. The last player with room to build wins.',
 'Pick 2, 3 or 4 players and pass one controller, or select Two Pads. Players 1 and 3 share the first pad. Players 2 and 4 share the second. Each cleared row earns 100 points. A double sends one junk row, a triple sends two and a four-line clear sends three. Occupy the top row after locking and you’re out.',
 [('Slide / select','← →'),('Rotate','Up / Z · A'),('Lower','Down'),('Hard drop','X · B'),('Start / pause','Enter')],
 'The second keyboard uses WASD, F, G and R for directions, rotate, drop and Start. On touchscreens, switch the pad below the game. This is a local match on one screen.',
 [('four','Four players with separate boards'),('sent','A multi-line attack in a three-player game'),('win','A two-player match at the winning turn')]),
 ('brass','brassroot-hallow','Brassroot Hollow','Farming and campaign',
 'Grow and cross seven cultivars, raise livestock, and light the beacon to bring the mail ferry home.',
 'Work the original farm across four seasons. Grow crops, tend hens and sheep, cook, trade, and build farm improvements. Gather the materials for four Landing repairs in the First Crossing campaign. Keep farming after the ferry returns.',
 [('Walk and face','Arrow keys'),('Use the current tool','Z · A'),('Aim and use without moving','Direction + Z · Direction + A'),('Cycle tools','C'),('Open or leave a menu','X or Enter · B or Start')],
 'The Genesis edition presents the farm as a top-down tile map and saves your progress after each farm action. The browser and cartridge use separate local saves.',
 [('farm','The farm on the first morning'),('repair','The Tideglass delivery request'),('ending','The restored Crossing after loading the save')])
]
def render(page,write,origin):
    pages=[]
    def emit(p,title,intro,body,schema,image):
        doc=page(p,title,intro,'<div class="wide cart">'+body+'</div>',schema,image=image)
        if p.endswith('/riggins-and-the-borrowed-sun/'):
            import rom_releases
            doc=rom_releases.identity(doc)
        write(p.strip('/')+'/index.html',doc.replace('</head>',f'<link rel="stylesheet" href="{URL}play.css?v=5"></head>'))
        pages.append(p)
    nav='<nav aria-label="More games"><a href="/roms/retro/releases/">Drunk Kitty Studio releases</a><a href="/roms/">ROMs &amp; emulation</a><a href="'+URL+'">Genesis games</a><a href="/roms/retro/brands/">Arcade editions</a></nav>'
    items=[];cards=''
    for key,slug,name,mode,intro,details,controls,note,images in GAMES:
        path=URL+slug+'/'
        rom=path+key+'.md'
        digest=hashlib.sha256((ROOT/rom[1:]).read_bytes()).hexdigest()
        pics=[(path+k+'.png',alt) for k,alt in images]
        info={'@type':'VideoGame','name':name,'description':intro,'gamePlatform':'Sega Genesis','url':origin+path,
             'downloadUrl':origin+rom,'screenshot':[origin+x for x,_ in pics],'potentialAction':{'@type':'PlayAction','target':origin+path}}
        items.append(info)
        def buttons(label,m):return f'<button data-pad="{m}" type="button">{label}</button>'
        keys=''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in controls)
        touch=''.join(buttons(a,m) for a,m in [('↑',1),('←',4),('↓',2),('→',8),('A',16),('B',32),('C',64),('Start',128)])
        gallery=''.join(f'<figure><a href="{pic}"><img src="{pic}?v=art25" width="320" height="224" alt="{alt}"></a><figcaption>{alt}</figcaption></figure>' for pic,alt in pics)
        links=f'<a class="get" href="{rom}" download>Download Genesis ROM ↓</a>'
        multi=key in ('block','nexus','chain','foos','bands','corner','flipper','fuse')
        preview=1 if key in ('snow','foos','bell','chain','six') else 0
        pic,alt=pics[preview]
        cards+=f'<article data-local="{int(multi)}"><a href="{path}"><img src="{pic}?v=art25" width="320" height="224" loading="lazy" alt="{alt}"></a><div><small>{mode}</small><h2><a href="{path}">{name}</a></h2><p>{intro}</p><a class="go" href="{path}">Play now →</a> {links}</div></article>'
        body=f"""{nav}<div class="cab"><section aria-label="Web game" class="desk" data-game="{key}">
        <canvas width="320" height="224" tabindex="0" aria-label="{name} game. Choose Start to begin."></canvas>
        <div class="tools"><button class="pause">Pause</button><button class="sound" aria-pressed="true">Sound on</button><button class="expand">Fullscreen</button>{'<button class="photo" hidden>Save PNG</button>' if key in ('patch','fix','mine','moth') else ''}
        <select aria-label="Touch controller" {'' if key in ('block','corner','nexus','bands') else 'hidden'}><option value="0">Pad 1</option><option value="1">Pad 2</option></select></div>
        <div class="touch">{touch}</div><div role="status">Starting game…</div></section>
        <aside><small>{mode}</small><h2>How to play</h2><dl>{keys}</dl>
        <p>Use a keyboard, gamepad or touch controls. Press P to pause the browser player.</p>{links}
        <details><summary>Cartridge details</summary><p>{(ROOT/rom[1:]).stat().st_size//1024} KiB · .md · Sega Genesis / Mega Drive · SRAM</p>
        <p>SHA-256 <code>{digest}</code></p></details></aside></div>
        <div class="story"><p>{details}</p><p>{note}</p></div>
        <h2>Genesis gameplay</h2><p>Captured in Genesis Plus GX with the updated cartridge artwork.</p><div class="captures">{gallery}</div>
        <p>Captured in Genesis Plus GX. Physical hardware is untested. The browser runs the game code compiled for the web. Browser saves stay on this device.</p>
        <script defer src="{URL}play.js?v={6 if key=='moth' else 5}"></script>"""
        if key in ('rig','sun'):
            body=body.replace(URL+'play.js?v=5',path+'play.js?v=1')
        if key=='fuse':
            body=body.replace(URL+'play.js?v=5',path+'play.js?v=1').replace('aria-label="Touch controller" hidden','aria-label="Touch controller"')
        if key=='flipper':
            options=''.join(f'<option value="{i}">Player {i+1}</option>' for i in range(12))
            body=body.replace('<select aria-label="Touch controller" hidden><option value="0">Pad 1</option><option value="1">Pad 2</option></select>',
                              f'<label>Touch controller <select>{options}</select></label>')
            body=body.replace(URL+'play.js?v=5','/roms/retro/flipper-riot/play.js?v=1')
            body=body.replace('Press P to pause the browser player.','Use Pause to stop the browser player.')
        for version in ('1','5','6'):
            body=body.replace('play.js?v='+version,'play.js?v=art25')
        if key=='sun':
            body=body.replace('<h2>Genesis gameplay</h2>','<section id="edition"><h2>About this edition</h2><p>Drunk Kitty Studio released this free Sega Genesis / Mega Drive port on December 20, 2026. It adapts the original <em>Riggins and the Borrowed Sun</em> into a 2D adventure with six chapters and two endings.</p><p>We used generative AI to help write game code and create sprite and background artwork. The characters draw on the original clay models. The score adapts three musical cues from the original game.</p><p><a href="/roms/retro/releases/distribution.txt">ROM sharing terms</a> · <a href="/roms/retro/releases/">Browse the console releases</a></p></section><h2>Genesis gameplay</h2>')
        emit(path,name+' · Genesis',intro,body,{'@context':'https://schema.org',**info},pics[0][0])
    title='Genesis games from the originals'
    intro=f'Play {len(items)} games in your browser or download their Genesis ROMs. Each edition draws on its original project and includes new 16-bit artwork.'
    cards=f"""<p><a class="go" href="{URL}drunk-yeti-genesis-originals.zip" download>Download all {len(items)} Genesis ROMs ↓</a> ZIP with a play guide and checksums</p>
    <p>See the Genesis Plus GX captures on each game page. You can play here or load the cartridge in a compatible emulator.</p>
    <div class="finder" hidden><label>Find a game <input type="search" placeholder="Title or genre" autocomplete="off"></label>
    <label><input type="checkbox"> Local multiplayer</label><output aria-live="polite"></output></div>
    <div class="shelf">{cards}</div><script defer src="{URL}play-find.js?v=1"></script>"""
    emit(URL,title,intro,nav+cards+'<p>Looking for the shorter versions? <a href="/roms/retro/brands/">Browse the 60 arcade editions on nine consoles.</a></p>',{'@context':'https://schema.org','@type':'CollectionPage','url':origin+URL,'name':title,'hasPart':items},URL+GAMES[0][1]+'/'+GAMES[0][-1][0][0]+'.png')
    return pages
