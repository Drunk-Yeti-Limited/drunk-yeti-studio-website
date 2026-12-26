"""Publish the film watch page and its video sitemap metadata."""
from html import escape

PATH = '/short-films/yeti-lost-and-found/'
TITLE = 'Yeti Lost & Found'
DESCRIPTION = ('Watch the five-minute animated short from Drunk Yeti Studio. '
               'A red mitten at dusk sends Yeti on a snowy delivery run.')
VIDEO_ID = 'rNlUWqIf6dY'
THUMBNAIL = f'https://i.ytimg.com/vi/{VIDEO_ID}/hqdefault.jpg'
EMBED_URL = f'https://www.youtube-nocookie.com/embed/{VIDEO_ID}'
WATCH_URL = f'https://www.youtube.com/watch?v={VIDEO_ID}'
# First publication on the studio site (61c15315), in Denver local time.
UPLOAD_DATE = '2026-12-08T14:24:10-07:00'
DURATION_SECONDS = 300


def build(page, write, origin):
    video = {
        '@context': 'https://schema.org',
        '@type': 'VideoObject',
        'name': TITLE,
        'description': DESCRIPTION,
        'thumbnailUrl': THUMBNAIL,
        'uploadDate': UPLOAD_DATE,
        'duration': 'PT5M',
        'embedUrl': EMBED_URL,
        'url': origin + PATH,
    }
    body = (
        f'<iframe class="film-player" src="{EMBED_URL}" width="960" height="540" '
        f'title="{escape(TITLE)}" allow="encrypted-media; picture-in-picture" allowfullscreen></iframe>'
        f'<p><a href="{WATCH_URL}">Watch on YouTube ↗</a> · <a href="/worlds/">Explore worlds &amp; media →</a></p>'
    )
    write(PATH.strip('/') + '/index.html', page(PATH, TITLE, DESCRIPTION, body, video, image=THUMBNAIL))
    return PATH


def video_sitemap_entry(path, origin):
    if path == PATH:
        fields = {
            'thumbnail_loc': THUMBNAIL,
            'title': TITLE,
            'description': DESCRIPTION,
            'player_loc': EMBED_URL,
            'duration': DURATION_SECONDS,
            'publication_date': UPLOAD_DATE,
        }
    elif path == '/play/rocket-clip/':
        # The MP4, poster and watch page went live together in 17a48245.
        fields = {
            'thumbnail_loc': origin + path + 'gameplay.jpg',
            'title': 'A Rocket’s Intensity gameplay',
            'description': 'Watch 15 seconds of A Rocket’s Intensity gameplay, then play the original browser build.',
            'content_loc': origin + path + 'gameplay.mp4',
            'duration': 15,
            'publication_date': '2026-12-23T03:15:14-07:00',
        }
    else:
        return ''
    return '<video:video>' + ''.join(
        f'<video:{tag}>{escape(str(value))}</video:{tag}>' for tag, value in fields.items()
    ) + '</video:video>'
