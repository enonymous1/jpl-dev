#!/usr/bin/env python3
"""Crawlable project pages: one server-rendered page per live-site repo.

The homepage grids render in the browser from ``static/data/repos.json``
inside hidden tab panels, which is weak for search: the links arrive in
a second rendering pass with generic anchor text, and no page on this
domain is about any single project. These pages fix that without moving
the apps: each eligible repo gets a frozen page at ``/projects/<name>/``
with its description, screenshot, and prominent links to the live site
(wherever it is hosted) and to GitHub, plus a ``/projects/`` index that
links them all. Everything derives from the same snapshot the grids
render, so a snapshot refresh moves the pages with it.

Eligibility mirrors the browser logic exactly: ``filterActiveRepos``
(no forks, no archived, neither this site nor the profile repo) plus
``hasWebsite`` (the homepage field, else the default GitHub Pages URL
when Pages is enabled) from ``static/js/repo-loader.js``. A parity
guard test fails if either side changes alone.

Anti-drift design principle (2026-12-30, Justin's pick): blocking
guards only for things controlled in this repo (curated entries,
JS/Python parity, the committed snapshot schema). External-data
quality problems (a missing thumbnail, an empty description, a dead
live URL) never block a deploy; the automation reports them in one
auto-maintained GitHub issue instead. The old missing-thumbnail
guard froze deploys at least five times in December 2026, which is
what this split exists to prevent.
"""

import json
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

from config.projects import FLAGSHIP_PROJECTS, PROJECT_THUMBNAILS
from config.site import GITHUB_USER

_ROOT = Path(__file__).resolve().parent.parent
_SNAPSHOT = _ROOT / 'static' / 'data' / 'repos.json'
_STATIC = _ROOT / 'static'
_HIDDEN_NAMES = frozenset({'jpl-dev', GITHUB_USER})
# Public alias: the parity guard and the attention report read the
# same hidden set the eligibility rule uses, never a copy of it.
HIDDEN_NAMES = _HIDDEN_NAMES
_LOCAL_TZ = ZoneInfo('America/New_York')

# Renamed repos: old repo name -> new repo name. When a repo with a
# project page is renamed on GitHub, the snapshot picks up the new
# name and the old /projects/<old-name>/ URL would 404, losing
# whatever search engines indexed. Add one entry here in the same
# commit that follows the rename and freeze emits the old URL as a
# redirect page (canonical plus meta refresh to the new page,
# noindex, excluded from the sitemap and the index). The target must
# be a currently eligible repo, the source must not be one, and
# chains or cycles are rejected by validate_redirects(), so a second
# rename means updating the entry to point at the newest name.
PROJECT_REDIRECTS = {}

# Topics too generic to say two projects are related: nearly every
# live site carries github-pages, and half the inventory is python.
_GENERIC_TOPICS = frozenset({'github-pages', 'github-actions', 'python', 'javascript', 'cli'})

# Whole-name display overrides where token-by-token humanizing mangles
# a brand or a run-together name.
_DISPLAY_OVERRIDES = {
    'thatcrazybeeguy': 'That Crazy Bee Guy',
    'whenwhere-biz-main-site': 'When&Where Main Site',
    'whenwhere-biz-coming-soon': 'When&Where Coming Soon',
    'whenwhere-drone-light-shows': 'When&Where Drone Light Shows',
    'ss-space_marine_master_crafted': 'Space Marine Master Crafted Tracker',
    'dry-ice-break-even-calculator': 'Dry Ice Break-Even Calculator',
    'profileforge': 'ProfileForge',
}

# Token display forms: acronyms and brands that title-casing ruins.
_TOKEN_OVERRIDES = {
    'api': 'API',
    'csv': 'CSV',
    'cv': 'CV',
    'exif': 'EXIF',
    'gas': 'GAS',
    'github': 'GitHub',
    'gh': 'GitHub',
    'gmail': 'Gmail',
    'godaddy': 'GoDaddy',
    'gsa': 'GSA',
    'hhihc': 'HHIHC',
    'json': 'JSON',
    'mas': 'MAS',
    'mtg': 'MTG',
    'ngo': 'NGO',
    'openscad': 'OpenSCAD',
    'pdf': 'PDF',
    'poc': 'POC',
    'qr': 'QR',
    'seo': 'SEO',
    'sms': 'SMS',
    'sql': 'SQL',
    'sqlite': 'SQLite',
    'ui': 'UI',
    'vcard': 'vCard',
    'webapp': 'Web App',
    'xml': 'XML',
}


