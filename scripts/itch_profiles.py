"""Trusted public catalogs, in display order. Paths alone are not unique."""
from urllib.parse import urlsplit

PRIMARY = 'drunkyeti.itch.io'
STUDIO = 'drunkyetistudio.itch.io'
HOSTS = (PRIMARY, STUDIO)
PROFILES = tuple(f'https://{host}/' for host in HOSTS)


def catalog_key(url):
    parts = urlsplit(url)
    slug = parts.path.rstrip('/').rsplit('/', 1)[-1]
    return f'studio--{slug}' if parts.hostname == STUDIO else slug
