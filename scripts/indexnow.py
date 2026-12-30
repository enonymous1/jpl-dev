#!/usr/bin/env python3
"""Ping IndexNow with the live sitemap after a successful deploy.

IndexNow (https://www.indexnow.org) lets a site tell participating
search engines (Bing, Yandex, and others; Google does not use it
and refetches the sitemap via robots.txt on its own) that URLs
changed, instead of waiting for the next crawl. Ownership is
proven by the key file the frozen site serves at /<key>.txt
(config/site.py INDEXNOW_KEY, public by design).

Run by the deploy workflow's indexnow job after the Pages deploy
succeeds. It reads the LIVE sitemap, so it submits exactly what
is deployed, never what a local build hoped to deploy.

Failure is a warning, never a failed deploy: every error path
prints and exits 0. A missed ping costs a slower recrawl, nothing
more. Stdlib only.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.site import INDEXNOW_KEY, SITE_URL  # noqa: E402

ENDPOINT = 'https://api.indexnow.org/indexnow'
SITEMAP_NS = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
# IndexNow accepts up to 10,000 URLs per submission; the sitemap
# is two orders of magnitude under that, but cap anyway so a
# runaway sitemap can never produce an invalid payload.
MAX_URLS = 10000


def parse_sitemap(xml_bytes):
    """Every <loc> URL in a sitemap, in document order."""
    root = ET.fromstring(xml_bytes)
    return [loc.text.strip() for loc in root.findall('.//sm:loc', SITEMAP_NS) if loc.text]


def build_payload(urls, key=INDEXNOW_KEY, site_url=SITE_URL):
    """The IndexNow submission body for a URL list."""
    host = urllib.parse.urlparse(site_url).netloc
    return {
        'host': host,
        'key': key,
        'keyLocation': f'{site_url}/{key}.txt',
        'urlList': list(urls)[:MAX_URLS],
    }


def ping(urls, opener=urllib.request.urlopen):
    """Submit URLs to IndexNow; returns the HTTP status."""
    payload = build_payload(urls)
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json; charset=utf-8'},
        method='POST',
    )
    with opener(req, timeout=30) as resp:
        return resp.status


def main(argv=None, opener=urllib.request.urlopen):
    sitemap_url = f'{SITE_URL}/sitemap.xml'
    try:
        with opener(sitemap_url, timeout=30) as resp:
            urls = parse_sitemap(resp.read())
        if not urls:
            print(f'WARNING: {sitemap_url} carried no URLs; skipping IndexNow ping')
            return 0
        status = ping(urls, opener=opener)
        print(f'IndexNow: submitted {len(urls)} URLs from {sitemap_url}, HTTP {status}')
    except (urllib.error.URLError, TimeoutError, OSError, ET.ParseError) as exc:
        # Warning only by design: the deploy already succeeded and
        # a missed ping must never turn it red.
        print(f'WARNING: IndexNow ping failed ({exc}); deploy stands, recrawl will catch up')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
