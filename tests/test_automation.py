"""Guard tests for the anti-drift automation (A+B+C, 2026-12-30).

Blocking guards cover only what this repo controls: JS/Python
eligibility parity, curated entries pointing at real repos, the
rename-redirect map, and the workflow files themselves. External
data quality (missing thumbnails, dead live URLs, stale snapshot)
is tested here as reporting behavior: findings land in the
attention issue sections and never raise, block, or fail a deploy.
"""

import json
import re
import urllib.error
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

import app as app_module
from app import create_app
from config.project_pages import (
    _DISPLAY_OVERRIDES,
    HIDDEN_NAMES,
    _page_for,
    is_eligible,
    pages_from_repos,
    repo_site_url,
    validate_redirects,
)
from config.projects import FLAGSHIP_PROJECTS, PROJECT_THUMBNAILS, WIDE_THUMBNAILS

ROOT = Path(__file__).resolve().parent.parent


def _snapshot():
    return json.loads((ROOT / 'static' / 'data' / 'repos.json').read_text(encoding='utf-8'))


def _repo(name='demo-tool', **overrides):
    repo = {
        'name': name,
        'full_name': f'enonymous1/{name}',
        'description': 'A demo tool with a description long enough to be a lede.',
        'language': 'Python',
        'topics': ['demo'],
        'stargazers_count': 0,
        'forks_count': 0,
        'html_url': f'https://github.com/enonymous1/{name}',
        'homepage': f'https://enonymous1.github.io/{name}/',
        'has_pages': True,
        'default_branch': 'main',
        'created_at': '2026-01-01T00:00:00Z',
        'pushed_at': '2026-12-01T00:00:00Z',
        'size': 10,
        'open_issues_count': 0,
        'fork': False,
        'archived': False,
        'license': None,
    }
    repo.update(overrides)
    return repo


# ---------------------------------------------------------------- A1 parity


def test_js_python_eligibility_parity():
    loader = (ROOT / 'static' / 'js' / 'repo-loader.js').read_text(encoding='utf-8')
    projects = (ROOT / 'static' / 'js' / 'projects.js').read_text(encoding='utf-8')

    # The JS rule, pinned as source text: change either side alone
    # and this fails until the other side (and this test) follows.
    assert "return new Set(['jpl-dev', githubUser]);" in loader
    assert 'return (repos || []).filter(r => !r.fork && !r.archived && !hidden.has(r.name));' in (
        loader
    )
    assert "const homepage = (repo.homepage || '').trim();" in loader
    assert 'if (homepage) return homepage;' in loader
    assert 'https://${githubUser}.github.io/${encodeURIComponent(repo.name)}/' in loader
    assert "return repoSiteUrl(repo, githubUser) !== '';" in loader
    # Card Details link uses the same predicate inline.
    assert 'const hasProjectPage = siteUrl && !repo.fork && !repo.archived' in projects
    assert "&& repo.name !== 'jpl-dev' && repo.name !== githubUser;" in projects

    # The Python rule, behaviorally, on the same case table the JS
    # tests use (tests/js/test_modules.test.js).
    assert HIDDEN_NAMES == frozenset({'jpl-dev', 'enonymous1'})
    assert repo_site_url(_repo(homepage='https://example.dev/')) == 'https://example.dev/'
    assert repo_site_url(_repo(homepage='')) == 'https://enonymous1.github.io/demo-tool/'
    assert repo_site_url(_repo(homepage='   ', has_pages=False)) == ''
    assert is_eligible(_repo())
    assert is_eligible(_repo(homepage=''))
    assert not is_eligible(_repo(homepage='', has_pages=False))
    assert not is_eligible(_repo(fork=True))
    assert not is_eligible(_repo(archived=True))
    assert not is_eligible(_repo(name='jpl-dev'))
    assert not is_eligible(_repo(name='enonymous1'))


# ------------------------------------------------------- A2 curated entries


