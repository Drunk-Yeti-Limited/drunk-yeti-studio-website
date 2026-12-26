"""Shared navigation, crawlable directory and hand-authored page integration."""
from html import escape as esc
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ASSETS = '<link rel="stylesheet" href="/wayfinding.css?v=21"><script defer src="/wayfinding.js?v=21"></script>'
MAKER = '/tools/retro-maker/'
GUIDE = MAKER + 'guide/'
GROUPS = [
    ('Play', [('Browser games','/play/'), ('Game jams','/jams/'), ('All games','/games/'), ('ROMs & emulation','/roms/'), ('Retro arcade','/roms/retro/'), ('Mods','/mods/')]),
    ('Create', [('Retro Maker 2.1',MAKER), ('Maker guide',GUIDE), ('Creative tools','/create/'), ('All software','/tools/'), ('Asset packs','/assets/'), ('Linux projects','/os/')]),
    ('Tabletop & stories', [('Tabletop & toys','/tabletop/'), ('Board games','/tabletop/board-games/'), ('Cards','/tabletop/card-games/'), ('Toys','/tabletop/toys/'), ('Comics','/comics/'), ('Worlds & media','/worlds/')]),
    ('Studio', [('News','/news/'), ('About us','/about/'), ('Press & contact','/press/'), ('Support','/help/'), ('Desktop Buddy','/desktop-buddy/'), ('Your account','/account/')])
]
def anchor(title, url, path=''):
    attr = ' aria-current="page"' if path == url else ''
    return f'<a href="{esc(url,quote=True)}"{attr}>{esc(title)}</a>'

def header(path):
    direct = [('Play','/play/'),('Create','/create/'),('Retro Maker',MAKER),('ROMs','/roms/'),('Tabletop','/tabletop/'),('Worlds','/worlds/')]
    if path == '/':
        direct = [('Games','/games/'),('Arcade','/arcade/'),('Create','/create/'),('Retro Maker',MAKER),('ROMs','/roms/'),('Tabletop','/tabletop/'),('Worlds','/worlds/')]
    links = ''.join(anchor(label, url, path) for label,url in direct)
    groups = ''.join('<div><strong>'+esc(label)+'</strong>'+''.join(anchor(t,u,path) for t,u in items)+'</div>' for label,items in GROUPS)
    if path == '/':
        groups = groups.replace('Retro Maker 2.1', 'Retro Maker 2.2')
        groups = groups.replace('<strong>Play</strong>', '<strong>Play</strong>'+anchor('Drunk Yeti Arcade','/arcade/'))
        groups = groups.replace('<strong>Create</strong>', '<strong>Create</strong>'+anchor('Developer portal','/arcade/creators/'))
    return f"""<header class="dy-head"><div class="dy-bar">
    <a class="dy-brand" aria-label="Drunk Yeti Studio home" href="/"><img src="/assets/account-logo.webp" width="49" height="42" alt=""><span>DRUNK YETI<small>STUDIO</small></span></a>
    <nav class="dy-direct" aria-label="Main navigation">{links}</nav>
    <div class="dy-utils"><details class="dy-menu"><summary><i aria-hidden="true"></i><span>Explore</span></summary>
    <div class="dy-drawer"><div class="dy-cols">{groups}</div>
    <div class="dy-end"><a href="/explore/">Full studio directory →</a><a href="/search/">Search all releases →</a></div></div></details>
    <a class="dy-search" href="/search/" aria-label="Search the studio"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg></a>
    <a class="dy-account" href="/account/">Account ↗</a></div></div></header>"""

