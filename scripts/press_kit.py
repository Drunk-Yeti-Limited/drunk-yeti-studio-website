"""Generate public editorial kits only from reviewed public studio assets."""
from html import escape as E
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PATH = '/press-kit/'
ARI = PATH+'a-rockets-intensity/'
CONTACT = 'support@drunkyetistudio.com'
ARTIST = 'https://3ichael7ambert.com/music/a-rockets-intensity/epk/'
CREDIT = 'Drunk Yeti Studio'
INVITATION = ('Journalists, bloggers, reviewers and other editorial publishers are welcome to feature our work '
              'and reproduce the studio-owned materials supplied here for editorial coverage. No advance permission is needed; '
              'please credit Drunk Yeti Studio and link to the relevant project when practical.')
LIMITS = ('This invitation does not authorize commercial resale of the supplied assets, redistribution of complete games, books or source files, '
          'use of third-party material outside its rights, or implying studio endorsement. Ownership stays with the respective rights holders. '
          'Nothing here limits lawful editorial use or fair use.')
BOILERPLATE = ('Drunk Yeti Studio is an independent game, software and multimedia studio. Our work spans original video games, '
               'creative applications, tabletop games, illustrated stories, music and the Drunk Yeti Desktop Buddy. '
               'Our guiding idea is “Design with a Technical Mind.”')
ARI_BLURB = ('A Rocket’s Intensity is an arcade space-action game from Drunk Yeti Studio. The browser hangar offers missions '
             'including Convoy Escort, Dogfight, Survival, Rift Race and Free Flight, with choices of airframes and visual styles. '
             'The hosted browser edition is a release candidate; the separately listed Steam edition has its own release information.')
TITLE = 'Drunk Yeti Studio press kit — media assets & editorial use'
DESCRIPTION = 'Official Drunk Yeti Studio press kit for journalists, reviewers and creators: studio facts, logos, game images, downloadable media and editorial permission.'
ARI_TITLE = 'A Rocket’s Intensity game press kit'
ARI_DESCRIPTION = 'Official A Rocket’s Intensity video game press kit: game facts, logo, cover art, Steam gallery screenshots, release links and editorial-use credit.'

BRAND = [
 ('Studio logo', '/assets/logo.png', 'Logo; keep the proportions and colors intact.'),
 ('Studio social image', '/assets/social-preview-v1.png', 'Studio promotional brand artwork, not a gameplay capture.'),
]
# The release gallery captions describe exactly what the existing public image shows,
# not current runtime behavior or platform parity. Store covers are not gameplay.
PROJECTS = [
 ('AR3NA: All-Stars','/games/ar3na/','/assets/studio/ar3na-world-tour.webp','Official release-gallery gameplay image: Grand Soccer match. Earlier build possible.'),
 ('Avalanca: Downhill Riot','/games/avalanca/','/assets/studio/avalanca-downhill-riot.webp','Official release-gallery interface image: Tour Championships menu. Earlier build possible.'),
 ('Snowlight','/games/snowlight/','/assets/studio/snowlight.webp','Official release-gallery interface image: Local Showdown menu. Earlier build possible.'),
 ('Klay Karts','/games/klay-karts/','/assets/covers/klay-karts.webp','Promotional cover artwork; not a gameplay screenshot.'),
 ('Forage Ahead','https://drunkyeti.itch.io/forage-ahead','/assets/covers/forage-ahead.webp','Promotional cover artwork; desktop release link. Android is separate.'),
 ('Xero','https://store.steampowered.com/app/2440580/','/assets/covers/xero.webp','Promotional artwork; not a gameplay screenshot.'),
 ('Hexfold','/games/hexfold/','/assets/studio/hexfold.webp','Official release-gallery interface image: simulated poker table. Earlier build possible.'),
 ('Yeti Forge','/tools/yeti-forge/','/assets/studio/yeti-forge.webp','Official release-gallery interface image: Audio bench. Earlier build possible.'),
 ('YHETI Studio','/tools/yheti-studio/','/assets/studio/yheti-studio.webp','Official release-gallery interface image: project workspace. Earlier build possible.'),
 ('Desktop Buddy','/desktop-buddy/','/assets/studio/desktop-buddy-cover.webp','Promotional cover artwork labeled Preview 5; not proof of a current installed build.'),
]
ARI_MEDIA = [
 ('A Rocket’s Intensity game logo','/assets/studio/arockets-intensity.webp','Official game logo. Not artist/music portraiture.'),
 ('A Rocket’s Intensity cover','/assets/covers/a-rockets-intensity.webp','Promotional game cover artwork; not a gameplay screenshot.'),
 ('Flight over a cloud field','/press-kit/media/ari-steam-gallery-1.webp','Official Steam release-gallery gameplay image, cloud flight and visible HUD. Build version not supplied.'),
 ('Cloud flight','/press-kit/media/ari-steam-gallery-2.webp','Official Steam release-gallery gameplay image, cloud field and visible HUD. Build version not supplied.'),
 ('Built environment','/press-kit/media/ari-steam-gallery-3.webp','Official Steam release-gallery gameplay image, structures and visible HUD. Build version not supplied.'),
]

