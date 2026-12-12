"""Check every link in the Interesting Links post; suggest Wayback snapshots for dead ones.

Usage: python scripts/check_links.py [post-path]

Prints one line per problem link (dead, redirected, or unreachable) with the
closest Wayback Machine snapshot when one exists, then a summary. Exits 1 when
any link is dead or unreachable, 0 when all respond. Never edits the post.
Honors HTTPS_PROXY/HTTP_PROXY and SSL_CERT_FILE from the environment.
"""

import concurrent.futures
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_POST = Path(__file__).parent.parent / 'content/posts/2026-10-28-interesting-links.md'
LINK_RE = re.compile(r'\[([^\]]+)\]\((https?://[^)\s]+)\)')
USER_AGENT = 'Mozilla/5.0 (compatible; jpl-dev link checker)'
TIMEOUT = 10


def _opener() -> urllib.request.OpenerDirector:
    handlers: list = []
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    if proxy:
        handlers.append(urllib.request.ProxyHandler({'http': proxy, 'https': proxy}))
    ca = os.environ.get('SSL_CERT_FILE')
    context = ssl.create_default_context(cafile=ca) if ca else ssl.create_default_context()
    handlers.append(urllib.request.HTTPSHandler(context=context))
    return urllib.request.build_opener(*handlers)


def check_curl(url: str) -> tuple[str, str] | None:
    """GET via curl (handles proxy auth; HEAD is unreliable through some
    proxies); None when curl is unavailable."""
    if not shutil.which('curl'):
        return None
    args = [
        'curl',
        '-s',
        '-o',
        '/dev/null',
        '-m',
        str(TIMEOUT),
        '-A',
        USER_AGENT,
        '-w',
        '%{http_code} %{url_effective}',
        url,
    ]
    result = subprocess.run(args, capture_output=True, text=True)
    code, _, final = result.stdout.partition(' ')
    if not code.isdigit() or code == '000':
        return 'unreachable', result.stderr.strip()[:120] or 'curl failed'
    status = int(code)
    if status in (401, 403, 429):
        return 'ok', f'{status} (bot protection; assumed live)'
    if status >= 400:
        return 'dead', str(status)
    if final.rstrip('/') != url.rstrip('/'):
        return 'redirect', f'{status} -> {final}'
    return 'ok', str(status)


def check(opener: urllib.request.OpenerDirector, url: str) -> tuple[str, str]:
    """Return (status, detail): ok, redirect, dead, or unreachable."""
    via_curl = check_curl(url)
    if via_curl is not None:
        return via_curl
    for method in ('HEAD', 'GET'):
        request = urllib.request.Request(url, method=method, headers={'User-Agent': USER_AGENT})
        try:
            with opener.open(request, timeout=TIMEOUT) as response:
                final = response.geturl()
                if final.rstrip('/') != url.rstrip('/'):
                    return 'redirect', f'{response.status} -> {final}'
                return 'ok', str(response.status)
        except urllib.error.HTTPError as error:
            if error.code in (403, 405, 429) and method == 'HEAD':
                continue  # some servers refuse HEAD; retry as GET
            if error.code in (401, 403, 429):
                return 'ok', f'{error.code} (bot protection; assumed live)'
            return 'dead', str(error.code)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
            if method == 'HEAD':
                continue
            return 'unreachable', str(getattr(error, 'reason', error))
    return 'unreachable', 'no response'


def wayback(opener: urllib.request.OpenerDirector, url: str) -> str | None:
    api = 'https://archive.org/wayback/available?url=' + urllib.parse.quote(url, safe='')
    request = urllib.request.Request(api, headers={'User-Agent': USER_AGENT})
    try:
        with opener.open(request, timeout=TIMEOUT) as response:
            data = json.load(response)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None
    snapshot = data.get('archived_snapshots', {}).get('closest', {})
    return snapshot.get('url') if snapshot.get('available') else None


def main(argv: list[str]) -> int:
    post = Path(argv[1]) if len(argv) > 1 else DEFAULT_POST
    links = LINK_RE.findall(post.read_text(encoding='utf-8'))
    opener = _opener()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda link: (link, check(opener, link[1])), links))
    problems = 0
    for (title, url), (status, detail) in results:
        if status == 'ok':
            continue
        problems += 1
        print(f'{status.upper():11} {title} <{url}> [{detail}]')
        if status in ('dead', 'unreachable'):
            snapshot = wayback(opener, url)
            print(f'            wayback: {snapshot or "no snapshot"}')
    ok = len(results) - problems
    print(f'\n{ok}/{len(results)} links ok, {problems} problem(s) in {post.name}')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