def test_curated_entries_point_at_real_repos():
    names = {repo['name'] for repo in _snapshot()}
    # Existence in the snapshot, not eligibility: kalshi-recorder is
    # a flagship without a live site, and several thumbnail entries
    # serve Projects-tab cards for repos with no page. Both are
    # intentional; a name missing from the snapshot is drift.
    for flagship in FLAGSHIP_PROJECTS:
        assert flagship['name'] in names, flagship['name']
    assert set(PROJECT_THUMBNAILS) <= names
    assert set(WIDE_THUMBNAILS) <= set(PROJECT_THUMBNAILS)
    assert set(_DISPLAY_OVERRIDES) <= names
    for repo, path in PROJECT_THUMBNAILS.items():
        assert (ROOT / 'static' / path).is_file(), (repo, path)
    # Every convention thumbnail file belongs to a snapshot repo or
    # a mapping entry; an orphan file is a rename that left litter.
    thumbs_dir = ROOT / 'static' / 'images' / 'project-thumbs'
    mapped_files = {Path(path).name for path in PROJECT_THUMBNAILS.values()}
    for thumb in thumbs_dir.iterdir():
        assert thumb.name in mapped_files or thumb.stem in names, thumb.name


# ------------------------------------------------------------- A5 redirects


def test_redirect_map_validation():
    eligible = {'new-name', 'other-tool'}
    assert validate_redirects({}, eligible) == []
    assert validate_redirects({'old-name': 'new-name'}, eligible) == []
    assert validate_redirects({'new-name': 'other-tool'}, eligible), 'source still eligible'
    assert validate_redirects({'old-name': 'gone'}, eligible), 'target not eligible'
    assert validate_redirects({'a': 'b', 'b': 'new-name'}, eligible), 'chain'
    assert validate_redirects({'a': 'a'}, eligible), 'cycle'


def test_redirect_route_renders_hop(monkeypatch):
    target = pages_from_repos([_repo(name='new-name')])[0]
    # create_app validates the real (empty) map; the fixture map is
    # injected after creation, so build the app first.
    app = create_app()
    monkeypatch.setattr(app_module, 'PROJECT_REDIRECTS', {'old-name': 'new-name'})
    monkeypatch.setattr(
        app_module,
        'lookup_project_page',
        lambda name: target if name == 'new-name' else None,
    )
    app.config['TESTING'] = True
    with app.test_client() as client:
        resp = client.get('/projects/old-name/')
    assert resp.status_code == 200
    html = resp.data.decode('utf-8')
    assert '<link rel="canonical" href="https://justinlyons.dev/projects/new-name/">' in html
    assert '<meta name="robots" content="noindex">' in html
    assert 'content="0; url=/projects/new-name/"' in html
    assert '<a href="/projects/new-name/">New Name</a>' in html


def test_bad_redirect_map_fails_app_creation(monkeypatch):
    monkeypatch.setattr(app_module, 'PROJECT_REDIRECTS', {'old-name': 'no-such-repo'})
    with pytest.raises(RuntimeError, match='Invalid PROJECT_REDIRECTS'):
        create_app()


# ---------------------------------------------------- B6 graceful rendering


def test_page_without_thumbnail_renders_gracefully(monkeypatch):
    sparse = _page_for(_repo(name='sparse-tool'))
    assert sparse.thumbnail == ''
    monkeypatch.setattr(
        app_module,
        'lookup_project_page',
        lambda name: sparse if name == 'sparse-tool' else None,
    )
    monkeypatch.setattr(app_module, 'related_projects', lambda page: [])
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        resp = client.get('/projects/sparse-tool/')
    assert resp.status_code == 200
    html = resp.data.decode('utf-8')
    assert 'project-shot' not in html
    # og:image falls back to the site card, never a broken path.
    assert (
        '<meta property="og:image" content="https://justinlyons.dev/static/images/og-card.png">'
        in html
    )
    assert 'Open Sparse Tool live site' in html


def test_new_repo_without_thumbnail_deploys_and_is_reported():
    """Simulated drift: a fresh live repo, no thumbnail, no topics."""
    from project_attention import collect_findings, render_markdown

    repos = _snapshot() + [_repo(name='brand-new-tool', description='', topics=[], language=None)]
    pages = pages_from_repos(repos)
    assert 'brand-new-tool' in {page.name for page in pages}
    findings = collect_findings(repos)
    kinds = {f['kind'] for f in findings if f['repo'] == 'brand-new-tool'}
    assert {'missing-thumbnail', 'empty-description', 'missing-topics', 'missing-language'} <= (
        kinds
    )
    assert 'brand-new-tool' in render_markdown(findings)


