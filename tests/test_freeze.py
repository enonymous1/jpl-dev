"""End-to-end freeze tests: the static output Pages actually serves."""

import app as app_module
import freeze


def test_freeze_writes_404_robots_and_sitemap(monkeypatch, tmp_path):
    # Redirect the module-level freezer's destination at a temp dir so
    # the test never touches the real docs/ build output.
    monkeypatch.setitem(app_module.freezer.app.config, 'FREEZER_DESTINATION', str(tmp_path))
    freeze.main()
    assert (tmp_path / 'index.html').is_file()
    assert (tmp_path / 'retro' / 'index.html').is_file()
    assert (tmp_path / 'feed.xml').is_file()
    assert (tmp_path / 'justin-lyons.vcf').is_file()
    vcf = (tmp_path / 'justin-lyons.vcf').read_text(encoding='utf-8')
    assert 'BEGIN:VCARD' in vcf
    assert 'EMAIL;TYPE=INTERNET:justinplyons@gmail.com' in vcf
    not_found = (tmp_path / '404.html').read_text(encoding='utf-8')
    assert '404' in not_found
    robots = (tmp_path / 'robots.txt').read_text(encoding='utf-8')
    assert 'Sitemap: https://justinlyons.dev/sitemap.xml' in robots
    # AI training crawlers are disallowed; search crawlers stay allowed.
    for bot in freeze.AI_TRAINING_BOTS:
        assert f'User-agent: {bot}\nDisallow: /' in robots
    assert 'User-agent: Googlebot' not in robots
    assert 'User-agent: Bingbot' not in robots
    assert 'User-agent: Applebot\n' not in robots
    sitemap = (tmp_path / 'sitemap.xml').read_text(encoding='utf-8')
    assert '<loc>https://justinlyons.dev/</loc>' in sitemap
    # Retro/feed/manifest/security are not sitemap pages.
    assert '/retro/' not in sitemap
    assert 'feed.xml' not in sitemap
    assert 'site.webmanifest' not in sitemap
    # Post lastmod is the post date, not freeze day.
    assert '<lastmod>2026-10-28</lastmod>' in sitemap
    assert '<loc>https://justinlyons.dev/blog/interesting-links/</loc>' in sitemap
    assert '<loc>https://justinlyons.dev/blog/tag/gig-work/</loc>' in sitemap
    # The vCard is a download, not a page: frozen, but not in the sitemap.
    assert 'justin-lyons.vcf' not in sitemap
    assert (tmp_path / 'blog' / 'tag' / 'gig-work' / 'index.html').is_file()
    # Every eligible live-site project freezes to its own page and
    # sitemap entry with the repo push date as lastmod, and the index
    # freezes beside them. Ineligible repos get neither.
    from config.project_pages import project_pages

    pages = project_pages()
    assert pages
    assert (tmp_path / 'projects' / 'index.html').is_file()
    assert '<loc>https://justinlyons.dev/projects/</loc>' in sitemap
    for page in pages:
        assert (tmp_path / 'projects' / page.name / 'index.html').is_file(), page.name
        entry = (
            f'<loc>https://justinlyons.dev{page.url_path}</loc>'
            f'<lastmod>{page.updated_iso}</lastmod>'
        )
        assert entry in sitemap, page.name
    assert 'https://justinlyons.dev/projects/jpl-dev/' not in sitemap
    assert 'https://justinlyons.dev/projects/enonymous1/' not in sitemap


def test_freeze_fails_on_uncovered_dynamic_route(monkeypatch):
    # A parameterized route without a generator must break the build,
    # not warn and ship a site missing pages. The check reads the
    # module-level freezer, so stub it instead of mutating the real app.
    import pytest

    class Rule:
        def __init__(self, rule, endpoint):
            self.rule = rule
            self.endpoint = endpoint

    class Map:
        def __init__(self, rules):
            self._rules = rules

        def iter_rules(self):
            return iter(self._rules)

    class FakeApp:
        def __init__(self, rules):
            self.url_map = Map(rules)

    class FakeFreezer:
        def __init__(self, rules):
            self.app = FakeApp(rules)

    monkeypatch.setattr(
        freeze,
        'freezer',
        FakeFreezer([Rule('/example/<name>/', 'example')]),
    )
    with pytest.raises(RuntimeError, match='example'):
        freeze._check_dynamic_routes()

    # A covered endpoint (blog_post has a generator) must not raise.
    monkeypatch.setattr(
        freeze,
        'freezer',
        FakeFreezer([Rule('/blog/<slug>/', 'blog_post')]),
    )
    freeze._check_dynamic_routes()

    # blog_tag is covered the same way.
    monkeypatch.setattr(
        freeze,
        'freezer',
        FakeFreezer([Rule('/blog/tag/<tag>/', 'blog_tag')]),
    )
    freeze._check_dynamic_routes()

    # project_page is covered the same way.
    monkeypatch.setattr(
        freeze,
        'freezer',
        FakeFreezer([Rule('/projects/<name>/', 'project_page')]),
    )
    freeze._check_dynamic_routes()