def directory(page,write,pages,origin):
    """Use generator metadata so new product and article routes show up automatically."""
    groups = [('Games',('games','play','roms','mods','arcade','jams','roblox','fortnite')),('Tools & assets',('create','tools','assets','os')),
              ('Tabletop & toys',('tabletop',)),('Comics & media',('comics','worlds','short-films','soundtracks','gifs','giphy','magazines')),
              ('Platforms',('windows','steam','android','apple')),('News',('news',)),('Studio & help',())]
    entries = [[] for _ in groups]
    allpages = {**pages, '/desktop-buddy/':('Desktop Buddy',''), '/press/game-coverage/':('Game coverage',''),
        '/worlds/field-guide/':('Field guide',''), '/gifs/':('Studio GIFs',''), '/privacy/':('Privacy','')}
    for url,(title,_) in allpages.items():
        family = 'create' if url == '/arcade/creators/' else url.split('/')[1]
        group=next(i for i,(_,kinds) in enumerate(groups) if not kinds or family in kinds)
        entries[group].append((title,url))
    jumps=''.join(anchor(title,'#group-'+str(i)) for i,(title,_) in enumerate(groups))
    sections=[]
    for i,items in enumerate(entries):
        title=esc(groups[i][0])
        links=''.join('<li>'+anchor(label,url)+'</li>' for label,url in sorted(items,key=lambda x:x[0].casefold()))
        sections.append(f'<section id="group-{i}" data-dy-section><h2>{title}</h2><ul>{links}</ul></section>')
    body=f"""<div class="dy-directory"><form action="/search/" role="search"><input name="q" type="search" maxlength="120" aria-label="Filter the directory" placeholder="Filter pages by title"><button>Search entire site</button></form>
    <div class="dy-jumps">{jumps}</div><p role="status" id="dy-total">{len(allpages)} studio pages</p>
    {''.join(sections)}<p><a href="#main">Back to the directory ↑</a></p></div>"""
    write('explore/index.html',page('/explore/','Studio directory','Browse games, creative tools, guides, tabletop collections and news. Search the entire site for individual store releases.',body))
    return '/explore/'

def update_static():
    missing = ROOT/'404.html'
    recovery = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Page not found | Drunk Yeti Studio</title><link rel="stylesheet" href="/collections.css">{ASSETS}</head><body class="studio-page">{header('/404.html')}<main class="dy-directory"><h1>Page not found</h1><p>Search the studio or jump to a collection.</p><form role="search" action="/search/"><input name="q" type="search" aria-label="Search the studio" placeholder="Game, tool or topic" required><button>Search</button></form><div class="dy-jumps"><a href="/explore/">Studio directory</a><a href="/tools/retro-maker/">Retro Maker</a><a href="/roms/">ROMs &amp; emulation</a><a href="/help/">Support</a></div></main></body></html>"""
    missing.write_text(recovery)
    for route in ('/', '/desktop-buddy/', '/gifs/', '/worlds/field-guide/'):
        f = ROOT/route.strip('/')/'index.html'
        text=f.read_text()
        # The homepage nests its old nav in the header. Older static pages placed it directly after.
        text,n=re.subn(r'<header(?: class="dy-head")?>.*?</header>(?:\s*<nav [^>]*class="studio-nav"[^>]*>.*?</nav>)?',lambda _:header(route),text,count=1,flags=re.S)
        if n!=1:raise ValueError('Missing site header for '+route)
        if ASSETS not in text:text=text.replace('</head>',ASSETS+'</head>')
        if route=='/':
            text=text.replace('catalog.js?v=studio-search-1','catalog.js?v=21').replace('studio-search.js?v=1','studio-search.js?v=22').replace('studio-search.js?v=21','studio-search.js?v=22')
            text=text.replace('href="#work">Skip to the work','href="#home">Skip to content')
            if '<div class="footer-links"><a href="/explore/">' not in text:
                text=text.replace('<div class="footer-links">','<div class="footer-links"><a href="/explore/">Directory</a><a href="/tools/retro-maker/">Retro Maker</a><a href="/roms/">ROMs &amp; emulation</a>')
        if f.read_text()!=text:f.write_text(text)

PROMO = """<div class="dy-promo">
<a class="dy-cover" href="/tools/retro-maker/" aria-label="See the Retro Maker editors"><img src="/tools/retro-maker/cover.png" width="1260" height="1000" alt=""></a>
<div><span>GAME DEVELOPMENT  /  VERSION 2.2</span><h2><a href="/tools/retro-maker/">Retro Maker</a></h2>
<p>Build for nine classic consoles. Write game events, build 3D models for Nintendo 64 and PlayStation, or make 16×16 art.</p></div>
<div class="dy-promo-actions"><a href="/tools/retro-maker/">Explore Retro Maker →</a><a href="/tools/retro-maker/guide/">Read the guide</a></div>
</div>"""