# --------------------------------------------------------- B7 attention report


def test_attention_report_each_finding_kind():
    from project_attention import collect_findings, render_markdown

    repos = [
        _repo(name='no-thumb'),
        _repo(name='empty-desc', description=''),
        _repo(name='short-desc', description='Tiny.'),
        _repo(name='dupe-one', description='Same description for both of these tools here.'),
        _repo(name='dupe-two', description='Same description for both of these tools here.'),
        _repo(name='no-topics', topics=[]),
        _repo(name='no-lang', language=None),
        _repo(name='dupe-url-a', homepage='https://example.dev/shared/'),
        _repo(name='dupe-url-b', homepage='https://example.dev/shared/'),
        _repo(name='bad-url', homepage='http://insecure.example.dev/'),
    ]
    findings = collect_findings(repos)
    by_repo = {}
    for finding in findings:
        by_repo.setdefault(finding['repo'], set()).add(finding['kind'])
    assert 'missing-thumbnail' in by_repo['no-thumb']
    assert 'empty-description' in by_repo['empty-desc']
    assert 'short-description' in by_repo['short-desc']
    assert 'duplicate-description' in by_repo['dupe-one']
    assert 'duplicate-description' in by_repo['dupe-two']
    assert 'missing-topics' in by_repo['no-topics']
    assert 'missing-language' in by_repo['no-lang']
    assert 'duplicate-live-url' in by_repo['dupe-url-a']
    assert 'duplicate-live-url' in by_repo['dupe-url-b']
    assert 'invalid-live-url' in by_repo['bad-url']
    markdown = render_markdown(findings)
    assert markdown.startswith('## Project data')
    assert 'Fix:' in markdown
    assert '\u2014' not in markdown


def test_attention_report_clean_on_current_snapshot():
    from project_attention import collect_findings, render_markdown

    findings = collect_findings(_snapshot())
    assert findings == []
    assert render_markdown(findings) == ''


# ------------------------------------------------------------ B8 issue sync


class _FakeGh:
    """Records gh calls and serves a canned open-issue list."""

    def __init__(self, issues=None):
        self.issues = issues or []
        self.calls = []

    def __call__(self, args, input_text=None):
        self.calls.append((args, input_text))
        if args[:2] == ['issue', 'list']:
            return json.dumps(self.issues)
        return ''


def test_attention_issue_create_update_close_cycle():
    import attention_issue

    gh = _FakeGh()
    action = attention_issue.sync_section('project-data', '## Project data\n\n- x', runner=gh)
    assert action == 'created'
    create = [c for c in gh.calls if c[0][:2] == ['issue', 'create']][0]
    assert attention_issue.MARKER in create[1]
    assert '<!-- section:project-data -->' in create[1]

    existing_body = attention_issue.render_body(
        {'project-data': '## Project data\n\n- x', 'link-health': '## Live link health\n\n- y'}
    )
    gh = _FakeGh(issues=[{'number': 7, 'body': existing_body}])
    action = attention_issue.sync_section('project-data', '', runner=gh)
    assert action == 'updated'
    edit = [c for c in gh.calls if c[0][:2] == ['issue', 'edit']][0]
    # The other workflow's section survives untouched.
    assert 'link-health' in edit[1]
    assert 'section:project-data' not in edit[1]

    gh = _FakeGh(issues=[{'number': 7, 'body': existing_body}])
    gh.issues = [{'number': 7, 'body': attention_issue.render_body({'link-health': 'x'})}]
    action = attention_issue.sync_section('link-health', '', runner=gh)
    assert action == 'closed'
    assert any(c[0][:2] == ['issue', 'close'] for c in gh.calls)

    gh = _FakeGh()
    assert attention_issue.sync_section('snapshot', '', runner=gh) == 'noop'
    assert attention_issue.sync_section('snapshot', 'x', runner=gh, dry_run=True) == 'created'
    assert not any(c[0][:2] == ['issue', 'create'] for c in gh.calls)