def source(path):
    dest = ROOT / path.lstrip('/')
    if not dest.is_file():
        raise FileNotFoundError(f'Press kit asset missing: {path}')
    return dest

def zip_download(filename, files):
    # Stable timestamps and order make each local/daily generation byte-identical.
    buffer = BytesIO()
    with ZipFile(buffer, 'w', compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(files.items()):
            info = ZipInfo(name, (2026, 12, 22, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    path = ROOT / filename.lstrip('/')
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_bytes() != buffer.getvalue():
        path.write_bytes(buffer.getvalue())
    return path

def text_bytes(s):
    return (s.strip()+'\n').encode()

def editorial_text(official_url):
    return f'{INVITATION}\n\n{LIMITS}\n\nCredit: {CREDIT}\nOfficial page: {official_url}\nContact: {CONTACT}'

def download(url, label):
    return f'<a class="button ink" href="{E(url, quote=True)}" download>{E(label)} ↓</a>'

def asset_card(name, path, label, product=None):
    with Image.open(source(path)) as im:
        width, height = im.size
    project = f'<p><a href="{E(product,quote=True)}">Official project &amp; release links ↗</a></p>' if product else ''
    return (f'<article class="press-card"><a href="{E(path,quote=True)}"><img src="{E(path,quote=True)}" alt="{E(name,quote=True)}" width="{width}" height="{height}" loading="lazy"></a>'
            f'<div class="press-card-copy"><h3>{E(name)}</h3><p>{E(label)}</p><p class="press-credit">Credit: {CREDIT} · {width} × {height}</p>'
            + download(path,'Download image') + project + '</div></article>')

def rights_section():
    return (f'<section class="press-permission" id="editorial-permission"><p class="eyebrow">OPEN TO EDITORIAL COVERAGE</p>'
            f'<h2>Feel free to feature our work</h2><p>{E(INVITATION)}</p><p>{E(LIMITS)}</p>'
            f'<p><strong>Credit:</strong> {CREDIT}</p></section>')

def contact_section():
    return ('<section class="callout"><h2>Need a specific build, image or interview?</h2>'
            '<p>We welcome editorial inquiries, interviews, reviews and features. For review access, version-specific gameplay captures, '
            'additional artwork or other rights questions, tell us which project and platform you are covering.</p>'
            f'<p><a href="mailto:{CONTACT}?subject=Press%20inquiry">{CONTACT}</a> · <a href="/press/">Published coverage &amp; contact</a></p></section>')

def schema(origin, path, title, description, assets):
    return {'@context':'https://schema.org','@type':'CollectionPage','name':title,'description':description,
            'url':origin+path,'publisher':{'@type':'Organization','name':CREDIT,'url':origin+'/'},
            'mainEntity':{'@type':'ItemList','itemListElement':[
                {'@type':'ListItem','position':i+1,'item':{'@type':'ImageObject','name':name,
                 'contentUrl':origin+url,'description':label,'creditText':CREDIT,
                 'usageInfo':origin+PATH+'#editorial-permission'}}
                for i,(name,url,label) in enumerate(assets)]}}

def build(page, write, origin):
    studio_url = origin + PATH
    facts = ('DRUNK YETI STUDIO | EDITORIAL FACT SHEET\n\n'+BOILERPLATE+'\n\nOfficial site: '+origin+
             '/\nPress: '+origin+'/press/\nPress kit: '+studio_url+
             '\nGames: '+origin+'/games/\nSteam: '+origin+'/steam/\nMicrosoft Store: '+origin+'/windows/\n'
             'Android: '+origin+'/android/\nApple: '+origin+'/apple/\n'
             'Official itch.io: https://drunkyeti.itch.io/\n\n'+editorial_text(studio_url))
    write('press-kit/studio-facts.txt',facts+'\n')
    studio_zip = PATH+'drunk-yeti-studio-brand-kit.zip'
    brand_files = {'studio-facts.txt':text_bytes(facts),'EDITORIAL-USE.txt':text_bytes(editorial_text(studio_url))}
    for name,path,label in BRAND:
        brand_files[source(path).name]=source(path).read_bytes()
    zip_download(studio_zip,brand_files)

    projects_text = ('DRUNK YETI STUDIO | PROJECT IMAGE INDEX\n\n'+editorial_text(studio_url)+'\n\n'
                      + '\n\n'.join(name+'\n'+(origin+link if link.startswith('/') else link)+'\nImage: '+origin+image+'\n'+label
                                      for name,link,image,label in PROJECTS))
    write('press-kit/project-media-index.txt',projects_text+'\n')
    project_links = [
        ('All indie games','/games/'), ('Steam games and DLC','/steam/'),('Microsoft Store','/windows/'),
        ('Google Play','/android/'),('Apple App Store','/apple/'),('itch.io studio catalog','https://drunkyeti.itch.io/'),
        ('Creative tools','/tools/'),('Tabletop & toys','/tabletop/'),('Comics','/comics/'),
        ('Soundtracks','/soundtracks/'),('Retro & emulation','/roms/'),('News & devlogs','/news/')]
    links=''.join(f'<li><a href="{E(url,quote=True)}">{E(label)} ↗</a></li>' for label,url in project_links)
    body = (
      '<div class="press-hero"><div><p class="eyebrow">EDITORIAL MEDIA KIT</p><h2>Tell the story your way.</h2>'
      '<p>Everything you need to identify the studio, find the right game or project, and credit the images you use.</p>'
      f'<p>{download(studio_zip,"Download studio brand kit")}</p><p><a href="/press-kit/studio-facts.txt" download>Download studio facts (TXT)</a> · <a href="/press/">Read published coverage</a></p></div>'
      '<img src="/assets/social-preview-v1.png" alt="Drunk Yeti Studio promotional brand image" width="1200" height="630"></div>'
      + rights_section() +
      f'<section><h2>Studio facts &amp; boilerplate</h2><p>{E(BOILERPLATE)}</p><p><strong>Official name:</strong> Drunk Yeti Studio<br><strong>Website:</strong> <a href="{origin}/">{origin}/</a><br><strong>Press:</strong> <a href="mailto:{CONTACT}">{CONTACT}</a></p></section>'
      '<section><h2>Brand assets</h2><p>Download the original public studio logo and social image individually, or get both in the brand kit above.</p><div class="press-grid">'
      + ''.join(asset_card(*asset) for asset in BRAND) + '</div></section>'
      '<section class="press-highlight"><p class="eyebrow">GAME-SPECIFIC PRESS KIT</p><h2>A Rocket’s Intensity</h2><p>Game facts, official logo, cover artwork, Steam gallery screenshots and release links. Separate from the artist and music electronic press kit.</p>'
      '<p><a class="button ink" href="'+ARI+'">Open A Rocket’s Intensity game press kit →</a></p></section>'
      '<section><h2>Project media</h2><p>Representative images from official product covers and release galleries. Some images show earlier editions or interfaces. For a current build, request a matching capture rather than assuming platform parity.</p>'
      '<p><a href="/press-kit/project-media-index.txt" download>Download project image index and credit notes (TXT)</a></p><div class="press-grid">'
      + ''.join(asset_card(name, image, label, link) for name,link,image,label in PROJECTS) + '</div></section>'
      '<section><h2>Find every release</h2><p>For titles not pictured above, each official project or store page is the source for its name, platform, edition, trailer and available gallery. '
      'Do not treat product cover art as a screenshot; contact the studio when you need a build-specific image.</p><ul class="press-link-grid">'+links+'</ul></section>'
      + contact_section() +
      '<p>Looking for the creator’s photography, animation or music work? <a href="https://3ichael7ambert.com/press/">Michael Lambert’s personal press kit ↗</a>.</p>'
    )
    write('press-kit/index.html',page(PATH,TITLE,DESCRIPTION,body,schema(origin,PATH,TITLE,DESCRIPTION,BRAND+[(n,i,l) for n,_,i,l in PROJECTS]),image='/assets/social-preview-v1.png').replace('studio.css?v=3','studio.css?v=press-kit-1'))

    ari_url = origin+ARI
    ari_facts = ('A ROCKET’S INTENSITY | VIDEO GAME FACT SHEET\n\n'+ARI_BLURB+'\n\n'
                 'Developer/publisher details and current Windows listing: https://store.steampowered.com/app/2376430/\n'
                 'Studio game page: '+origin+'/games/rockets-intensity/\n'
                 'Hosted browser release candidate: https://arocketsintensity.drunkyetistudio.com/\n'
                 'Artist/music electronic press kit (separate): '+ARTIST+'\n\n'
                 'The browser and Steam editions are separate. Features and controls may vary by build. '
                 'The Steam gallery filenames below do not establish the exact running version or physical-controller testing.\n\n'
                 + editorial_text(ari_url)+'\n\nMEDIA\n'+'\n'.join(name+' | '+source(path).name+' | '+label for name,path,label in ARI_MEDIA))
    write('press-kit/a-rockets-intensity/facts.txt',ari_facts+'\n')
    ari_zip = ARI+'a-rockets-intensity-game-kit.zip'
    ari_files={'game-facts.txt':text_bytes(ari_facts),'EDITORIAL-USE.txt':text_bytes(editorial_text(ari_url)),
               'steam-gallery-sources.json':source('/press-kit/media/ari-sources.json').read_bytes()}
    for _,path,_ in ARI_MEDIA:
        ari_files[source(path).name]=source(path).read_bytes()
    zip_download(ari_zip,ari_files)
    ari_body=(
        '<div class="press-hero"><div><p class="eyebrow">VIDEO GAME PRESS KIT</p><h2>Choose your world. Launch your next sortie.</h2>'
        f'<p>{E(ARI_BLURB)}</p><p>{download(ari_zip,"Download game press kit")}</p>'
        '<p><a href="facts.txt" download>Game facts (TXT)</a> · <a href="/games/rockets-intensity/">Official studio game page</a></p></div>'
        '<img src="/assets/covers/a-rockets-intensity.webp" alt="A Rocket’s Intensity game cover artwork" width="315" height="250"></div>'
        '<section><h2>Game release links</h2><ul class="press-link-grid"><li><a href="https://store.steampowered.com/app/2376430/">Windows edition on Steam ↗</a></li>'
        '<li><a href="https://arocketsintensity.drunkyetistudio.com/">Hosted browser release candidate ↗</a></li>'
        '<li><a href="/games/rockets-intensity/">Studio game page and edition information ↗</a></li></ul>'
        '<p>The browser and Steam editions are separate; features and controls can vary between builds.</p></section>'
        + rights_section() + '<section><h2>Download game logo, cover &amp; screenshots</h2><p>Each asset is labeled. The Steam gallery images are from the official game listing, not a newly recorded runtime test.</p><div class="press-grid">'
        + ''.join(asset_card(*asset) for asset in ARI_MEDIA)+'</div><p><a href="/press-kit/media/ari-sources.json">Official Steam gallery image sources (JSON)</a></p></section>'
        + '<section class="callout"><h2>Covering the music rather than the game?</h2><p>The artist and music project has its own electronic press kit: <a href="'+ARTIST+'">A Rocket’s Intensity music EPK ↗</a>. This page is for the video game.</p></section>'
        + contact_section() + '<p><a href="/press-kit/">← All Drunk Yeti Studio press resources</a></p>')
    write('press-kit/a-rockets-intensity/index.html',page(ARI,ARI_TITLE,ARI_DESCRIPTION,ari_body,schema(origin,ARI,ARI_TITLE,ARI_DESCRIPTION,ARI_MEDIA),image='/assets/covers/a-rockets-intensity.webp').replace('studio.css?v=3','studio.css?v=press-kit-1'))
    return [PATH,ARI]
