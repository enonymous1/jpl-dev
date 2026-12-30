"""Guard tests for the crawlable project pages (/projects/<name>/).

The eligibility rule is recomputed here from the raw snapshot, in the
browser's terms, so a drift between config/project_pages.py and
static/js/repo-loader.js fails instead of silently dropping or adding
pages. Every page is fetched and checked for the SEO plumbing, the
external-link rule, and the no-em-dash copy rule.
"""

import html as html_lib
import json
import re
from pathlib import Path

import pytest

from app import create_app
from config.project_pages import (
    _page_for,
    clean_copy,
    humanize_name,
    project_pages,
    related_projects,
    truncate_copy,
)

ROOT = Path(__file__).resolve().parent.parent
EM_DASH = '\u2014'
EN_DASH = '\u2013'


@pytest.fixture(scope='module')
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def _snapshot():
    return json.loads((ROOT / 'static' / 'data' / 'repos.json').read_text(encoding='utf-8'))


def _expected_eligible():
    """filterActiveRepos() plus hasWebsite(), recomputed from scratch."""
    names = []
    for repo in _snapshot():
        site = (repo.get('homepage') or '').strip() or (
            f'https://enonymous1.github.io/{repo["name"]}/' if repo.get('has_pages') else ''
        )
        if (
            site
            and not repo.get('fork')
            and not repo.get('archived')
            and repo['name'] not in ('jpl-dev', 'enonymous1')
        ):
            names.append(repo['name'])
    return names


def test_eligible_pages_match_the_browser_rule():
    expected = _expected_eligible()
    assert expected, 'snapshot should carry live-site repos'
    assert sorted(p.name for p in project_pages()) == sorted(expected)
    # This site and the profile repo point at justinlyons.dev and never
    # get a project page about themselves.
    assert 'jpl-dev' not in expected
    assert 'enonymous1' not in expected


def test_every_project_page_renders_with_seo_plumbing(client):
    titles = set()
    descriptions = set()
    for page in project_pages():
        resp = client.get(page.url_path)
        assert resp.status_code == 200, page.url_path
        html = resp.data.decode('utf-8')
        title = re.search(r'<title>([^<]+)</title>', html).group(1)
        assert html_lib.escape(page.display_name) in title, page.name
        assert title not in titles, f'duplicate title: {title}'
        titles.add(title)
        meta = re.search(r'<meta name="description" content="([^"]+)"', html).group(1)
        assert meta not in descriptions, f'duplicate meta description: {page.name}'
        descriptions.add(meta)
        canonical = f'https://justinlyons.dev{page.url_path}'
        assert f'<link rel="canonical" href="{canonical}">' in html, page.name
        assert f'<meta property="og:url" content="{canonical}">' in html, page.name
        assert '<meta property="og:image" content="https://justinlyons.dev/static/' in html
        assert '<meta name="twitter:card" content="summary_large_image">' in html
        # The live-site and GitHub links are in the initial HTML: no
        # JavaScript runs for a crawler to find them.
        assert f'href="{page.live_url}"' in html, page.name
        assert f'href="{page.github_url}"' in html, page.name
        assert f'Open {html_lib.escape(page.display_name)} live site' in html, page.name
        assert f'View {html_lib.escape(page.display_name)} on GitHub' in html, page.name
        assert '<a href="/projects/">' in html or 'href="/projects/"' in html
        # Copy rule: no em or en dashes anywhere on the rendered page,
        # including snapshot descriptions that carry them on GitHub.
        assert EM_DASH not in html, page.name
        assert EN_DASH not in html, page.name
        # Structured data parses and names the app, its source, author.
        ld = json.loads(
            re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL).group(
                1
            )
        )
        assert 'SoftwareApplication' in ld['@type'], page.name
        assert ld['url'] == page.live_url, page.name
        assert ld['codeRepository'] == page.github_url, page.name
        assert ld['author']['name'] == 'Justin P. Lyons', page.name
        assert ld['mainEntityOfPage'] == canonical, page.name