def test_attention_issue_ignores_foreign_issues():
    import attention_issue

    gh = _FakeGh(issues=[{'number': 3, 'body': 'Project pages attention needed, by hand'}])
    assert attention_issue.find_open_issue(gh) is None


# ------------------------------------------------------------- C10 link health


class _FakeResponse:
    def __init__(self, status, url):
        self.status = status
        self._url = url

    def geturl(self):
        return self._url

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _opener(statuses):
    calls = []

    def opener(req, timeout=None):
        calls.append((req.get_method(), req.full_url))
        status = statuses.pop(0)
        if isinstance(status, Exception):
            raise status
        if status >= 400:
            raise urllib.error.HTTPError(req.full_url, status, 'err', None, None)
        return _FakeResponse(status, req.full_url)

    opener.calls = calls
    return opener


def test_check_url_classifications():
    import site_health

    assert site_health.check_url('https://x.dev/', opener=_opener([200]))['state'] == 'ok'
    # HEAD refused: GET fallback.
    opener = _opener([405, 200])
    assert site_health.check_url('https://x.dev/', opener=opener)['state'] == 'ok'
    assert [method for method, _ in opener.calls] == ['HEAD', 'GET']
    # Bot blocks are inconclusive, never dead.
    assert site_health.check_url('https://x.dev/', opener=_opener([403]))['state'] == (
        'inconclusive'
    )
    assert site_health.check_url('https://x.dev/', opener=_opener([429]))['state'] == (
        'inconclusive'
    )
    assert site_health.check_url('https://x.dev/', opener=_opener([404]))['state'] == 'dead'
    # 5xx and network errors retry once, then error.
    assert site_health.check_url('https://x.dev/', opener=_opener([500, 200]))['state'] == 'ok'
    assert site_health.check_url('https://x.dev/', opener=_opener([500, 503]))['state'] == 'error'
    boom = urllib.error.URLError('down')
    result = site_health.check_url('https://x.dev/', opener=_opener([boom, boom]))
    assert result['state'] == 'error'
    assert result['status'] is None


def test_link_section_only_opens_for_real_findings():
    import site_health

    ok = [{'repo': 'a', 'url': 'https://a.dev/', 'status': 200, 'state': 'ok'}]
    blocked = [{'repo': 'b', 'url': 'https://b.dev/', 'status': 403, 'state': 'inconclusive'}]
    assert site_health.render_link_section(ok + blocked) == ''
    dead = [{'repo': 'c', 'url': 'https://c.dev/', 'status': 404, 'state': 'dead'}]
    section = site_health.render_link_section(ok + blocked + dead)
    assert '## Live link health' in section
    assert '`c`' in section
    assert 'Inconclusive' in section
    assert '\u2014' not in section


# -------------------------------------------------------------- C11 staleness


def test_snapshot_staleness_findings():
    import site_health

    now = datetime(2026, 12, 30, 14, tzinfo=UTC)
    fresh = {'fetched_at': '2026-12-30T13:00:00Z', 'source': 'api', 'repo_count': 120}
    assert site_health.staleness_findings(fresh, now=now) == []
    assert site_health.render_snapshot_section(fresh, now=now) == ''

    stale = dict(fresh, fetched_at='2026-12-20T13:00:00Z')
    assert any('10 days ago' in f for f in site_health.staleness_findings(stale, now=now))

    fallback = dict(fresh, source='cache-fallback', fallback_reason='HTTP 500')
    assert any('fell back to cache' in f for f in site_health.staleness_findings(fallback, now=now))

    unknown = {'fetched_at': None, 'source': 'unknown', 'repo_count': 120}
    assert site_health.staleness_findings(unknown, now=now)
    assert site_health.staleness_findings({}, now=now)
    assert site_health.staleness_findings(dict(fresh, fetched_at='junk'), now=now)

    boundary = dict(
        fresh,
        fetched_at=(now - timedelta(days=3)).strftime('%Y-%m-%dT%H:%M:%SZ'),
    )
    assert site_health.staleness_findings(boundary, now=now) == []


# --------------------------------------------------------------- C12 IndexNow


