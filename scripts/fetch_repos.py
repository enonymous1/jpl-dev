#!/usr/bin/env python3
"""
Fetch public GitHub repository metadata and cache it to static/data/repos.json.

Run this script to refresh the cached repo data used by the Featured Projects
widget.  In CI (deploy.yml) this runs automatically before scripts/freeze.py so the
frozen site always ships up-to-date data.  Run it locally whenever you want to
pull fresh data into your dev environment:

    python scripts/fetch_repos.py

The JS in index.html loads from /static/data/repos.json first and falls back
to the live GitHub API if the file is absent or empty — so local dev still
works without running this script first.

Resilience notes: the API is paginated (100 per page), forks and archived
repos are filtered out (the homepage already hides the profile and jpl-dev
repos itself, so those are kept in the file), and on an API failure the
previously cached file is kept instead of failing the whole build, unless
there is no usable cache, in which case the build fails loudly. Fresh
data is schema-validated before writing (validate_snapshot): invalid
fresh data takes the same cache-fallback path, with a loud warning,
rather than publishing a snapshot the site would render wrong.

Every run also writes static/data/repos-meta.json, a sidecar recording
when the snapshot was fetched (UTC), whether it came from the API or
the cache fallback, and the repo count. The health workflow reads it
to alert on a stale snapshot; repos.json itself and the JS that loads
it are unchanged. A cache fallback preserves the previous fetched_at
so the staleness clock keeps running instead of resetting.

Payload notes: the API returns ~80 keys per repo, but the homepage and
retro grid read about 16 of them. The snapshot is slimmed to those fields
before writing (see REPO_FIELDS), which cuts the file by roughly two
thirds — it ships to every visitor on every page load, so the keys nobody
reads should not travel with it.
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime

# The scripts live in scripts/, one level below the repo root; the
# config package (and the repos.json this writes) live at the root, so
# that is what BASE_DIR points at (this file used to live at the root).
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from config.site import GITHUB_USER  # noqa: E402

PER_PAGE = 100
MAX_PAGES = 10
OUTPUT_PATH = os.path.join(BASE_DIR, 'static', 'data', 'repos.json')
META_PATH = os.path.join(BASE_DIR, 'static', 'data', 'repos-meta.json')

API_BASE = f'https://api.github.com/users/{GITHUB_USER}/repos'

# The only repo fields the site reads (homepage cards + preview modal +
# retro Top 8). Everything else the API returns (every *_url, owner,
# node_id, visibility, ...) is dropped by _slim before writing.
REPO_FIELDS = {
    'name',
    'full_name',
    'description',
    'language',
    'topics',
    'stargazers_count',
    'forks_count',
    'html_url',
    'homepage',
    'has_pages',
    'default_branch',
    'created_at',
    'pushed_at',
    'size',
    'open_issues_count',
    'fork',
    'archived',
}


def _headers():
    headers = {
        'User-Agent': 'jpl-dev-build/1.0',
        'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28',
    }
    # Use GITHUB_TOKEN if available (e.g. in CI) to raise rate limit from 60→5000/hr
    token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GITHUB_TOKEN_READ')
    if token:
        headers['Authorization'] = f'Bearer {token}'
    return headers


def parse_next_link(link_header):
    """Return the URL for rel="next" in a GitHub Link header, or None."""
    if not link_header:
        return None
    for part in link_header.split(','):
        part = part.strip()
        if 'rel="next"' in part:
            url = part.split(';')[0].strip()
            if url.startswith('<') and url.endswith('>'):
                return url[1:-1]
    return None


def filter_repos(repos):
    """Drop forks and archived repos; keep everything else in API order."""
    return [r for r in repos if not r.get('fork') and not r.get('archived')]


def _slim(repo):
    """Reduce one API repo payload to the fields the site reads.

    The license is flattened to its name: the modal renders
    ``repo.license.name`` and nothing else from the license object.
    A schemeless homepage (GitHub accepts ``example.dev``) gains an
    https scheme: rendered as-is it would be a relative link, and
    schema validation requires https. An explicit http homepage is
    left alone for validation to reject loudly, since silently
    upgrading it could point at a site that does not serve https.
    """
    slim = {key: repo.get(key) for key in REPO_FIELDS}
    homepage = (slim.get('homepage') or '').strip()
    if homepage and '://' not in homepage:
        slim['homepage'] = 'https://' + homepage.lstrip('/')
    license_ = repo.get('license') or {}
    slim['license'] = {'name': license_.get('name')} if license_.get('name') else None
    return slim


def fetch_repos():
    """Fetch all public repos for GITHUB_USER, following pagination.

    Returns the filtered list (forks and archived repos dropped, API
    order preserved). Raises RuntimeError on any HTTP or network
    failure — callers decide whether to fall back to cache; this
    function never silently returns partial data, because a truncated
    snapshot would publish as if it were the whole inventory.
    """
    url = f'{API_BASE}?sort=updated&per_page={PER_PAGE}&type=public'
    all_repos = []
    for _ in range(MAX_PAGES):
        req = urllib.request.Request(url, headers=_headers())
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode())
                next_url = parse_next_link(resp.headers.get('Link'))
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f'GitHub API returned HTTP {exc.code}: {exc.reason}') from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f'Could not reach GitHub API: {exc.reason}') from exc
        if not isinstance(data, list):
            raise RuntimeError(f'GitHub API returned unexpected payload: {data!r}'[:200])
        all_repos.extend(data)
        if not next_url:
            break
        url = next_url
    return filter_repos(all_repos)


def _cached_repos():
    """Previously cached repos, or None if the cache is missing/unusable."""
    try:
        with open(OUTPUT_PATH, encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    return data if isinstance(data, list) and data else None


# Field types the site relies on. Strings may be None where GitHub
# returns null (description, language, homepage); counts and flags
# must be real ints and bools, because the grids sort and filter on
# them and a string would render as a plausible-looking wrong value.
_STRING_OR_NONE = {
    'full_name',
    'description',
    'language',
    'html_url',
    'homepage',
    'default_branch',
    'created_at',
    'pushed_at',
}
_INT_FIELDS = {'stargazers_count', 'forks_count', 'size', 'open_issues_count'}
_BOOL_FIELDS = {'has_pages', 'fork', 'archived'}
_HIDDEN_NAMES = {'jpl-dev', GITHUB_USER}


def _is_https_url(value):
    parsed = urllib.parse.urlparse(value)
    return parsed.scheme == 'https' and bool(parsed.netloc)


def _live_url(repo):
    """The eligibility live URL, mirroring config/project_pages.py."""
    homepage = (repo.get('homepage') or '').strip()
    if homepage:
        return homepage
    if repo.get('has_pages'):
        return f'https://{GITHUB_USER}.github.io/{repo["name"]}/'
    return ''


def validate_snapshot(repos):
    """Schema errors in a slimmed snapshot, as a list of strings.

    The committed snapshot is a blocking guard (it is controlled in
    this repo once written), so fresh data that fails here never
    replaces the cache: unique names, every field present with a
    sane type, homepage empty or a valid https URL, and no two
    eligible repos claiming the same live URL (their project pages
    would point at one site and read as duplicates).
    """
    errors = []
    if not isinstance(repos, list) or not repos:
        return ['snapshot is not a non-empty list']
    seen_names = {}
    live_urls = {}
    for index, repo in enumerate(repos):
        if not isinstance(repo, dict):
            errors.append(f'repo #{index} is not an object')
            continue
        name = repo.get('name')
        label = name if isinstance(name, str) and name else f'repo #{index}'
        missing = sorted((REPO_FIELDS | {'license'}) - set(repo))
        if missing:
            errors.append(f'{label}: missing fields {", ".join(missing)}')
        if not isinstance(name, str) or not name.strip():
            errors.append(f'{label}: name is not a non-empty string')
            continue
        lowered = name.lower()
        if lowered in seen_names:
            errors.append(f'duplicate repo name {name!r} (also {seen_names[lowered]!r})')
        seen_names[lowered] = name
        for field in sorted(_STRING_OR_NONE):
            value = repo.get(field)
            if value is not None and not isinstance(value, str):
                errors.append(f'{name}: {field} is not a string or null')
        for field in sorted(_INT_FIELDS):
            value = repo.get(field)
            if not isinstance(value, int) or isinstance(value, bool):
                errors.append(f'{name}: {field} is not an integer')
        for field in sorted(_BOOL_FIELDS):
            if not isinstance(repo.get(field), bool):
                errors.append(f'{name}: {field} is not a boolean')
        topics = repo.get('topics')
        if not isinstance(topics, list) or not all(isinstance(t, str) for t in topics):
            errors.append(f'{name}: topics is not a list of strings')
        license_ = repo.get('license')
        if license_ is not None and not (
            isinstance(license_, dict) and isinstance(license_.get('name'), str)
        ):
            errors.append(f'{name}: license is not null or an object with a name')
        homepage = (repo.get('homepage') or '').strip()
        if homepage and not _is_https_url(homepage):
            errors.append(f'{name}: homepage is not a valid https URL: {homepage!r}')
        html_url = repo.get('html_url')
        if html_url and not _is_https_url(html_url):
            errors.append(f'{name}: html_url is not a valid https URL: {html_url!r}')
        eligible = not repo.get('fork') and not repo.get('archived') and name not in _HIDDEN_NAMES
        live = _live_url(repo) if eligible else ''
        if live:
            if live in live_urls:
                errors.append(
                    f'duplicate live URL {live} claimed by {live_urls[live]!r} and {name!r}'
                )
            live_urls[live] = name
    return errors


def _read_meta():
    try:
        with open(META_PATH, encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def write_meta(source, repo_count, fallback_reason=None):
    """Record fetch provenance in the repos-meta.json sidecar.

    ``source`` is ``api`` for a fresh validated fetch or
    ``cache-fallback`` when the cached snapshot was kept. A fallback
    preserves the previous fetched_at (or null when there is none)
    so the health workflow's staleness clock measures the age of
    the data, not the age of the last attempt.
    """
    previous = _read_meta()
    if source == 'api':
        fetched_at = datetime.now(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
    else:
        fetched_at = previous.get('fetched_at')
    meta = {
        'fetched_at': fetched_at,
        'source': source,
        'repo_count': repo_count,
    }
    if fallback_reason:
        meta['fallback_reason'] = fallback_reason
    os.makedirs(os.path.dirname(META_PATH), exist_ok=True)
    with open(META_PATH, 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2)
        f.write('\n')
    return meta


def main():
    print(f'Fetching repos for {GITHUB_USER}...')
    try:
        repos = [_slim(repo) for repo in fetch_repos()]
        errors = validate_snapshot(repos)
        if errors:
            raise RuntimeError('fresh snapshot failed schema validation: ' + '; '.join(errors[:10]))
    except RuntimeError as exc:
        cached = _cached_repos()
        if cached is not None:
            print(
                f'WARNING: {exc}; keeping cached {OUTPUT_PATH} ({len(cached)} repos)',
                file=sys.stderr,
            )
            write_meta('cache-fallback', len(cached), fallback_reason=str(exc))
            return 0
        print(f'ERROR: {exc}; no usable cache at {OUTPUT_PATH}', file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(repos, f, indent=2, ensure_ascii=False)
    write_meta('api', len(repos))

    print(f'Wrote {len(repos)} repos to {os.path.relpath(OUTPUT_PATH)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