def humanize_name(name):
    """Repo name as a readable title, acronyms and brands intact.

    ``qr-workbench`` becomes "QR Workbench", never "Qr Workbench";
    a token that already carries internal capitals (BitOps) or is all
    caps (OOP) keeps its spelling.
    """
    if name in _DISPLAY_OVERRIDES:
        return _DISPLAY_OVERRIDES[name]
    words = []
    for token in re.split(r'[-_]+', name):
        if not token:
            continue
        lowered = token.lower()
        if lowered in _TOKEN_OVERRIDES:
            words.append(_TOKEN_OVERRIDES[lowered])
        elif token.isupper() or any(ch.isupper() for ch in token[1:]):
            words.append(token)
        else:
            words.append(token[:1].upper() + token[1:])
    return ' '.join(words)


def clean_copy(text):
    """Snapshot copy with em and en dashes swapped for commas.

    Repo descriptions are written for GitHub and some carry em dashes;
    the site copy rule keeps them out, so rendering normalizes them
    instead of editing the snapshot (the bot refresh would undo that).
    """
    text = (text or '').strip()
    text = re.sub(r'\s*[\u2014\u2013]\s*', ', ', text)
    return re.sub(r',\s*,', ',', text)


def truncate_copy(text, limit=155):
    """Meta-description length copy, cut at a word boundary."""
    if len(text) <= limit:
        return text
    cut = text[: limit - 3].rsplit(' ', 1)[0].rstrip(' ,;:.-')
    return cut + '...'


def repo_site_url(repo):
    """The Python form of repoSiteUrl() in static/js/repo-loader.js."""
    homepage = (repo.get('homepage') or '').strip()
    if homepage:
        return homepage
    if repo.get('has_pages'):
        return f'https://{GITHUB_USER}.github.io/{quote(repo["name"])}/'
    return ''


def is_eligible(repo):
    """filterActiveRepos() plus hasWebsite(), as one predicate."""
    return (
        not repo.get('fork')
        and not repo.get('archived')
        and repo['name'] not in _HIDDEN_NAMES
        and bool(repo_site_url(repo))
    )


def convention_thumbnail(name):
    """The auto-synced thumbnail path for a repo, or '' when absent.

    scripts/sync_thumbs.py writes composites for repos carrying the
    standard screenshot pair to static/images/project-thumbs/<name>.png
    even when the repo has no manual PROJECT_THUMBNAILS entry, so a
    new live repo with the pair gets a thumbnail with zero manual
    steps. The mapping remains the override for manual captures.
    """
    relative = f'images/project-thumbs/{name}.png'
    return relative if (_STATIC / relative).is_file() else ''


def thumbnail_for(name):
    """A repo's thumbnail: manual mapping first, convention second."""
    return PROJECT_THUMBNAILS.get(name) or convention_thumbnail(name)


def validate_redirects(redirects, eligible_names):
    """Errors in a rename-redirect map, as a list of strings.

    Curated in this repo, so a bad map is a blocking guard failure,
    not an attention-issue item: every target must be a currently
    eligible repo, no source may still be eligible (its real page
    wins), and chains or cycles are rejected so each old URL hops
    exactly once.
    """
    errors = []
    eligible = set(eligible_names)
    for source, target in sorted(redirects.items()):
        if source in eligible:
            errors.append(f'redirect source {source!r} is still an eligible repo')
        if target not in eligible:
            errors.append(f'redirect target {target!r} (from {source!r}) is not eligible')
        if target in redirects:
            errors.append(f'redirect chain: {source!r} -> {target!r} -> {redirects[target]!r}')
        if source == target:
            errors.append(f'redirect cycle: {source!r} points at itself')
    return errors


@dataclass
class ProjectPage:
    """Everything one /projects/<name>/ page renders, precomputed."""

    name: str
    display_name: str
    description: str
    meta_description: str
    live_url: str
    github_url: str
    language: str
    topics: list = field(default_factory=list)
    thumbnail: str = ''
    flagship_why: str = ''
    stars: int = 0
    license_name: str = ''
    updated_label: str = ''
    updated_iso: str = ''
    pushed_at: str = ''

    @property
    def url_path(self):
        return f'/projects/{self.name}/'