def test_indexnow_payload_and_sitemap_parse():
    import indexnow
    from config.site import INDEXNOW_KEY

    xml = (
        b'<?xml version="1.0" encoding="UTF-8"?>'
        b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        b'<url><loc>https://justinlyons.dev/</loc></url>'
        b'<url><loc>https://justinlyons.dev/projects/</loc></url></urlset>'
    )
    urls = indexnow.parse_sitemap(xml)
    assert urls == ['https://justinlyons.dev/', 'https://justinlyons.dev/projects/']
    payload = indexnow.build_payload(urls)
    assert payload['host'] == 'justinlyons.dev'
    assert payload['key'] == INDEXNOW_KEY
    assert payload['keyLocation'] == f'https://justinlyons.dev/{INDEXNOW_KEY}.txt'
    assert payload['urlList'] == urls


def test_indexnow_failure_is_warning_only():
    import indexnow

    def boom(req, timeout=None):
        raise urllib.error.URLError('down')

    assert indexnow.main(opener=boom) == 0


def test_indexnow_key_route_serves_key():
    from config.site import INDEXNOW_KEY

    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        resp = client.get(f'/{INDEXNOW_KEY}.txt')
    assert resp.status_code == 200
    assert resp.data.decode('utf-8').strip() == INDEXNOW_KEY


# ------------------------------------------------------- B9 thumbnail targets


def test_sync_thumbs_convention_target():
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        'sync_thumbs', ROOT / 'scripts' / 'sync_thumbs.py'
    )
    sync = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sync)

    # Unmapped repo: convention path, syncable with zero manual steps.
    path, reason = sync.thumbnail_target('brand-new-tool')
    assert path == 'images/project-thumbs/brand-new-tool.png'
    assert reason == ''
    # SKIP respected even though seo-site-auditor is mapped and wide.
    path, reason = sync.thumbnail_target('seo-site-auditor')
    assert path == '' and 'scrolled' in reason
    # Mapped wide repo syncs to its mapping path.
    path, reason = sync.thumbnail_target('exif-scrub')
    assert path == PROJECT_THUMBNAILS['exif-scrub'] and reason == ''
    # Mapped non-wide capture is never overwritten.
    non_wide = next(name for name in PROJECT_THUMBNAILS if name not in WIDE_THUMBNAILS)
    path, reason = sync.thumbnail_target(non_wide)
    assert path == '' and reason == 'thumbnail is not wide'


# ------------------------------------------------------------ workflow guards


def test_workflow_files_are_structurally_sound():
    workflows = ROOT / '.github' / 'workflows'
    expected = {'deploy.yml', 'refresh-repos.yml', 'site-health.yml'}
    assert {path.name for path in workflows.glob('*.yml')} == expected

    # Every action is GitHub's own at the majors already pinned in
    # this repo; a new or bumped action must be a deliberate edit
    # here and in WORKFLOWS.md, never a drive-by.
    allowed_uses = {
        'actions/checkout@v7',
        'actions/setup-python@v7',
        'actions/setup-node@v7',
        'actions/configure-pages@v6',
        'actions/upload-pages-artifact@v5',
        'actions/deploy-pages@v5',
    }
    for path in workflows.glob('*.yml'):
        text = path.read_text(encoding='utf-8')
        assert '\t' not in text, path.name
        assert '\u2014' not in text, path.name
        for uses in re.findall(r'uses:\s*(\S+)', text):
            assert uses in allowed_uses, (path.name, uses)

    refresh = (workflows / 'refresh-repos.yml').read_text(encoding='utf-8')
    assert 'issues: write' in refresh
    assert 'scripts/sync_thumbs.py' in refresh
    assert 'scripts/project_attention.py' in refresh
    assert 'scripts/attention_issue.py' in refresh
    assert 'static/data/repos-meta.json' in refresh

    health = (workflows / 'site-health.yml').read_text(encoding='utf-8')
    assert "cron: '0 14 * * 1'" in health
    assert 'contents: read' in health
    assert 'issues: write' in health
    assert 'scripts/site_health.py --sync-issue' in health

    deploy = (workflows / 'deploy.yml').read_text(encoding='utf-8')
    assert 'indexnow:' in deploy
    assert 'needs: deploy' in deploy
    assert 'continue-on-error: true' in deploy
    assert 'scripts/indexnow.py' in deploy