def test_project_page_external_links_open_in_new_tab(client):
    for page in project_pages():
        html = client.get(page.url_path).data.decode('utf-8')
        for anchor in re.findall(r'<a [^>]*href="https?://[^>]*>', html):
            assert 'target="_blank"' in anchor, (page.name, anchor)
            assert 'rel="noopener noreferrer"' in anchor, (page.name, anchor)
    index = client.get('/projects/').data.decode('utf-8')
    for anchor in re.findall(r'<a [^>]*href="https?://[^>]*>', index):
        assert 'target="_blank"' in anchor, anchor
        assert 'rel="noopener noreferrer"' in anchor, anchor


def test_index_lists_every_eligible_project(client):
    resp = client.get('/projects/')
    assert resp.status_code == 200
    html = resp.data.decode('utf-8')
    assert EM_DASH not in html
    assert '<link rel="canonical" href="https://justinlyons.dev/projects/">' in html
    for page in project_pages():
        # Descriptive anchor text: the project name, not "Live site".
        assert f'href="{page.url_path}">{html_lib.escape(page.display_name)}</a>' in html, page.name
        assert f'href="{page.live_url}"' in html, page.name
    ld = json.loads(
        re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL).group(1)
    )
    assert ld['@type'] == 'ItemList'
    assert ld['numberOfItems'] == len(project_pages())
    assert len(ld['itemListElement']) == len(project_pages())


def test_homepage_links_the_projects_index(client):
    home = client.get('/').data.decode('utf-8')
    assert '<a href="/projects/">Live projects</a>' in home
    assert 'href="/projects/">live projects index</a>' in home


def test_ineligible_and_unknown_projects_404(client):
    eligible = set(_expected_eligible())
    ineligible = [r['name'] for r in _snapshot() if r['name'] not in eligible]
    assert ineligible
    for name in ineligible[:5] + ['jpl-dev', 'enonymous1', 'no-such-project']:
        assert client.get(f'/projects/{name}/').status_code == 404, name


def test_related_projects_are_deterministic_and_never_self():
    for page in project_pages():
        related = related_projects(page)
        assert related, page.name
        assert len(related) <= 4
        assert page.name not in [r.name for r in related]
        assert [r.name for r in related] == [r.name for r in related_projects(page)]


def test_flagship_why_is_reused_not_duplicated(client):
    html = client.get('/projects/gmail-forensic-toolkit/').data.decode('utf-8')
    assert 'Local-first email archive and forensic viewer' in html


def test_humanize_name_keeps_acronyms_and_brands():
    assert humanize_name('qr-workbench') == 'QR Workbench'
    assert humanize_name('gmail-forensic-toolkit') == 'Gmail Forensic Toolkit'
    assert humanize_name('openscad-toolkit') == 'OpenSCAD Toolkit'
    assert humanize_name('seo-site-auditor') == 'SEO Site Auditor'
    assert humanize_name('exif-scrub') == 'EXIF Scrub'
    assert humanize_name('thatcrazybeeguy') == 'That Crazy Bee Guy'
    assert humanize_name('BitOps') == 'BitOps'


def test_clean_copy_and_truncate():
    assert clean_copy(f'Fast {EM_DASH} and private') == 'Fast, and private'
    assert clean_copy(f'One {EN_DASH} two') == 'One, two'
    assert clean_copy('') == ''
    long = 'word ' * 60
    cut = truncate_copy(long.strip())
    assert len(cut) <= 155
    assert cut.endswith('...')
    assert truncate_copy('short') == 'short'


def test_sparse_repo_gets_honest_fallback_copy():
    page = _page_for(
        {
            'name': 'sparse-tool',
            'description': None,
            'homepage': 'https://enonymous1.github.io/sparse-tool/',
            'has_pages': True,
            'html_url': 'https://github.com/enonymous1/sparse-tool',
            'language': None,
            'topics': [],
            'pushed_at': '',
            'stargazers_count': 0,
            'license': None,
        }
    )
    assert page.display_name == 'Sparse Tool'
    assert 'live project by Justin P. Lyons' in page.description
    assert page.thumbnail == ''
    assert page.license_name == ''
    assert page.updated_label == ''