def _updated_labels(pushed_at):
    """(human label in local time, ISO date) for a pushed_at stamp."""
    if not pushed_at:
        return '', ''
    try:
        moment = datetime.strptime(pushed_at, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=UTC)
    except ValueError:
        return '', ''
    local = moment.astimezone(_LOCAL_TZ)
    return f'{local:%B} {local.day}, {local.year}', moment.date().isoformat()


def _page_for(repo):
    display = humanize_name(repo['name'])
    description = clean_copy(repo.get('description'))
    if not description:
        # Honest fallback: name what the page is, invent no features.
        description = (
            f'{display} is a live project by Justin P. Lyons. '
            'Open the live site to use it, or read the source on GitHub.'
        )
    flagship = next((f for f in FLAGSHIP_PROJECTS if f['name'] == repo['name']), None)
    updated_label, updated_iso = _updated_labels(repo.get('pushed_at') or '')
    license_name = ((repo.get('license') or {}).get('name') or '').strip()
    return ProjectPage(
        name=repo['name'],
        display_name=display,
        description=description,
        meta_description=truncate_copy(description),
        live_url=repo_site_url(repo),
        github_url=repo.get('html_url') or f'https://github.com/{GITHUB_USER}/{repo["name"]}',
        language=(repo.get('language') or '').strip(),
        topics=list(repo.get('topics') or []),
        thumbnail=thumbnail_for(repo['name']),
        flagship_why=clean_copy(flagship['why']) if flagship else '',
        stars=repo.get('stargazers_count') or 0,
        license_name='' if license_name == 'Other' else license_name,
        updated_label=updated_label,
        updated_iso=updated_iso,
        pushed_at=repo.get('pushed_at') or '',
    )


def pages_from_repos(repos):
    """Eligible project pages for an in-memory repo list.

    Flagships first, then newest push, matching the grids' curated
    default so the index leads with the same work the homepage leads
    with. Name breaks ties, so the order is deterministic for a given
    snapshot. Pure (no file reads beyond thumbnail existence), so the
    attention report and tests can feed fixture snapshots.
    """
    pages = [_page_for(repo) for repo in repos if is_eligible(repo)]
    flagship_order = {f['name']: i for i, f in enumerate(FLAGSHIP_PROJECTS)}
    pages.sort(
        key=lambda p: (
            flagship_order.get(p.name, len(flagship_order)),
            _descending(p.pushed_at),
            p.name.lower(),
        )
    )
    return pages


@lru_cache(maxsize=1)
def project_pages():
    """Every eligible project page from the committed snapshot."""
    repos = json.loads(_SNAPSHOT.read_text(encoding='utf-8')) if _SNAPSHOT.exists() else []
    return pages_from_repos(repos)


def _descending(iso_stamp):
    """Sort key that puts newer ISO stamps first inside an ascending sort."""
    return tuple(-ord(ch) for ch in iso_stamp)


def project_page(name):
    """One page by repo name, or None when the repo is not eligible."""
    return next((p for p in project_pages() if p.name == name), None)


def related_projects(page, limit=4):
    """Related pages: shared topics first, then same language.

    Generic topics (github-pages and friends) do not count, or every
    page would relate to every other. Deterministic: score, then
    newest push, then name.
    """
    own_topics = {t for t in page.topics if t not in _GENERIC_TOPICS}

    def score(other):
        shared = len(own_topics & {t for t in other.topics if t not in _GENERIC_TOPICS})
        same_language = 1 if page.language and other.language == page.language else 0
        return (shared, same_language)

    candidates = [p for p in project_pages() if p.name != page.name and score(p) != (0, 0)]
    candidates.sort(
        key=lambda p: (tuple(-n for n in score(p)), _descending(p.pushed_at), p.name.lower())
    )
    related = candidates[:limit]
    if len(related) < limit:
        # A page with no topic or language kin (the only OpenSCAD or
        # PowerShell site) still links onward: fill from the flagships
        # in curated order rather than leaving a dead end.
        chosen = {p.name for p in related} | {page.name}
        for flagship in FLAGSHIP_PROJECTS:
            if len(related) >= limit:
                break
            fill = project_page(flagship['name'])
            if fill is not None and fill.name not in chosen:
                related.append(fill)
                chosen.add(fill.name)
    return related
