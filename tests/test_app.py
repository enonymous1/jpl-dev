"""Smoke tests for the portfolio app: every route renders, 404s are handled."""

import re
from pathlib import Path

import pytest

from app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


ROUTES = [
    '/',
    '/retro/',
]


@pytest.mark.parametrize('route', ROUTES)
def test_routes_render_200(client, route):
    resp = client.get(route)
    assert resp.status_code == 200, route
    assert resp.data  # non-empty body


def test_unknown_path_returns_404_page(client):
    resp = client.get('/no-such-page/')
    assert resp.status_code == 404
    assert b'404' in resp.data


def test_homepage_is_a_portfolio_hero_not_a_dashboard(client):
    resp = client.get('/')
    assert b'I build tools that automate repetitive work.' in resp.data
    # "Dashboards" now names a service on the Services tab, so the
    # not-a-dashboard check scopes to the hero section.
    hero = resp.data.split(b'id="vcard-projects"')[0]
    assert b'Dashboard' not in hero
    assert b'Quick Stats' not in resp.data
    # The old hardcoded stats had no source; the replacement names real work.
    assert b'What I Build' in resp.data
    assert b'repetitive data work' in resp.data


def test_nav_does_not_link_internal_components_demo(client):
    # The component demo page is gone; the homepage must not link it.
    resp = client.get('/')
    assert b'Components' not in resp.data
    assert b'widget-demo' not in resp.data


@pytest.mark.parametrize(
    'route',
    [
        '/projects/gsa-mas-checklist/',
        '/projects/schedule-maker/',
    ],
)
def test_removed_pages_return_404(client, route):
    # The old GSA checklist and Schedule Maker pages were removed from
    # this repo and stay gone. /projects/ itself is the crawlable
    # live-projects index now (tests/test_project_pages.py).
    assert client.get(route).status_code == 404


def test_projects_language_filters_are_derived_from_repo_data(client):
    resp = client.get('/')
    # The static HTML carries only the "All" chip; the language chips
    # themselves are built by JS from the loaded repos, so a language
    # with no repos never gets a chip. The JS-built All pill carries
    # the total count, matching the default unfiltered load.
    assert b'id="language-filters"' in resp.data
    assert b'aria-label="Filter projects by language"' in resp.data
    assert b'data-language-filter="All"' in resp.data
    assert b'data-language-filter="Python"' not in resp.data
    assert b'data-language-filter="PowerShell"' not in resp.data
    # The chip builder lives in the extracted modules now, not inline.
    assert b'js/projects.js' in resp.data
    assert b'js/repo-loader.js' in resp.data
    projects_js = client.get('/static/js/projects.js').data
    assert b"chip('All', repos.length, false)" in projects_js
    assert b"selectedLanguage = (lang === selectedLanguage) ? 'All' : lang" in projects_js
    assert b'renderLanguageFilters' in projects_js
    loader_js = client.get('/static/js/repo-loader.js').data
    assert b'LANGUAGE_COLORS' in loader_js

    css = client.get('/static/css/vcard.css').data.decode()
    assert '.language-filter-btn' in css
    assert '.lang-dot' in css


def test_vcard_tab_sections_animate_on_switch(client):
    resp = client.get('/')
    assert b'js/tabs.js' in resp.data
    tabs_js = client.get('/static/js/tabs.js').data
    assert b'vcard-section-enter' in tabs_js
    assert b'void s.offsetWidth' in tabs_js
    css = client.get('/static/css/vcard.css').data.decode()
    assert '@keyframes vcard-section-in' in css
    assert '.vcard-section-enter' in css


def test_blog_post_parsing_sorting_and_scaffold(tmp_path):
    from datetime import date

    from config.blog import build_post_source, load_posts, slugify

    assert slugify('Hello, World! 2026') == 'hello-world-2026'
    assert slugify('---') == 'post'
    source = build_post_source('My Title', date(2026, 10, 28), 'my-title')
    assert 'title: My Title' in source
    assert 'slug: my-title' in source
    assert 'date: 2026-10-28' in source

    (tmp_path / 'a.md').write_text(
        '---\ntitle: Newer\nslug: newer\ndate: 2026-01-02\nsummary: New.\n---\n\nBody **bold**.\n',
        encoding='utf-8',
    )
    (tmp_path / 'b.md').write_text(
        '---\ntitle: Pinned Older\nslug: pinned-older\ndate: 2025-12-01\n'
        'summary: P.\npinned: true\ntags: [bookmarks, links]\n---\n\nPinned body.\n',
        encoding='utf-8',
    )
    posts = load_posts(tmp_path)
    assert [post.slug for post in posts] == ['pinned-older', 'newer']
    assert posts[0].tags == ['bookmarks', 'links']
    assert posts[1].date_label == 'January 2, 2026'
    assert '<strong>bold</strong>' in posts[1].html
    assert posts[1].url_path == '/blog/newer/'


def test_blog_loader_strips_quoted_front_matter_values(tmp_path):
    """YAML-style quotes wrap a value; they are not part of it.

    Regression: a quoted title used to render with literal "..." in
    the h1, the blog card, and the RSS feed (the Dead as Disco post
    shipped that way). Unquoted values and mismatched quotes are
    untouched.
    """
    from config.blog import load_posts

    (tmp_path / 'quoted.md').write_text(
        '---\ntitle: "Quoted, With Comma"\nslug: quoted\ndate: 2026-01-03\n'
        "summary: 'Quoted summary.'\n---\n\nBody.\n",
        encoding='utf-8',
    )
    (tmp_path / 'plain.md').write_text(
        '---\ntitle: Plain Title\nslug: plain\ndate: 2026-01-02\nsummary: Plain.\n---\n\nBody.\n',
        encoding='utf-8',
    )
    (tmp_path / 'mismatched.md').write_text(
        '---\ntitle: "Starts quoted\nslug: mismatched\ndate: 2026-01-01\n'
        'summary: M.\n---\n\nBody.\n',
        encoding='utf-8',
    )
    posts = {post.slug: post for post in load_posts(tmp_path)}
    assert posts['quoted'].title == 'Quoted, With Comma'
    assert posts['quoted'].summary == 'Quoted summary.'
    assert posts['plain'].title == 'Plain Title'
    assert posts['mismatched'].title == '"Starts quoted'


def test_blog_external_links_open_in_new_tab(tmp_path):
    """Post links off-site open in a new tab; same-site ones do not.

    External links take the reader away from the portfolio with no
    path back, so they get target="_blank" + rel="noopener noreferrer".
    Relative links, same-site absolute links, mailto: links, and a
    link-shaped string inside a code span are all untouched.
    """
    from config.blog import load_posts

    (tmp_path / 'links.md').write_text(
        '---\ntitle: Links\nslug: links\ndate: 2026-01-04\nsummary: L.\n---\n\n'
        '[outside](https://example.com/page) [inside](/blog/other/) '
        '[home](https://justinlyons.dev/blog/other/) '
        '[mail](mailto:someone@example.com) '
        '`[fake](https://example.com)`\n',
        encoding='utf-8',
    )
    post = load_posts(tmp_path)[0]
    assert 'href="https://example.com/page" target="_blank" rel="noopener noreferrer"' in post.html
    assert 'href="/blog/other/" target=' not in post.html
    assert 'href="https://justinlyons.dev/blog/other/" target=' not in post.html
    assert 'href="mailto:someone@example.com" target=' not in post.html
    assert '[fake](https://example.com)' in post.html


def test_blog_mermaid_fence_becomes_diagram_placeholder(tmp_path, client):
    """A ```mermaid fence renders as a .blog-mermaid placeholder.

    blog-mermaid.js lazy-loads the vendored library and swaps in the
    SVG; the escaped source stays in a <pre> as the no-JS fallback.
    Ordinary code fences are untouched, and the post template loads
    the renderer script.
    """
    from config.blog import load_posts

    (tmp_path / 'diagram.md').write_text(
        '---\ntitle: Diagram\nslug: diagram\ndate: 2026-01-05\nsummary: D.\n---\n\n'
        '```mermaid\nflowchart TD\n    A --> B\n```\n\n'
        '```python\nprint("hi")\n```\n',
        encoding='utf-8',
    )
    post = load_posts(tmp_path)[0]
    assert '<div class="blog-mermaid"><pre>flowchart TD' in post.html
    assert 'A --&gt; B' in post.html
    assert 'language-mermaid' not in post.html
    assert 'class="language-python"' in post.html

    page = client.get('/blog/vcard-explained-by-building-one/')
    assert page.status_code == 200
    assert b'js/blog-mermaid.js' in page.data
    script = client.get('/static/js/blog-mermaid.js')
    assert script.status_code == 200
    assert b'.blog-mermaid' in script.data
    assert b'/static/vendor/mermaid.min.js' in script.data


def test_blog_post_external_links_open_in_new_tab(client):
    post = client.get('/blog/vcard-explained-by-building-one/')
    assert post.status_code == 200
    assert (
        b'href="https://enonymous1.github.io/vcard-workbench/" '
        b'target="_blank" rel="noopener noreferrer"' in post.data
    )
    assert b'href="https://www.rfc-editor.org/rfc/rfc2426" target="_blank"' in post.data


def test_blog_post_share_buttons(client):
    """Post pages carry share buttons; the links are plain share intents.

    X / Facebook / LinkedIn / Reddit open in a new tab with the encoded
    canonical URL; the email link does not (mailto: has nowhere to open).
    Copy link and the native share button are wired by share-buttons.js;
    the native button starts hidden — it only appears when the Web
    Share API exists.
    """
    post = client.get('/blog/vcard-explained-by-building-one/')
    assert post.status_code == 200
    encoded = b'https%3A//justinlyons.dev/blog/vcard-explained-by-building-one/'
    assert b'twitter.com/intent/tweet?text=' in post.data
    assert b'facebook.com/sharer/sharer.php?u=' + encoded in post.data
    assert b'linkedin.com/sharing/share-offsite/?url=' + encoded in post.data
    assert b'reddit.com/submit?url=' + encoded in post.data
    assert b'target="_blank" rel="noopener noreferrer" aria-label="Share on X"' in post.data
    assert b'&amp;body=' + encoded + b'" aria-label="Share by email"' in post.data
    assert b'id="share-copy"' in post.data
    assert (
        b'data-copy-url="https://justinlyons.dev/blog/vcard-explained-by-building-one/"'
        in post.data
    )
    assert b'Copy link</span>' in post.data
    assert b'id="share-native"' in post.data
    assert b'aria-label="Share\xe2\x80\xa6" hidden>' in post.data
    assert b'js/share-buttons.js' in post.data


def test_blog_post_subnav_has_back_link_and_share_buttons(client):
    """Post pages open with a subnav bar, not a share section at the foot.

    Back link at the left (same "All posts" pattern as the tag pages,
    to the Blog tab — a plain link, not history.back(), so it works
    for direct visitors too) and the share buttons at the right, all
    above the title. The old foot-of-post "Share this post" heading
    is gone.
    """
    post = client.get('/blog/vcard-explained-by-building-one/')
    assert post.status_code == 200
    html = post.data.decode()
    assert 'class="blog-subnav"' in html
    assert 'href="/#blog">&larr; All posts</a>' in html
    subnav = html.index('class="blog-subnav"')
    title = html.index('blog-post-title')
    assert subnav < title
    assert html.index('All posts') < title
    assert html.index('id="share-copy"') < title
    assert '<h2>Share this post</h2>' not in html
    css = (Path(__file__).resolve().parent.parent / 'static' / 'css' / 'vcard.css').read_text(
        encoding='utf-8'
    )
    assert '.blog-subnav {' in css
    assert 'justify-content: space-between;' in css.split('.blog-subnav {')[1].split('}')[0]


def test_blog_post_links_printable_checklist_pdf(client):
    """The Discord post links its printable checklist PDF, and the file ships.

    The PDF lives in static/pdfs/ so the frozen site serves it at
    /static/pdfs/discord-security-checklist.pdf; the link in the
    post must point at that exact path, and the file must be a real
    PDF — a broken link to a missing download is worse than no link.
    (static/downloads/ was the first pick, but the stock .gitignore
    ignores every downloads/ dir, so pdfs/ it is.)
    """
    post = client.get('/blog/securing-discord/')
    assert post.status_code == 200
    assert b'href="/static/pdfs/discord-security-checklist.pdf"' in post.data
    pdf = (
        Path(__file__).resolve().parent.parent
        / 'static'
        / 'pdfs'
        / 'discord-security-checklist.pdf'
    )
    assert pdf.is_file()
    assert pdf.read_bytes()[:5] == b'%PDF-'


def test_global_hidden_rule_beats_component_display():
    """The hidden attribute always wins, on every surface.

    Component display rules (display:flex blog cards) beat Tailwind
    preflight's [hidden] rule, so selecting the security pill
    highlighted it while all posts stayed visible (2026-12-19).
    Per-class [hidden] guards kept being added after the fact; one
    global !important rule replaces them. base.css covers the
    homepage, post, and tag pages; the blog board loads only
    blog-reader.css, so that sheet carries the same rule. Nothing
    may override hidden or use hidden=until-found, which the
    global rule would break.
    """
    root = Path(__file__).resolve().parent.parent
    for sheet in ('base.css', 'blog-reader.css'):
        css = (root / 'static' / 'css' / sheet).read_text(encoding='utf-8')
        assert '[hidden] { display: none !important; }' in css, sheet
    for sheet in ('base.css', 'vcard.css', 'blog-reader.css'):
        css = (root / 'static' / 'css' / sheet).read_text(encoding='utf-8')
        assert not re.search(r'\.[\w-]+\[hidden\]\s*\{', css), sheet
    for folder in ('templates', 'static/js'):
        for source in (root / folder).rglob('*'):
            if source.is_file():
                assert 'until-found' not in source.read_text(encoding='utf-8'), source
    for script in (root / 'static').glob('*.js'):
        assert 'until-found' not in script.read_text(encoding='utf-8'), script


def test_social_tooltips_anchor_to_row_not_icon():
    """Social tooltips must not clip at the sidebar edge.

    Left-aligned to a right-side icon, the email tooltip ran past
    the 300px sidebar and overflow:hidden cut it off mid-address
    (2026-12-19). Anchoring to the social row and centering keeps
    the widest tooltip inside the sidebar.
    """
    css = (Path(__file__).resolve().parent.parent / 'static' / 'css' / 'vcard.css').read_text(
        encoding='utf-8'
    )
    assert '.vcard-social { position: relative; }' in css
    assert '.vcard-social .vcard-tooltip-wrap { position: static; }' in css
    social_tip = css.split('.vcard-social .vcard-tooltip {')[1].split('}')[0]
    assert 'left: 50%;' in social_tip
    assert 'transform: translate(-50%, 4px);' in social_tip


def test_glossary_modal_has_no_horizontal_scroll():
    """Pill tooltips must not widen the glossary card (2026-12-22).

    A related-project pill near the card's right edge pushed its
    hidden 230px description tooltip past the card; the card
    scrolls vertically, so computed overflow-x was auto and the
    Android modal grew a horizontal scrollbar. The tooltips are
    clamped inside the pill list in glossary-modal.js (arithmetic
    pinned in the JS tests) and every modal card forbids
    horizontal overflow as the guard (generalized from the
    glossary card 2026-12-29, when the photo modal's destination
    tooltip below its last-paragraph link gave that card a
    phantom vertical scrollbar; the bubble now sits above the
    link, inside the card).
    """
    root = Path(__file__).resolve().parent.parent
    css = (root / 'static' / 'css' / 'vcard.css').read_text(encoding='utf-8')
    card = css.split('\n.repo-modal-card {', 1)[1].split('}', 1)[0]
    assert 'overflow-x: hidden;' in card
    assert 'overflow-y: auto;' in card
    tip = css.split('.repo-modal a[data-destination]::after {')[1].split('}')[0]
    assert 'bottom: calc(100% + 8px);' in tip
    assert 'top:' not in tip
    tip = css.split('.glossary-related-list .vcard-tooltip {')[1].split('}')[0]
    assert 'width: min(230px, calc(100vw - 72px));' in tip
    js = (root / 'static' / 'glossary-modal.js').read_text(encoding='utf-8')
    assert 'clampGlossaryTooltips(holder);' in js
    assert 'glossaryTooltipShift(' in js


def test_blog_tag_page_has_no_share_buttons(client):
    page = client.get('/blog/tag/vcard/')
    assert page.status_code == 200
    assert b'id="share-copy"' not in page.data


def test_blog_list_is_a_card_grid():
    """Blog posts render as a card grid, not a plain list.

    Two columns on desktop, one below 800px, summaries clamped to
    three lines so a long post does not stretch its card. The old
    list rules (row dividers, first-child exception) are gone.
    """
    css = (Path(__file__).resolve().parent.parent / 'static' / 'css' / 'vcard.css').read_text(
        encoding='utf-8'
    )
    blog_list = css.split('\n.blog-list {')[1].split('}')[0]
    assert 'display: grid;' in blog_list
    assert 'grid-template-columns: repeat(2, minmax(0, 1fr));' in blog_list
    blog_item = css.split('\n.blog-item {')[1].split('}')[0]
    assert 'border: 1px solid var(--border-color);' in blog_item
    assert 'border-radius: 12px;' in blog_item
    summary = css.split('\n.blog-summary {')[1].split('}')[0]
    assert '-webkit-line-clamp: 3;' in summary
    assert '.blog-item:first-child' not in css
    assert re.search(r'\.blog-list \{\s+grid-template-columns: 1fr;', css)


def test_blog_post_tables_scroll_inside_the_column():
    """Wide post tables scroll in place instead of widening the page.

    Measured 2026-12-14 on a Pixel 7 viewport: the client-side-claim
    post's scanner table pushed the page 77px sideways and the
    GoatCounter pricing table 254px, because .blog-post-body table
    had no overflow rule.
    """
    css = (Path(__file__).resolve().parent.parent / 'static' / 'css' / 'vcard.css').read_text(
        encoding='utf-8'
    )
    table = css.split('\n.blog-post-body table {')[1].split('}')[0]
    assert 'display: block;' in table
    assert 'overflow-x: auto;' in table
    assert 'max-width: 100%;' in table


def test_blog_rss_feed_opens_in_new_tab(client):
    """The RSS link opens in a new tab: the feed renders as a bare
    XML tree with no site navigation, so it is a no-path-back link."""
    page = client.get('/')
    assert page.status_code == 200
    assert b'<a href="/feed.xml" target="_blank" rel="noopener noreferrer">' in page.data


def test_og_image_and_favicon_on_every_page(client):
    """Every page names the JPL-DEV social card, never the avatar.

    Facebook's scraper found no og:image, so it picked the sidebar
    avatar for the preview. The explicit card replaces that guess on
    every surface, including the 404 page. A blog post with image:
    front matter overrides it with its own image; that case is
    covered by test_blog_post_image_front_matter_renders_everywhere,
    so the post sampled here is one without an image.
    """
    import struct
    import xml.etree.ElementTree as ET

    def png_dimensions(path):
        with open(path, 'rb') as f:
            header = f.read(33)
        assert header[:8] == b'\x89PNG\r\n\x1a\n'
        return struct.unpack('>II', header[16:24])

    static = Path(__file__).resolve().parent.parent / 'static' / 'images'
    assert png_dimensions(static / 'og-card.png') == (1200, 630)
    assert png_dimensions(static / 'apple-touch-icon.png') == (180, 180)
    ET.parse(static / 'favicon.svg')  # must be well-formed XML

    og_image = (
        b'<meta property="og:image" content="https://justinlyons.dev/static/images/og-card.png">'
    )
    for path, status in (
        ('/', 200),
        ('/blog/choosing-a-password-manager/', 200),
        ('/blog/tag/vcard/', 200),
        ('/retro/', 200),
        ('/no-such-page/', 404),
    ):
        page = client.get(path)
        assert page.status_code == status, path
        assert og_image in page.data, path
        assert b'<meta property="og:image:width" content="1200">' in page.data
        assert b'<meta property="og:image:height" content="630">' in page.data
        assert b'<meta name="twitter:card" content="summary_large_image">' in page.data
        assert (
            b'<meta name="twitter:image" content="https://justinlyons.dev/static/images/og-card.png">'
            in page.data
        )
        assert (
            b'<link rel="icon" type="image/svg+xml" href="/static/images/favicon.svg">' in page.data
        )
        assert (
            b'<link rel="apple-touch-icon" href="/static/images/apple-touch-icon.png">' in page.data
        )


def test_seo_basics_homepage_title_canonical_and_person_schema(client):
    """Homepage title carries his name; every real page canonicalizes
    to itself; the homepage carries a parsed Person schema. The 404
    has no canonical: there is no page to canonicalize to."""
    import json
    import re

    home = client.get('/')
    assert '<title>Justin Lyons (Justin P. Lyons) — Portfolio</title>'.encode() in home.data
    assert b'<link rel="canonical" href="https://justinlyons.dev/">' in home.data
    match = re.search(rb'<script type="application/ld\+json">(.*?)</script>', home.data, re.DOTALL)
    assert match is not None
    person = json.loads(match.group(1))
    assert person['@type'] == 'Person'
    assert person['name'] == 'Justin P. Lyons'
    assert person['url'] == 'https://justinlyons.dev/'
    assert 'https://github.com/enonymous1' in person['sameAs']
    assert 'https://linkedin.com/in/justinplyons' in person['sameAs']
    for path, canonical in (
        ('/blog/interesting-links/', 'https://justinlyons.dev/blog/interesting-links/'),
        ('/blog/tag/gig-work/', 'https://justinlyons.dev/blog/tag/gig-work/'),
        ('/retro/', 'https://justinlyons.dev/retro/'),
    ):
        page = client.get(path)
        assert page.status_code == 200, path
        assert f'<link rel="canonical" href="{canonical}">'.encode() in page.data, path
    missing = client.get('/no-such-page/')
    assert missing.status_code == 404
    assert b'rel="canonical"' not in missing.data


def test_license_split_code_mit_content_reserved():
    """MIT covers the code; the blog posts are all rights reserved.

    LICENSE stays the canonical MIT text (so GitHub still detects it),
    and the README states the split — the posts in content/posts/ are
    not covered by the MIT grant.
    """
    repo = Path(__file__).resolve().parent.parent
    license_text = (repo / 'LICENSE').read_text()
    assert 'Copyright (c) 2024 enonymous1' in license_text
    assert 'Permission is hereby granted, free of charge' in license_text
    assert 'all rights reserved' not in license_text.lower()

    readme = (repo / 'README.md').read_text()
    license_section = readme.split('## License', 1)[1]
    assert 'MIT License' in license_section
    assert 'content/posts/' in license_section
    assert '© Justin P. Lyons, all rights reserved' in license_section
    assert 'not covered by the MIT License' in license_section


def test_blog_card_hover_lift_matches_repo_cards():
    """Blog cards lift on hover like repo cards do.

    The card grid shipped with a border-color hover only; repo cards
    lift 2px with a shadow. Same values, same 0.2s timing.
    """
    css = (Path(__file__).resolve().parent.parent / 'static' / 'css' / 'vcard.css').read_text()
    base = css.split('\n.blog-item {', 1)[1].split('}', 1)[0]
    assert 'transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease' in base
    hover = css.split('\n.blog-item:hover {', 1)[1].split('}', 1)[0]
    assert 'border-color: var(--primary-color)' in hover
    assert 'transform: translateY(-2px)' in hover
    assert 'box-shadow: 0 8px 24px rgba(0, 0, 0, 0.14)' in hover
    assert re.search(
        r'@media \(prefers-reduced-motion: reduce\) \{\s+\.blog-item \{\s+transition: none;',
        css,
    )


def test_modal_entrance_animation():
    """Opening a modal fades the card in; reduced motion switches it off."""
    css = (Path(__file__).resolve().parent.parent / 'static' / 'css' / 'vcard.css').read_text()
    assert '@keyframes modal-in' in css
    assert 'transform: translateY(8px) scale(0.98)' in css
    assert 'transform: translateY(0) scale(1)' in css
    card = css.split('\n.repo-modal-card {', 1)[1].split('}', 1)[0]
    assert 'animation: modal-in 0.2s ease' in card
    assert re.search(
        r'@media \(prefers-reduced-motion: reduce\) \{\s+\.repo-modal-card \{\s+animation: none;',
        css,
    )


def test_theme_toggle_icon_centered_in_end_cap():
    """Bare colorized icon, flex-centered, no button chrome/divider."""
    css = (Path(__file__).resolve().parent.parent / 'static' / 'css' / 'vcard.css').read_text()
    toggle = css.split('\n.vcard-theme-toggle {', 1)[1].split('}', 1)[0]
    assert 'display: inline-flex' in toggle
    assert 'align-items: center' in toggle
    assert 'justify-content: center' in toggle
    assert 'border-left: 1px solid' not in css.split('.vcard-theme-toggle {')[1].split('}')[0]


def test_blog_loader_rejects_bad_posts(tmp_path):
    from config.blog import load_posts

    cases = {
        'duplicate': [
            '---\ntitle: A\nslug: same\ndate: 2026-01-01\nsummary: A.\n---\n\nBody.\n',
            '---\ntitle: B\nslug: same\ndate: 2026-01-02\nsummary: B.\n---\n\nBody.\n',
        ],
        'bad-date': ['---\ntitle: A\nslug: a\ndate: 2026-13-01\nsummary: A.\n---\n\nBody.\n'],
        'unknown-key': [
            '---\ntitle: A\nslug: a\ndate: 2026-01-01\nsummary: A.\nsummery: x\n---\n\nBody.\n'
        ],
        'empty-body': ['---\ntitle: A\nslug: a\ndate: 2026-01-01\nsummary: A.\n---\n'],
        'missing-summary': ['---\ntitle: A\nslug: a\ndate: 2026-01-01\n---\n\nBody.\n'],
    }
    for name, texts in cases.items():
        directory = tmp_path / name
        directory.mkdir()
        for i, text in enumerate(texts):
            (directory / f'{i}.md').write_text(text, encoding='utf-8')
        with pytest.raises(ValueError):
            load_posts(directory)


def _sidebar_block(data: bytes) -> str:
    text = data.decode()
    start = text.index('<aside class="vcard-sidebar" id="vcard-sidebar">')
    end = text.index('</aside>', start) + len('</aside>')
    return '\n'.join(line.strip() for line in text[start:end].splitlines() if line.strip())


def test_blog_post_uses_vcard_shell_and_shared_sidebar(client):
    post = client.get('/blog/interesting-links/')
    assert post.status_code == 200
    assert b'id="main-navbar"' not in post.data
    assert b'vcard-layout' in post.data
    assert b'data-vcard-tab' not in post.data
    assert b'href="/#about"' in post.data
    assert b'href="/#projects"' in post.data
    assert b'href="/#blog" aria-current="page"' in post.data
    assert b'href="/#contact"' in post.data
    assert b'<title>Interesting Links' in post.data
    assert b'https://justinlyons.dev/blog/interesting-links/' in post.data
    home = client.get('/')
    assert _sidebar_block(home.data) == _sidebar_block(post.data)


def test_cv_tab_renders_profile_data(client):
    resp = client.get('/')
    assert resp.status_code == 200
    # CV has no nav button: it opens from the sidebar's View CV link.
    assert b'id="sidebar-cv"' in resp.data
    assert b'data-vcard-section="cv"' in resp.data
    assert b'Curriculum Vitae' in resp.data
    assert b'course of life' in resp.data
    assert b'data-vcard-tab="resume"' not in resp.data
    assert b'Systems Automation Specialist' in resp.data
    # Headline, Mobile detail, EM3 title, and education notes come
    # from the user's CV PDF (merged 2026-10-30).
    assert b'Full-Stack and Mobile Developer' in resp.data
    assert b'offline-first' in resp.data
    assert b'Jetpack Compose' in resp.data
    # Jinja escapes the apostrophe in the rendered title.
    assert b'Electrician&#39;s Mate Third Class (EM3)' in resp.data
    assert b'United States Navy Reserve (USNR)' in resp.data
    assert b'Salutatorian' in resp.data
    assert b'weight in Mobile Application Development' in resp.data
    assert b'Millennium Partners' in resp.data
    assert b'July 2024' in resp.data
    assert b'Full Sail University' in resp.data
    assert b'Bachelor' in resp.data
    assert b'April 2024' in resp.data
    assert b'Agile Foundations' in resp.data
    assert b'IT Infrastructure Management' in resp.data
    assert b'id="resume-print-btn"' in resp.data
    # The blog post pages share the sidebar, not the CV tab — but the
    # sidebar's View CV link is there, falling back to /#cv navigation.
    post = client.get('/blog/interesting-links/')
    assert b'id="sidebar-cv"' in post.data
    assert b'data-vcard-section="cv"' not in post.data


def test_resume_omits_private_phone_but_publishes_gmail(client):
    # The LinkedIn PDF carries a mobile number and a Gmail address; the
    # phone stays unpublished, but the Gmail is the site's contact
    # address per the user's explicit say-so on 2026-11-28.
    resp = client.get('/')
    assert b'322-7999' not in resp.data
    assert b'justinplyons@gmail.com' in resp.data


def test_resume_data_is_complete():
    from config.resume import RESUME_EDUCATION, RESUME_JOBS

    assert RESUME_JOBS
    assert RESUME_EDUCATION
    for job in RESUME_JOBS:
        assert job.title and job.employer and job.start and job.end
    # The CV merge filled in the Mobile Application Developer entry,
    # which the LinkedIn PDF left bare. Freelancer stays bare: neither
    # source gives it any detail, and none is invented here.
    mobile = next(j for j in RESUME_JOBS if j.title == 'Mobile Application Developer')
    assert mobile.description and 'offline-first' in mobile.description
    for entry in RESUME_EDUCATION:
        assert entry.degree and entry.school and entry.date


def test_projects_search_and_sort_controls(client):
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'id="projects-search"' in resp.data
    assert b'Search projects...' in resp.data
    assert b'id="projects-sort"' in resp.data
    assert b'value="curated" selected' in resp.data
    assert b'value="updated"' in resp.data
    assert b'value="name"' in resp.data
    # Most-stars sort dropped 2026-12-19: 115 of 117 repos tie at zero.
    assert b'value="stars"' not in resp.data
    assert b'id="flagship-strip"' in resp.data
    assert b'Start here' in resp.data
    assert b'gmail-forensic-toolkit' in resp.data
    assert b'id="project-topic-filters"' in resp.data
    assert b'id="projects-search-clear"' in resp.data
    # Retro renders its own server-side list: no client-side controls.
    retro = client.get('/retro/')
    assert b'id="projects-search"' not in retro.data
    assert b'id="projects-sort"' not in retro.data
    post = client.get('/blog/interesting-links/')
    assert b'id="projects-search"' not in post.data


def test_websites_search_sort_and_language_filters(client):
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'id="websites-search"' in resp.data
    assert b'Search websites...' in resp.data
    assert b'id="websites-sort"' in resp.data
    assert b'value="curated" selected' in resp.data
    assert b'value="web"' in resp.data
    assert b'value="recent"' in resp.data
    assert b'id="websites-expand-btn"' in resp.data
    assert b'id="website-topic-filters"' in resp.data
    assert b'id="websites-search-clear"' in resp.data
    assert b'value="name"' in resp.data
    # The static HTML carries only the "All" pill; the language pills
    # are built by JS from the loaded site repos, like the Projects chips.
    assert b'id="website-language-filters"' in resp.data
    assert b'aria-label="Filter websites by language"' in resp.data
    assert b'data-website-language="All"' in resp.data
    assert b'data-website-language="Python"' not in resp.data
    # Retro and post pages carry no Websites controls.
    retro = client.get('/retro/')
    assert b'id="websites-search"' not in retro.data
    assert b'id="websites-sort"' not in retro.data
    post = client.get('/blog/interesting-links/')
    assert b'id="websites-search"' not in post.data


def test_analytics_snippet_on_every_page(client):
    # One vendored count.js load counts to BOTH collectors: the Sheet
    # (sheetcounter, GAS endpoint preset on window.goatcounter) via the
    # automatic count, and GoatCounter via the onload handler swapping
    # the endpoint. There is NO data-goatcounter attribute anywhere —
    # count.js picks its endpoint with querySelector('script
    # [data-goatcounter]'), which always returns the first such tag, so
    # two tags would both beacon to the same endpoint. The jpl-dev
    # GoatCounter site — never the whenwherebiz one: each domain gets
    # its own site because GoatCounter records the path only, not the
    # domain.
    for route, status in (
        ('/', 200),
        ('/retro/', 200),
        ('/blog/interesting-links/', 200),
        ('/blog/tag/gig-work/', 200),
        ('/no-such-page/', 404),
    ):
        resp = client.get(route)
        assert resp.status_code == status, route
        # Both endpoints, each exactly once.
        assert (
            resp.data.count(
                b'https://script.google.com/macros/s/'
                b'AKfycbzRXraVC2_9GVWQlZpU0Xi5X4AmaW1Huy9t_y-dupLTYvGstk8jqRT_1DuOZZ9WM5enLg/exec'
            )
            == 1
        ), route
        assert resp.data.count(b'https://jpl-dev.goatcounter.com/count') == 1, route
        # Vendored count.js, never the gc.zgo.at script (Brave blocks it).
        assert b'/static/count.js' in resp.data, route
        assert b'https://gc.zgo.at/count.js' not in resp.data, route
        assert b'data-goatcounter=' not in resp.data, route
        assert b'whenwherebiz.goatcounter.com' not in resp.data, route


def test_videos_tab_lists_both_channels(client):
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'id="videos-search"' in resp.data
    assert b'Enonymous1 Gaming' in resp.data
    assert b'https://www.youtube.com/@enonymous1gaming' in resp.data
    # The gaming channel's newest and oldest uploads.
    assert b'ANVIL   Brone   no3   Symphonia' in resp.data
    assert b'Lego Worlds 1 Billion studs method! Works with current patch' in resp.data
    assert b'Titanfall Assault' in resp.data
    # 75 cards across both channels; long-form durations render as H:MM:SS.
    assert resp.data.count(b'class="video-card"') == 75
    assert b'3:33:15' in resp.data
    # Cards show the first paragraph of a description only: the Lego
    # video's later paragraphs never reach the page.
    assert b'Search no more, 1 Billion studs is achievable' in resp.data
    assert b'Requirements' not in resp.data
    assert b'Cronusmax' not in resp.data
    # The three upcoming/offline stream placeholders are not videos.
    assert b'Enonymous1 Gaming Live Stream' not in resp.data
    assert b'Overwatch Arcade fun' not in resp.data


def test_videos_grid_is_three_columns_with_capped_gaming_section(client):
    """Videos read denser: 3 columns on desktop, descriptions clamped
    to two lines, and the 71-video Gaming section starts capped at 12
    with a Show all button; the 4-video channel has no cap."""
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'video-grid grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3' in resp.data
    assert resp.data.count(b'data-video-expand') == 1
    assert b'Show all 71 videos' in resp.data
    assert b'data-video-expand aria-expanded="false"' in resp.data
    # The cap belongs to the Gaming section only: the Justin Lyons
    # heading comes first, the Gaming heading next, the button last.
    justin_at = resp.data.find(b'Justin Lyons (@JustinLyons364)')
    gaming_at = resp.data.find(b'Enonymous1 Gaming')
    expand_at = resp.data.find(b'data-video-expand')
    assert justin_at < gaming_at < expand_at
    css = (Path(__file__).resolve().parent.parent / 'static' / 'css' / 'vcard.css').read_text()
    desc = css.split('\n.video-description {', 1)[1].split('}', 1)[0]
    assert 'display: -webkit-box' in desc
    assert '-webkit-line-clamp: 2' in desc
    assert 'overflow: hidden' in desc
    js = (Path(__file__).resolve().parent.parent / 'static' / 'js' / 'videos.js').read_text()
    assert 'const VIDEOS_INITIAL_COUNT = 12' in js


def test_videos_tab_lists_youtube_uploads(client):
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'data-vcard-tab="videos"' in resp.data
    assert b'data-vcard-section="videos"' in resp.data
    # The four real uploads from the channel, newest first.
    assert b'Xbox One COD Ghosts FFA Tremor 30 3' in resp.data
    assert b'enonymous1 - MW3 Game Clip' in resp.data
    assert b'25ToCBeasts.mp4' in resp.data
    assert b'10HToCBoss2' in resp.data
    assert b'https://www.youtube.com/watch?v=xp-cd9AwNr8' in resp.data
    assert b'https://www.youtube.com/@JustinLyons364' in resp.data
    # Retro and post pages carry no Videos tab.
    retro = client.get('/retro/')
    assert b'data-vcard-tab="videos"' not in retro.data
    post = client.get('/blog/interesting-links/')
    assert b'data-vcard-tab="videos"' not in post.data


def test_video_sections_reference_real_uploads():
    # Every listed video is a real public upload: an 11-char YouTube
    # id, an ISO date, and a thumbnail file that actually exists.
    import os
    import re
    from datetime import date

    from config.videos import VIDEO_SECTIONS

    assert VIDEO_SECTIONS
    seen = set()
    for section in VIDEO_SECTIONS:
        assert section['channel_url'].startswith('https://www.youtube.com/')
        for video in section['videos']:
            assert re.fullmatch(r'[A-Za-z0-9_-]{11}', video['id'])
            assert video['id'] not in seen
            seen.add(video['id'])
            date.fromisoformat(video['date'])
            assert video['title'] and video['date_label']
            assert video['duration'] == '' or re.fullmatch(
                r'[0-9]+:[0-9][0-9](:[0-9][0-9])?', video['duration']
            )
            thumb = os.path.join('static/images/video-thumbs', video['thumbnail'])
            assert os.path.isfile(thumb), f'missing video thumbnail: {thumb}'
            assert os.path.getsize(thumb) > 0


def test_about_build_cards_and_tool_labels(client):
    resp = client.get('/')
    assert resp.status_code == 200
    # The repetitive intro paragraph is gone; the hero line and bio stay.
    assert b'shipped as tested, documented tools, not demos' not in resp.data
    assert b'I build tools that automate repetitive work.' in resp.data
    assert b'What I Build' in resp.data
    # The tool inventory is headed "Skills", not "Tools & Tech".
    assert b'vcard-skills-title' in resp.data  # Skills lives in the sidebar since 2026-12-13
    assert b'Tools &amp; Tech' not in resp.data
    # Four What I Build cards plus two Contributions cards and the site card.
    # (Scoped to the About section: the Services tab carries six more.)
    about = resp.data.split(b'id="vcard-projects"')[0]
    assert about.count(b'class="build-card"') == 7
    assert b'Automation &amp; data' in resp.data
    assert b'Desktop tools' in resp.data
    assert b'Data pipelines' in resp.data
    assert b'bi bi-gear' in resp.data
    assert b'bi bi-pc-display' in resp.data
    assert b'bi bi-globe' in resp.data
    assert b'bi bi-diagram-3' in resp.data
    assert about.count(b'class="build-card-header"') == 7
    # Contributions sits above the stack block, as one card per project.
    assert b'Contributions' in resp.data
    assert resp.data.index(b'Contributions') < resp.data.index(b'About This Site')
    assert b'Skybrush' in resp.data
    assert b'href="https://skybrush.io"' in resp.data
    assert b'skybrush-io/skybrush-server/pull/52' in resp.data
    assert b'skybrush-io/live/pull/262' in resp.data
    assert b'href="https://github.com/skybrush-io/skybrush-server"' in resp.data
    assert b'href="https://github.com/skybrush-io/live"' in resp.data
    assert b'CCXT' in resp.data
    assert b'href="https://github.com/ccxt/ccxt"' in resp.data
    assert b'ccxt/ccxt/pull/31598' in resp.data
    assert b'bi bi-currency-bitcoin' in resp.data
    # The stack block is a card too, titled with the repo name.
    assert b'jpl-dev' in resp.data
    assert b'bi bi-code-slash' in resp.data
    # What I Build cards are informative only: no product links, no
    # product-name row (the Web card's unfinished-looking
    # "this site, voxel-portfolio" line went with them).
    assert b'build-card-link' not in resp.data
    assert b'build-card-links' not in resp.data
    assert b'this site, voxel-portfolio' not in resp.data
    # Blurbs describe the actual work behind each card (reviewed
    # 2026-10-30 against the live repos), not the category.
    assert b'repetitive data work' in resp.data
    assert b'photo-scan stitching wizard' in resp.data
    assert b'carrier-bill analyzer' in resp.data
    assert b'recorded to Parquet' in resp.data
    assert b'deduped, queryable datasets' in resp.data
    assert b'EXIF scrubber' in resp.data
    # Tool-group labels are larger and full-strength text color.
    assert b'font-size:0.85rem;color:var(--text-color)' in resp.data


def test_about_site_card_shows_live_stats(client):
    from config.repo_stats import site_stats

    stats = site_stats()
    resp = client.get('/')
    html = resp.data.decode()
    assert '<h2>About This Site</h2>' in html
    assert f'{stats["posts"]:,} blog posts' in html
    assert f'{stats["videos"]:,} videos' in html
    assert f'{stats["repos"]:,} public repos tracked' in html
    assert f'{stats["sites"]:,} live sites' in html
    assert 'running since January 2024' in html
    assert f'{stats["files"]:,} files' in html
    assert f'{stats["lines"]:,} lines' in html
    assert f'{stats["py_functions"]:,} Python functions' in html
    assert f'{stats["py_classes"]:,} Python classes' in html


def test_repo_stats_match_git_file_list():
    import subprocess
    from pathlib import Path

    from config.repo_stats import site_stats

    # Independent cross-check: git's own file list for the same
    # suffixes, tracked plus untracked-but-not-ignored, so a new file
    # still counts before it is committed. The walk counts what is on
    # disk, so this also catches a stale exclusion list.
    root = Path(__file__).resolve().parent.parent
    listed = subprocess.run(
        [
            'git',
            'ls-files',
            '--cached',
            '--others',
            '--exclude-standard',
            '*.py',
            '*.js',
            '*.html',
            '*.css',
        ],
        capture_output=True,
        text=True,
        cwd=root,
        check=True,
    ).stdout.splitlines()
    # Vendored bundles are excluded from the stats on purpose (see
    # config/repo_stats.py); drop them from git's list the same way.
    listed = [p for p in listed if not p.startswith('static/vendor/')]
    stats = site_stats()
    assert stats['files'] == len(listed)
    assert stats['lines'] > stats['files']
    assert stats['py_functions'] > 0
    assert stats['py_classes'] > 0


def test_blog_tab_post_page_and_feed(client):
    resp = client.get('/')
    assert b'data-vcard-tab="blog"' in resp.data
    assert b'Interesting Links' in resp.data
    assert b'Pinned' in resp.data
    post = client.get('/blog/interesting-links/')
    assert post.status_code == 200
    assert b'Interesting Links' in post.data
    assert b'A running list of links' in post.data
    assert client.get('/blog/no-such-post/').status_code == 404
    feed = client.get('/feed.xml')
    assert feed.status_code == 200
    assert feed.headers['Content-Type'].startswith('application/rss+xml')
    assert b'<rss' in feed.data
    assert b'https://justinlyons.dev/blog/interesting-links/' in feed.data
    retro = client.get('/retro/')
    assert b'data-vcard-tab="blog"' not in retro.data


def test_blog_tag_page_lists_only_matching_posts(client):
    # gig-work is shared by two published posts (GigSmart, iSecretShop).
    resp = client.get('/blog/tag/gig-work/')
    assert resp.status_code == 200
    assert b'Posts tagged' in resp.data
    assert b'GigSmart Explained' in resp.data
    assert b'iSecretShop Explained' in resp.data
    assert b'Choosing a Password Manager' not in resp.data
    assert b'2 posts' in resp.data
    # The passwords tag is now shared by two posts (password manager,
    # locked-out-of-Windows recovery).
    passwords = client.get('/blog/tag/passwords/')
    assert passwords.status_code == 200
    assert b'Choosing a Password Manager' in passwords.data
    assert b'Locked Out of Windows' in passwords.data
    assert b'2 posts' in passwords.data
    # windows is shared by two posts since the DMA post joined the
    # locked-out-of-Windows recovery post.
    windows = client.get('/blog/tag/windows/')
    assert windows.status_code == 200
    assert b'Locked Out of Windows' in windows.data
    assert b'Windows in Europe vs. Windows in the US' in windows.data
    assert b'2 posts' in windows.data
    # A single-post tag still renders, with the singular count.
    single = client.get('/blog/tag/dma/')
    assert single.status_code == 200
    assert b'Windows in Europe vs. Windows in the US' in single.data
    assert b'1 post' in single.data
    assert b'2 posts' not in single.data
    assert client.get('/blog/tag/no-such-tag/').status_code == 404


def test_blog_tab_has_search_sort_and_tag_filters(client):
    resp = client.get('/')
    assert resp.status_code == 200
    html = resp.data.decode()
    assert 'id="blog-search"' in html
    assert 'placeholder="Search posts..."' in html
    assert 'id="blog-sort"' in html
    assert '<option value="newest" selected>Newest</option>' in html
    assert '<option value="oldest">Oldest</option>' in html
    assert '<option value="title">Title A' in html
    # All pill leads with the total; pills carry counts, most-used first.
    assert '>All <span class="lang-count">35</span>' in html
    assert '>gig-work <span class="lang-count">2</span>' in html
    assert 'data-blog-tag="far"' in html
    # Single-post tags start hidden behind the More tags toggle;
    # multi-post tags stay visible. far is a singleton, gig-work is not.
    assert 'class="language-filter-btn blog-tag-single" data-blog-tag="far"' in html
    assert 'aria-pressed="false" hidden>far' in html
    assert 'class="language-filter-btn" data-blog-tag="gig-work"' in html
    assert 'id="blog-tags-more"' in html
    assert 'aria-expanded="false"' in html
    # Items carry the data the filter reads; the filter script loads.
    assert 'data-blog-date="2026-11-25"' in html
    assert 'data-blog-pinned="true"' in html
    assert 'id="blog-no-results"' in html
    assert re.search(r'js/blog\.js\?v=[0-9a-f]{8}', html)  # content-hash bust


def test_seo_privacy_quick_wins(client):
    home = client.get('/').data.decode()
    assert 'name="theme-color"' in home
    assert 'name="referrer" content="strict-origin-when-cross-origin"' in home
    assert 'rel="manifest"' in home
    post = client.get('/blog/interesting-links/').data.decode()
    assert '"@type": "BlogPosting"' in post
    assert client.get('/site.webmanifest').status_code == 200
    sec = client.get('/.well-known/security.txt')
    assert sec.status_code == 200
    assert b'Contact:' in sec.data


def test_blog_board_index_lists_every_post(client):
    resp = client.get('/blog/')
    assert resp.status_code == 200
    html = resp.data.decode()
    assert html.count('class="reader-note"') == 35
    assert 'The Blog' in html
    assert '113 links' in html  # card snippet renders
    home = client.get('/').data.decode()
    assert 'Blog board' in home
    assert 'id="reader-search"' in html
    assert 'data-tag="virginia"' in html
    assert '/blog/tag/' not in html  # tags filter in place, no view jump


def test_blog_post_image_front_matter_renders_everywhere(client, tmp_path):
    """image: drives board thumbnail, post hero, and og override.

    Posts without it keep the generic og-card and render no hero or
    thumbnail; a missing file or non-/static/ path fails the loader.
    """
    from config.blog import SITE_URL, load_posts, related_posts

    posts = load_posts()
    with_image = [post for post in posts if post.image]
    without = [post for post in posts if not post.image]
    assert with_image and without
    for post in with_image:
        assert post.image.startswith('/static/')
        assert Path(post.image.lstrip('/')).is_file()

    board = client.get('/blog/').data.decode()
    assert board.count('class="reader-thumb"') == len(with_image)
    for post in with_image:
        assert f'<img src="{post.image}"' in board

    home = client.get('/').data.decode()
    assert home.count('class="blog-item-thumb"') == len(with_image)

    tag = with_image[0].tags[0]
    tag_page = client.get(f'/blog/tag/{tag}/').data.decode()
    tagged_imaged = [post for post in with_image if tag in post.tags]
    assert tag_page.count('class="blog-item-thumb"') == len(tagged_imaged)

    host = next(post for post in posts if any(other.image for other in related_posts(post)))
    host_page = client.get(host.url_path).data.decode()
    related_section = host_page.split('blog-related', 1)[1]
    imaged_related = [other for other in related_posts(host) if other.image]
    assert related_section.count('class="blog-item-thumb"') == len(imaged_related)
    for other in imaged_related:
        assert f'class="blog-item-thumb" src="{other.image}"' in related_section

    hero_post = with_image[0]
    page = client.get(hero_post.url_path).data.decode()
    assert f'class="blog-post-hero" src="{hero_post.image}"' in page
    assert f'property="og:image" content="{SITE_URL}{hero_post.image}"' in page
    assert f'name="twitter:image" content="{SITE_URL}{hero_post.image}"' in page
    assert 'og-card.png' not in page

    plain = client.get(without[0].url_path).data.decode()
    assert 'blog-post-hero' not in plain
    assert f'property="og:image" content="{SITE_URL}/static/images/og-card.png"' in plain

    bad = tmp_path / 'bad.md'
    bad.write_text(
        '---\ntitle: Bad\nslug: bad\ndate: 2026-01-01\nsummary: B.\n'
        'image: /static/images/no-such-file.png\n---\n\nBody.\n',
        encoding='utf-8',
    )
    with pytest.raises(ValueError, match='image file does not exist'):
        load_posts(tmp_path)
    bad.write_text(
        '---\ntitle: Bad\nslug: bad\ndate: 2026-01-01\nsummary: B.\n'
        'image: https://example.com/x.png\n---\n\nBody.\n',
        encoding='utf-8',
    )
    with pytest.raises(ValueError, match='image must be a /static/ path'):
        load_posts(tmp_path)


def test_interesting_links_accordion_first_section_open(client):
    resp = client.get('/blog/interesting-links/')
    assert resp.status_code == 200
    html = resp.data.decode()
    assert html.count('class="links-accordion"') == 7
    assert html.count('class="links-accordion" open') == 1
    assert 'Development Tools &amp; References' in html
    assert re.search(r'vcard\.css\?v=[0-9a-f]{8}', html)  # content-hash bust


def test_blog_tag_pills_are_links_on_homepage_and_post_pages(client):
    resp = client.get('/')
    assert b'href="/blog/tag/gig-work/"' in resp.data
    assert b'href="/blog/tag/passwords/"' in resp.data
    post = client.get('/blog/choosing-a-password-manager/')
    assert post.status_code == 200
    assert b'href="/blog/tag/passwords/"' in post.data
    # Linked pills keep the badge look and get a hover state.
    css = client.get('/static/css/vcard.css').data.decode()
    assert '.blog-tags a.badge-theme' in css
    assert '.blog-tags a.badge-theme:hover' in css


def test_blog_tag_helpers_are_sorted_and_deduplicated():
    from config.blog import all_tags, posts_for_tag, tag_url_path

    tags = all_tags()
    assert tags == sorted(tags)
    assert len(tags) == len(set(tags))
    assert 'gig-work' in tags
    assert [p.slug for p in posts_for_tag('gig-work')] == [
        'gigsmart-explained-what-it-is-and-how-to-use-it',
        'isecretshop-explained-what-it-is-and-how-it-works',
    ]
    assert posts_for_tag('no-such-tag') == []
    assert tag_url_path('gmail') == '/blog/tag/gmail/'


def test_blog_tag_counts_are_sorted_by_count_then_name():
    from datetime import date

    from config.blog import Post, tag_counts

    def post(slug, tags):
        return Post(slug=slug, title=slug, date=date(2026, 11, 25), summary='x', tags=tags)

    # Most-used first, ties broken by name; an untagged post adds nothing.
    assert tag_counts([post('a', ['gig-work', 'far']), post('b', ['gig-work']), post('c', [])]) == [
        ('gig-work', 2),
        ('far', 1),
    ]
    assert tag_counts([]) == []


def test_blog_related_posts_by_tag(client):
    # GigSmart and iSecretShop share gig-work, so each links the other —
    # and never itself.
    gig = client.get('/blog/gigsmart-explained-what-it-is-and-how-to-use-it/')
    assert gig.status_code == 200
    assert b'Related posts' in gig.data
    assert b'iSecretShop Explained' in gig.data
    assert b'href="/blog/isecretshop-explained-what-it-is-and-how-it-works/"' in gig.data
    secret = client.get('/blog/isecretshop-explained-what-it-is-and-how-it-works/')
    assert b'GigSmart Explained' in secret.data
    # The password-manager post shares the security tag with the
    # Discord post, so it now links that one as related.
    passwords = client.get('/blog/choosing-a-password-manager/')
    assert passwords.status_code == 200
    assert b'Related posts' in passwords.data
    assert b'Securing Discord' in passwords.data
    assert b'href="/blog/securing-discord/"' in passwords.data
    # The vCard post shares no tag with anything, so the section stays
    # hidden rather than showing an empty heading.
    vcard = client.get('/blog/vcard-explained-by-building-one/')
    assert vcard.status_code == 200
    assert b'Related posts' not in vcard.data


def test_blog_related_posts_rank_by_shared_tag_count():
    from datetime import date

    from config.blog import Post, related_posts

    def post(slug, tags, day):
        return Post(
            slug=slug,
            title=slug,
            date=date(2026, 11, day),
            summary='x',
            tags=tags,
        )

    current = post('current', ['a', 'b'], 10)
    one_tag = post('one-tag', ['a'], 20)
    two_tags = post('two-tags', ['a', 'b'], 1)
    unrelated = post('unrelated', ['c'], 25)
    assert [p.slug for p in related_posts(current, [current, one_tag, two_tags, unrelated])] == [
        'two-tags',
        'one-tag',
    ]
    assert related_posts(post('lonely', [], 10), [current, one_tag]) == []
    assert related_posts(current, [current, one_tag, two_tags], limit=1) == [two_tags]


def test_blog_orphan_posts_are_deliberately_allowlisted():
    """Every post either cross-links or is on the orphan allowlist.

    Related posts come from shared tags, so a new post whose tags are
    all new ships with no Related section and no way in from other
    posts. This fails until the author either gives the post a tag
    shared with a sibling post or adds it here deliberately — a new
    orphan can never slip in silently. Related links are reciprocal
    by construction (shared tags), and this asserts that too.
    """
    from config.blog import load_posts, posts_without_related, related_posts

    posts = load_posts()
    # Standalone topics with no sibling post yet: the bookmarks list
    # (untagged by design), the vCard explainer, the Dead as Disco
    # alternatives, the FAR overhaul, the Gmail Purchases post, the
    # subtitle-format history, the OpenSCAD history, and the Jira
    # configuration worked example (its
    # jira/agile/project-management tags are singletons until a second
    # project-management post exists; the skill modals link to it
    # directly, so it is not unreachable). The two
    # Virginia money posts share the virginia tag, so neither is an
    # orphan. The two microSD recovery posts share
    # tags, so neither is an orphan; the GoDaddy and Bambu posts
    # share consumer-rights, so neither is an orphan either. The
    # Stargate and MCU watch orders share the watch-order tag.
    allowlisted = {
        'interesting-links',
        'vcard-explained-by-building-one',
        'dead-as-disco-alternatives-xbox-android',
        'far-overhaul-explained',
        'gmail-purchases-category-marketing',
        'subtitle-and-caption-formats-history',
        'openscad-history-and-modern-usage',
        'configuring-jira-one-project-four-views',
    }
    orphans = {post.slug for post in posts_without_related(posts)}
    assert orphans == allowlisted, f'orphan posts changed: {sorted(orphans)}'
    by_slug = {post.slug: post for post in posts}
    for post in posts:
        for other in related_posts(post, posts):
            assert post in related_posts(other, posts), (
                f'{post.slug} lists {other.slug} but not vice versa'
            )
    assert by_slug['securing-discord'] not in posts_without_related(posts)


def test_blog_tab_hidden_with_no_posts(client, tmp_path, monkeypatch):
    monkeypatch.setattr('config.blog.POSTS_DIR', tmp_path)
    resp = client.get('/')
    assert b'data-vcard-tab="blog"' not in resp.data
    assert b'vcard-blog' not in resp.data


def test_glossary_covers_every_tool_pill():
    from config.projects import ABOUT_ME, GLOSSARY

    pills = [tool for group in ABOUT_ME.tool_groups for tool in group.tools]
    assert len(pills) == 39
    assert set(GLOSSARY) == set(pills)
    for term, entry in GLOSSARY.items():
        assert entry.definition.strip(), term
        assert entry.url is None or entry.url.startswith('https://'), term
    assert GLOSSARY['Team Building'].url is None
    assert GLOSSARY['Mentorship'].url is None


def test_glossary_icons_are_vendored_files(client):
    from config.projects import GLOSSARY

    icons_dir = Path(__file__).parent.parent / 'static' / 'vendor' / 'simple-icons'
    referenced = {entry.icon for entry in GLOSSARY.values() if entry.icon}
    assert len(referenced) == 28
    for slug in referenced:
        assert (icons_dir / f'{slug}.svg').is_file(), slug
    # No orphan vendored icons, and no external icon URLs in the data.
    assert {p.stem for p in icons_dir.glob('*.svg')} == referenced
    resp = client.get('/')
    assert b'/static/vendor/simple-icons/git.svg?v=' in resp.data
    assert b'cdn.simpleicons.org' not in resp.data
    # Terms with no Simple Icons brand mark stay text-only.
    for term in (
        'Team Building',
        'Mentorship',
        'Agile',
        'Project Management',
        'LightGBM',
        'PowerShell',
    ):
        assert GLOSSARY[term].icon is None, term


def test_glossary_modal_rendered_on_homepage_and_post_pages(client):
    resp = client.get('/')
    assert b'id="glossary-modal"' in resp.data
    assert b'data-glossary-term="Swift"' in resp.data
    assert b'data-glossary-term="Team Building"' in resp.data
    assert b'https://www.swift.org/' in resp.data
    # tojson escapes the apostrophe as \u0027; match the unescaped part.
    assert b'programming language for iOS' in resp.data
    assert b'glossary-hint' in resp.data
    assert b'glossary-modal.js' in resp.data
    # Service demo labels ride along in GLOSSARY_DATA so the modal can
    # point a skill at the services whose demos use it.
    assert b'services: [{' in resp.data
    assert b'workspace-monitor' in resp.data
    post = client.get('/blog/interesting-links/')
    assert b'id="glossary-modal"' in post.data
    assert b'glossary-modal.js' in post.data
    retro = client.get('/retro/')
    assert b'glossary-modal' not in retro.data
    assert b'data-glossary-term' not in retro.data


def test_glossary_stats_line_is_github_only_and_dated(client):
    """Only GitHub carries a stats line, dated, reaching both pages."""
    from config.projects import GLOSSARY, ROLE_DEFINITIONS

    with_stats = {term for term, entry in GLOSSARY.items() if entry.stats}
    assert with_stats == {'GitHub'}
    stats = GLOSSARY['GitHub'].stats
    assert '125 public repos' in stats
    assert '57 live sites' in stats
    assert '(Dec 2026)' in stats
    assert all(entry.stats is None for entry in ROLE_DEFINITIONS.values())
    home = client.get('/').data.decode()
    assert '125 public repos' in home
    post = client.get('/blog/interesting-links/').data.decode()
    assert '125 public repos' in post


def test_glossary_detail_is_agile_principles_only(client):
    """Only Agile carries modal detail: the 12 Principles, attributed.

    Title, items, attribution, and source link are set together or
    not at all; the source is the Manifesto principles page; no item
    carries an em dash or the source text's double hyphens; and the
    data reaches the homepage and blog pages, where the modal
    renders.
    """
    from config.projects import GLOSSARY, ROLE_DEFINITIONS

    with_detail = {term for term, entry in GLOSSARY.items() if entry.detail_items}
    assert with_detail == {'Agile'}
    agile = GLOSSARY['Agile']
    assert agile.detail_title == 'The 12 Principles behind the Agile Manifesto'
    assert len(agile.detail_items) == 12
    assert agile.detail_items[0].startswith('Our highest priority')
    assert 'amount of work not done' in agile.detail_items[9]
    assert 'Agile Manifesto authors' in agile.detail_attribution
    assert agile.detail_url == 'https://agilemanifesto.org/principles.html'
    for entry in list(GLOSSARY.values()) + list(ROLE_DEFINITIONS.values()):
        assert bool(entry.detail_items) == bool(entry.detail_title)
        assert bool(entry.detail_items) == bool(entry.detail_attribution)
        assert bool(entry.detail_url) == bool(entry.detail_url_label)
        for item in entry.detail_items:
            assert '\u2014' not in item
            assert '--' not in item
    for route in ('/', '/blog/configuring-jira-one-project-four-views/'):
        resp = client.get(route)
        assert resp.status_code == 200, route
        assert b'detailItems' in resp.data, route
        assert b'agilemanifesto.org/principles.html' in resp.data, route


def test_modal_linkouts_carry_destination_tooltip():
    """Every modal link-out names its destination in a custom tooltip.

    Scans the modal templates and the JS that renders modal content:
    each target=_blank anchor must carry data-destination (the CSS
    bubble), except the glossary related pills, whose span tooltip
    appends the destination, and the exit dialog Continue link,
    whose destination is set in JS from the clicked link. No native
    title tooltips anywhere in these files.
    """
    import re
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    files = [
        'templates/_location_modal.html',
        'templates/_vcard_modal.html',
        'templates/_vcard_sidebar.html',
        'static/glossary-modal.js',
        'static/js/services.js',
        'static/js/repo-modal.js',
        'static/js/readme-md.js',
    ]
    for rel in files:
        text = (root / rel).read_text()
        for tag in re.findall(r'<a [^>]*target="_blank"[^>]*>', text):
            if 'data-destination' in tag:
                continue
            # Glossary related pill: destination in its span tooltip.
            if 'vcard-tooltip-wrap' in text[max(0, text.index(tag) - 60) : text.index(tag)]:
                continue
            # Exit Continue: destination set in exit-dialog.js.
            if 'exit-modal-continue' in tag:
                continue
            raise AssertionError(f'{rel}: link-out without destination: {tag[:120]}')
    exit_js = (root / 'static/js/exit-dialog.js').read_text()
    assert 'dataset.destination' in exit_js
    glossary_js = (root / 'static/glossary-modal.js').read_text()
    assert 'glossaryDestination(' in glossary_js.split('vcard-tooltip--above')[1][:400]


def test_glossary_worked_example_links_resolve_to_a_post(client):
    """Only Jira, Agile, and Project Management carry an example link.

    Those three have no matching repos for the modal's "See it in use"
    row, so the worked-example post is their evidence. The example URL
    must resolve to a real post slug (a renamed post breaks this test,
    not the modal), label and URL are set together, roles carry none,
    and the data reaches both the homepage and blog pages, since the
    modal renders on both.
    """
    from config.blog import load_posts
    from config.projects import GLOSSARY, ROLE_DEFINITIONS

    expected = {'Jira', 'Agile', 'Project Management'}
    with_example = {term for term, entry in GLOSSARY.items() if entry.example_url}
    assert with_example == expected
    slugs = {post.slug for post in load_posts()}
    for term in expected:
        entry = GLOSSARY[term]
        assert entry.example_label, term
        assert entry.example_url.startswith('/blog/'), term
        assert entry.example_url.endswith('/'), term
        assert entry.example_url.removeprefix('/blog/').removesuffix('/') in slugs, term
    for term, entry in GLOSSARY.items():
        assert bool(entry.example_url) == bool(entry.example_label), term
    assert all(entry.example_url is None for entry in ROLE_DEFINITIONS.values())
    for route in ('/', '/blog/configuring-jira-one-project-four-views/'):
        resp = client.get(route)
        assert resp.status_code == 200, route
        assert b'exampleUrl' in resp.data, route
        assert b'/blog/configuring-jira-one-project-four-views/' in resp.data, route
        assert b'Worked example: one project, four views' in resp.data, route


def test_jira_worked_example_figures_share_one_dataset():
    """The four figures in the Jira post describe the same 15 issues.

    List shows all 15, Board the 12 sprint issues, Calendar the 11
    open dated sprint issues, and Timeline names only dependency keys
    from the same set. A hand edit to one figure that drifts from the
    others fails here. The honesty framing is pinned too: anonymized
    composite, generalized to protect client confidentiality.
    """
    from config.blog import load_posts

    post = next(p for p in load_posts() if p.slug == 'configuring-jira-one-project-four-views')
    figures = re.findall(r'<figure class="jira-figure">(.*?)</figure>', post.html, re.DOTALL)
    assert len(figures) == 4
    keys = [set(re.findall(r'HVIT-[0-9]+', figure)) for figure in figures]
    all_keys = {f'HVIT-{n}' for n in range(101, 116)}
    backlog = {'HVIT-113', 'HVIT-114', 'HVIT-115'}
    assert keys[0] == all_keys
    assert keys[1] == all_keys - backlog
    assert keys[2] == all_keys - backlog - {'HVIT-106'}
    assert keys[3] <= all_keys
    assert 'anonymized composite' in post.html
    assert 'generalized to protect client confidentiality' in post.html
    assert 'fictionalized' in post.html


def test_location_modal_rendered_on_homepage_and_post_pages(client):
    resp = client.get('/')
    assert b'id="location-modal-open"' in resp.data
    assert b'id="location-modal"' in resp.data
    assert b'location-modal.js' in resp.data
    assert b'maps.google.com/maps?q=Fredericksburg' in resp.data
    assert b'google.com/maps/search/?api=1' in resp.data
    for title in (
        b'The birth of the power chord',
        b'The blueprint for the First Amendment',
        b'The first Civil Rights stop',
        b'A massive crossing to freedom',
        b'Royal street names',
        b'The true Washington home',
        b'19th-century big data',
        b'The hydroelectric shift',
        b'The mystery tunnels',
        b'The local maker hub',
        b'The 2026 arcade expansion',
    ):
        assert title in resp.data
    # The sidebar entry is a button now, not plain text.
    assert b'<i class="bi bi-geo-alt"></i> Fredericksburg, VA</li>' not in resp.data
    post = client.get('/blog/interesting-links/')
    assert b'id="location-modal"' in post.data
    assert b'location-modal.js' in post.data
    retro = client.get('/retro/')
    assert b'location-modal' not in retro.data
    assert b'location-modal-open' not in retro.data


def test_location_facts_carousel_controls(client):
    resp = client.get('/')
    assert b'id="location-track"' in resp.data
    assert b'class="location-carousel-viewport"' in resp.data
    assert b'id="location-fact-prev"' in resp.data
    assert b'id="location-fact-next"' in resp.data
    assert b'Fact 1 of 11' in resp.data
    assert resp.data.count(b'class="location-slide"') == 11
    assert b'id="location-fact-status"' in resp.data
    script = client.get('/static/location-modal.js')
    assert b'nextFactIndex' in script.data
    assert b'prevFactIndex' in script.data


def test_location_facts_shape(client):
    from config.projects import LOCATION_FACTS

    assert len(LOCATION_FACTS) == 11
    for fact in LOCATION_FACTS:
        assert fact['title'].strip()
        assert fact['body'].strip()


def test_role_definition_modals_use_approved_wording(client):
    from config.projects import ABOUT_ME, ROLE_DEFINITIONS

    assert set(ROLE_DEFINITIONS) == set(ABOUT_ME.badges)
    assert ROLE_DEFINITIONS['IT Manager'].definition.startswith(
        "Directs an organization's IT infrastructure"
    )
    assert 'At Millennium Partners' in ROLE_DEFINITIONS['IT Manager'].definition
    assert 'GSA pricing and vendor data' in ROLE_DEFINITIONS['Automation Engineer'].definition
    assert 'Flask and Jinja2' in ROLE_DEFINITIONS['Full-Stack Developer'].definition
    for entry in ROLE_DEFINITIONS.values():
        assert entry.definition.strip()
        assert entry.url is None
    for page in ('/', '/blog/interesting-links/'):
        resp = client.get(page)
        for badge in ABOUT_ME.badges:
            assert f'data-glossary-term="{badge}"'.encode() in resp.data
        assert b'Directs an organization' in resp.data


def test_face_stretch_play_modal_is_gone(client):
    # The ten-rapid-clicks face-stretch egg and its play modal were
    # removed 2026-11-22; the base five-click quip egg stays. Assert
    # the modal, its markup, its stretch math and its styles are all
    # gone from the homepage and the blog post pages, while the base
    # egg (button, bubble) is still there.
    for path in ('/', '/blog/interesting-links/'):
        resp = client.get(path)
        assert b'avatar-play-modal' not in resp.data
        assert b'avatar-play-photo' not in resp.data
        assert b'Drag the photo to stretch it' not in resp.data
        assert b'id="avatar-easter-egg"' not in resp.data
    css = client.get('/static/css/vcard.css').data.decode()
    assert '.avatar-play-photo' not in css
    assert '.avatar-play-card' not in css


def test_sidebar_and_retro_use_role_pills_not_a_title_line(client):
    resp = client.get('/')
    assert b'class="vcard-title"' not in resp.data
    # Scoped to the sidebar: the vCard modal legitimately carries the
    # joined roles as data (its TITLE field, checkbox value, and
    # preview), which is a contact-file value, not a displayed title
    # line. A title line in the sidebar itself is still forbidden.
    sidebar = resp.data.split(b'<aside class="vcard-sidebar" id="vcard-sidebar">', 1)[1].split(
        b'</aside>', 1
    )[0]
    assert b'IT Manager | Automation' not in sidebar
    # Role pills, in order, in the sidebar; the first takes the primary
    # badge style. The degree stays in the About bio, not in a pill.
    # The pills are buttons that open definition modals.
    assert b'>IT Manager</button>' in resp.data
    assert b'>Automation Engineer</button>' in resp.data
    assert b'>Full-Stack Developer</button>' in resp.data
    assert b'>AS &amp; BS in CS</span>' not in resp.data
    retro = client.get('/retro/')
    assert retro.status_code == 200
    assert b'IT Manager | Automation' not in retro.data
    assert b'>IT Manager</span>' in retro.data
    assert b'>Automation Engineer</span>' in retro.data
    assert b'>Full-Stack Developer</span>' in retro.data
    assert b'<p>Fredericksburg, VA</p>' in retro.data


def test_sidebar_social_row_has_myspace_button(client):
    resp = client.get('/')
    assert b'View Projects' not in resp.data
    # The 'My' Space text button and its tooltip are gone: retro mode is
    # a social-row icon now (the logo's three avatars), opening a modal.
    assert b"'My' Space" not in resp.data
    assert b'id="retro-tooltip"' not in resp.data
    assert b'id="myspace-modal-open"' in resp.data
    assert b'id="myspace-modal"' in resp.data
    assert b'class="vcard-social"' in resp.data
    assert b'aria-label="GitHub"' in resp.data
    assert b'aria-label="LinkedIn"' in resp.data
    assert b'aria-label="Email"' in resp.data
    assert b'Save contact' in resp.data
    assert b'justin-lyons.vcf' in resp.data
    css = client.get('/static/css/vcard.css').data.decode()
    assert '.vcard-tooltip' in css
    assert '.vcard-social' in css
    assert '.vcard-small' not in css


def test_theme_toggle_in_topbar_not_sidebar(client):
    resp = client.get('/')
    assert b'class="vcard-topbar"' in resp.data
    assert b'id="theme-toggle"' in resp.data
    assert b'class="vcard-theme-toggle"' in resp.data
    assert b'aria-describedby="theme-tooltip"' in resp.data
    assert b'id="theme-tooltip"' in resp.data
    assert b'Theme: Light / Dark / Auto' in resp.data
    # Light/Dark/Auto picker: menu button plus three radio items,
    # Auto checked by default (it follows the OS).
    assert b'aria-haspopup="menu"' in resp.data
    for mode in (b'light', b'dark', b'auto'):
        assert b'data-theme-mode="' + mode + b'"' in resp.data
    assert b'aria-checked="true" data-theme-mode="auto"' in resp.data
    assert b'data-theme-mode="auto"' in resp.data.split(b'<html', 1)[1].split(b'>', 1)[0]
    # The toggle moved out of the sidebar into the topbar: the aside
    # must not contain it, and the topbar must.
    sidebar = resp.data.split(b'<aside class="vcard-sidebar" id="vcard-sidebar">', 1)[1].split(
        b'</aside>', 1
    )[0]
    assert b'id="theme-toggle"' not in sidebar
    topbar = resp.data.split(b'class="vcard-topbar"', 1)[1].split(b'</div>', 1)[0]
    assert b'id="theme-toggle"' in topbar
    # The blog post and tag pages carry the same topbar toggle.
    post = client.get('/blog/interesting-links/')
    assert b'class="vcard-topbar"' in post.data
    assert b'id="theme-toggle"' in post.data
    tag = client.get('/blog/tag/gig-work/')
    assert b'class="vcard-topbar"' in tag.data
    assert b'id="theme-toggle"' in tag.data
    # The 404 page (base.html nav) carries the same picker.
    missing = client.get('/no-such-page/')
    assert missing.status_code == 404
    assert b'id="theme-toggle"' in missing.data
    assert b'aria-checked="true" data-theme-mode="auto"' in missing.data


def test_sidebar_is_collapsible_with_contact_force_open(client):
    # The contact card collapses to a slim rail and re-opens from it;
    # the Contact tab forces it open. No persistence: every load starts
    # expanded, so a first-time visitor always sees the card.
    home = client.get('/')
    assert b'class="vcard-layout"' in home.data
    assert b'class="vcard-layout sidebar-collapsed"' not in home.data
    assert b'<aside class="vcard-sidebar" id="vcard-sidebar">' in home.data
    assert b'id="sidebar-hamburger"' in home.data
    assert b'id="sidebar-expand"' in home.data
    assert b'id="sidebar-cv"' in home.data
    assert b'aria-controls="vcard-sidebar"' in home.data
    assert b'aria-expanded="true"' in home.data
    assert b'js/sidebar.js' in home.data
    # The same shared sidebar (and toggle) renders on post and tag pages.
    post = client.get('/blog/interesting-links/')
    assert b'id="sidebar-hamburger"' in post.data
    assert b'id="sidebar-expand"' in post.data
    assert b'js/sidebar.js' in post.data
    tag = client.get('/blog/tag/gig-work/')
    assert b'id="sidebar-hamburger"' in tag.data
    assert b'id="sidebar-expand"' in tag.data
    sidebar_js = client.get('/static/js/sidebar.js').data.decode()
    assert 'sidebar-collapsed' in sidebar_js
    assert 'shouldForceExpandOnTab' in sidebar_js
    assert 'expandSidebar' in sidebar_js
    # No auto-collapse (2026-12-13): the user decides via hamburger
    # or avatar click; no scroll listener, no force-expand on tabs.
    assert 'user decides' in sidebar_js
    assert "addEventListener('scroll'" not in sidebar_js
    tabs_js = client.get('/static/js/tabs.js').data.decode()
    assert 'shouldForceExpandOnTab' in tabs_js
    assert 'expandSidebar()' in tabs_js
    # Mobile nav taps scroll past the stacked contact card to the
    # content; only the click handlers opt in, so hash loads and
    # back/forward keep the browser's own scroll handling.
    assert tabs_js.count('scrollToContent: true') == 2
    assert '(max-width: 800px)' in tabs_js
    assert 'prefers-reduced-motion: reduce' in tabs_js
    css = client.get('/static/css/vcard.css').data.decode()
    assert '.vcard-layout.sidebar-collapsed {' in css
    assert '.vcard-layout.sidebar-collapsed .vcard-sidebar {' in css
    assert '.vcard-sidebar-collapse {' in css
    # Mobile: the card collapses upward, so both chevrons rotate to
    # point up/down and the expand chevron anchors right.
    assert '.vcard-sidebar-collapse .bi-chevron-left,' in css
    assert '.vcard-sidebar-expand .bi-chevron-right {' in css
    assert 'transform: rotate(90deg)' in css
    assert '.vcard-layout.sidebar-collapsed .vcard-sidebar-expand .bi-chevron-right {' in css
    # Collapse/expand eases instead of snapping: the layout
    # transitions grid-template-columns (0.2s), the collapsed column
    # is a fixed 58px so the values interpolate, the sidebar clips
    # its content to its box while the column animates, and reduced
    # motion turns the transition off.
    layout_rule = css.split('.vcard-layout {', 1)[1].split('}', 1)[0]
    assert 'transition: grid-template-columns 0.2s ease' in layout_rule
    collapsed_rule = css.split('.vcard-layout.sidebar-collapsed {', 1)[1].split('}', 1)[0]
    assert 'grid-template-columns: 58px minmax(0, 1fr)' in collapsed_rule
    sidebar_rule = css.split('\n.vcard-sidebar {', 1)[1].split('}', 1)[0]
    assert 'overflow: hidden' in sidebar_rule
    # Mobile: the sidebar is relative (to anchor the collapse button),
    # so the desktop top: 20px sticky threshold must be cleared — under
    # relative it is a real 20px offset that eats the grid gap exactly.
    mobile = css.split('@media (max-width: 800px)', 1)[1]
    mobile_sidebar = mobile.split('.vcard-sidebar {', 1)[1].split('}', 1)[0]
    assert 'position: relative' in mobile_sidebar
    assert 'top: auto' in mobile_sidebar
    # The CV tab's selected state lives on the sidebar link, not a
    # nav button, so it gets the same active treatment as a selected
    # tab (primary color, border, tinted background).
    sidebar_link = css.split('#sidebar-cv[aria-current="true"] {', 1)[1].split('}', 1)[0]
    assert 'color: var(--primary-color)' in sidebar_link
    assert 'border-color: var(--primary-color)' in sidebar_link
    assert 'background: var(--accent-color-alpha)' in sidebar_link
    assert re.search(r'\.vcard-layout \{\s+transition: none;', css)


def test_vcard_tabs_nav_carries_no_background_or_padding(client):
    # Regression (2026-11-28): base.css had a bare `nav` rule that painted
    # the tab bars with --header-bg (#333 in light mode) and padded them
    # 1rem, because the tab bars are <nav> elements too. The pill's
    # background and padding live on .vcard-topbar now; the nav inside
    # carries none of its own, and the 404 rules are scoped to its id.
    css = client.get('/static/css/vcard.css').data.decode()
    tabs_rule = css.split('.vcard-tabs {', 1)[1].split('}', 1)[0]
    assert 'background: none' in tabs_rule
    assert 'padding: 0' in tabs_rule
    base = client.get('/static/css/base.css').data.decode()
    assert '\nnav {' not in base
    assert '#main-navbar {' in base


def test_myspace_modal_present_with_retro_link(client):
    resp = client.get('/')
    assert b'id="myspace-modal"' in resp.data
    assert b'MySpace-style skin' in resp.data
    assert b'No autoplay music, no fake friends, no flashing' in resp.data
    assert b'href="/retro/"' in resp.data
    assert b'Visit retro mode' in resp.data
    # The sidebar — and so the modal — is shared by the blog post and
    # tag pages too.
    post = client.get('/blog/interesting-links/')
    assert b'id="myspace-modal"' in post.data
    tag = client.get('/blog/tag/gig-work/')
    assert b'id="myspace-modal"' in tag.data


def test_repo_card_footer_anchors_github_button_and_socials_centered(client):
    # Card markup is rendered by the extracted grid module, not inline.
    projects_js = client.get('/static/js/projects.js').data
    assert b'repo-card-tags' in projects_js
    assert b'repo-card-actions' in projects_js
    css = client.get('/static/css/vcard.css').data.decode()
    assert '.repo-card-actions' in css
    assert 'margin-left: auto' in css
    social_block = css.split('.vcard-social')[1].split('}')[0]
    assert 'justify-content: center' in social_block


def test_repo_card_pills_are_filter_buttons_with_hover_states(client):
    # The topic/language pills on a card are buttons that filter the
    # grid (see the card-pills section in static/js/projects.js), and
    # the card's buttons get a primary-colour hover so the hovered
    # control is unmistakable on a dark card.
    projects_js = client.get('/static/js/projects.js').data
    assert b'data-repo-topic' in projects_js
    assert b'data-repo-language' in projects_js
    assert b'toggleSearchQuery' in projects_js
    assert b'toggleLanguageFilter' in projects_js
    css = client.get('/static/css/vcard.css').data.decode()
    assert '.vcard-layout .repo-btn:hover' in css
    hover = css.split('.vcard-layout .repo-btn:hover')[1].split('}')[0]
    assert 'color: var(--primary-color)' in hover
    assert 'border-color: var(--primary-color)' in hover
    assert '.repo-card-tags button.badge-theme:hover' in css
    assert '.repo-card-tags button.badge-theme.active' in css
    assert '.repo-card-tags button.badge-theme:focus-visible' in css


def test_projects_single_grid_with_expand_control(client):
    resp = client.get('/')
    # One grid showing the full inventory, no view toggle: the first
    # 10 show, the expand control reveals the rest.
    assert b'id="projects-grid"' in resp.data
    assert b'id="projects-expand-btn"' in resp.data
    projects_js = client.get('/static/js/projects.js').data
    assert b'PROJECTS_INITIAL_COUNT = 10' in projects_js
    assert b'toggleProjectsView' not in resp.data
    assert b'id="recentBtn"' not in resp.data
    assert b'id="featuredBtn"' not in resp.data
    assert b'id="allBtn"' not in resp.data
    assert b'recent-projects' not in resp.data
    assert b'featured-projects' not in resp.data
    assert b'all-projects' not in resp.data
    # The About eyebrow repeated name + location; both already live in
    # the sidebar card, so the eyebrow is gone from the main card.
    assert b'Justin P. Lyons &mdash; Fredericksburg, VA' not in resp.data
    assert b'Justin P. Lyons' in resp.data
    assert b'Fredericksburg, VA' in resp.data


def test_homepage_projects_come_from_github_not_a_catalog(client):
    resp = client.get('/')
    assert b'projects-grid' in resp.data
    assert b'github.com/enonymous1?tab=repositories' in resp.data
    # No baked-in project routes remain on the homepage.
    assert b'gsa-mas-checklist' not in resp.data
    assert b'schedule-maker' not in resp.data


def test_services_tab_renders_six_services_with_ask_buttons(client):
    resp = client.get('/')
    assert b'data-vcard-tab="services"' in resp.data
    assert b'data-vcard-section="services"' in resp.data
    # The five services from the approved draft, each with an ask button.
    for name in (
        b'Automation &amp; data pipelines',
        b'Dashboards &amp; internal tools',
        b'Video library optimization',
        b'Google Sheets &amp; Apps Script tools',
        b'Custom websites &amp; web apps',
        b'Private, client-side tools',
    ):
        assert name in resp.data
    assert resp.data.count(b'data-service="') == 6
    # Demo links point at the real repos and live site.
    assert b'https://github.com/enonymous1/gsa-vendor-toolkit' in resp.data
    assert b'https://github.com/enonymous1/workspace-monitor' in resp.data
    assert b'https://github.com/enonymous1/video-optimizer-suite' in resp.data
    assert b'https://github.com/enonymous1/sheetcounter' in resp.data
    assert b'https://enonymous1.github.io/vcard-workbench/' in resp.data
    # The 208 dashboard and this site are text demos, not links.
    assert b'208 Variety Store dashboard' in resp.data
    # WhenWhere is a link-out card, not a service: no ask button for it.
    assert b'Drone light shows &amp; event production' in resp.data
    assert b'https://whenwhere.biz/' in resp.data
    assert b'data-service="Drone light shows' not in resp.data
    # Cards are selectable and open the demo modal; the WhenWhere
    # link-out card is not. Modal data is enriched server-side from
    # the repo snapshot and thumbnail map.
    assert resp.data.count(b'data-service-card="') == 6
    assert b'data-service-card="Drone light shows' not in resp.data
    assert b'id="service-modal"' in resp.data
    assert b'window.SERVICES_DATA' in resp.data
    assert b'images/project-thumbs/workspace-monitor' in resp.data
    assert b'js/services.js' in resp.data
    services_js = client.get('/static/js/services.js').data
    assert b'serviceAskText' in services_js
    assert b'id="contact-modal"' in resp.data
    assert b'closeContactModal' in services_js
    assert b"event.key === 'Escape'" in services_js
    # The blog post pages share the sidebar, not the Services tab.
    post = client.get('/blog/interesting-links/')
    assert b'data-vcard-section="services"' not in post.data


def test_contact_section_has_map_and_mailto_form(client):
    resp = client.get('/')
    # Map + form, like the demo's Contact card, instead of a second
    # copy of the sidebar's contact list. No phone or birthday fields:
    # those were the demo's fictional data, not Justin's.
    assert b'id="contact-form"' in resp.data
    assert b'js/contact.js' in resp.data
    contact_js = client.get('/static/js/contact.js').data
    assert b'buildContactMailto' in contact_js
    # No inline handler: the form submits through the module listener.
    assert b'onsubmit' not in resp.data
    # The site's own Open in Maps overlay is gone: the embed's own
    # place card already links to Maps, and the overlay sat on top of
    # it. The iframe itself stays. (The location modal keeps its own
    # Open in Maps action below its map — that one is not an overlay.)
    assert b'contact-map-link' not in resp.data
    assert b'maps.google.com/maps?q=Fredericksburg' in resp.data
    assert b'Send Message' in resp.data
    assert b'No contact form on purpose' not in resp.data
    # Visible labels name the fields (placeholder-only loses its
    # purpose once filled); icons sit inside the inputs, and the
    # email field carries help text.
    assert b'<label for="contact-name">Full name</label>' in resp.data
    assert b'<label for="contact-email">Email address</label>' in resp.data
    assert b'<label for="contact-message">Message</label>' in resp.data
    assert b'bi bi-person' in resp.data
    assert b'bi bi-envelope' in resp.data
    assert b'id="contact-email-help"' in resp.data
    # The contact list appears once, in the sidebar only.
    assert resp.data.count(b'class="vcard-contact"') == 1
    css = client.get('/static/css/vcard.css').data.decode()
    assert '.contact-map' in css
    assert '.contact-map-link' not in css
    assert '.contact-form' in css


def test_contact_vcf_download(client):
    # Built from the same config as the sidebar, so it cannot drift
    # from the page: same name, email, GitHub, LinkedIn, and site URL.
    resp = client.get('/justin-lyons.vcf')
    assert resp.status_code == 200
    assert resp.mimetype == 'text/vcard'
    assert 'attachment; filename="justin-lyons.vcf"' in resp.headers['Content-Disposition']
    body = resp.data.decode()
    assert body.startswith('BEGIN:VCARD\r\nVERSION:3.0\r\n')
    assert 'FN:Justin P. Lyons\r\n' in body
    assert 'N:Lyons;Justin;P.;;\r\n' in body
    assert 'TITLE:IT Manager | Automation Engineer | Full-Stack Developer\r\n' in body
    assert 'EMAIL;TYPE=INTERNET:justinplyons@gmail.com\r\n' in body
    assert 'URL:https://justinlyons.dev\r\n' in body
    assert 'URL;TYPE=GitHub:https://github.com/enonymous1\r\n' in body
    assert 'URL;TYPE=LinkedIn:https://linkedin.com/in/justinplyons\r\n' in body
    assert 'ADR;TYPE=HOME:;;Fredericksburg;VA;;;United States\r\n' in body
    assert body.endswith('END:VCARD\r\n')
    # No phone number by design: it stays unpublished, and a
    # downloadable file publishes it just as much as the page would.
    assert '322-7999' not in body
    assert 'TEL' not in body


def test_vcard_modal_present_with_field_toggles(client):
    import re

    resp = client.get('/')
    assert b'id="vcard-modal-open"' in resp.data
    assert b'aria-controls="vcard-modal"' in resp.data
    assert b'id="vcard-modal"' in resp.data
    assert b'data-vcard-name="Justin P. Lyons"' in resp.data
    assert b'A vCard is a contact file' in resp.data
    assert b'Include in the download' in resp.data
    assert b'id="vcard-preview"' in resp.data
    assert b'BEGIN:VCARD' in resp.data
    assert b'id="vcard-download"' in resp.data
    assert b'href="/justin-lyons.vcf"' in resp.data
    # Six toggleable fields, all on by default; the name is always in
    # and has no checkbox. Every checkbox line must match a line of the
    # route's output, so the modal and the download cannot drift apart.
    lines = re.findall(rb'data-vcard-line="([^"]+)"', resp.data)
    assert len(lines) == 6
    checked = re.findall(rb'<input type="checkbox" data-vcard-line="[^"]+" checked>', resp.data)
    assert len(checked) == 6
    vcf = client.get('/justin-lyons.vcf').data.decode()
    for line in lines:
        assert line.decode() in vcf
    # The sidebar — and so the modal — is shared by the blog post and
    # tag pages too.
    post = client.get('/blog/interesting-links/')
    assert b'id="vcard-modal"' in post.data
    tag = client.get('/blog/tag/gig-work/')
    assert b'id="vcard-modal"' in tag.data


def test_vcard_modal_contact_qr_is_static_full_card(client):
    """The modal QR is a static image of the full card, captioned so.

    It does not follow the field checkboxes (only the download does),
    and the caption must keep saying that plainly. The image was
    generated from the exact /justin-lyons.vcf payload and verified
    by decoding it back character for character (jsQR, 2026-12-19);
    this hash guard is what keeps that true: if the card config
    changes, the hash fails until contact-qr.png is regenerated from
    the new payload and re-verified by decoding.
    """
    import hashlib
    import pathlib

    resp = client.get('/')
    assert b'class="vcard-qr"' in resp.data
    assert b'/static/images/contact-qr.png?v=' in resp.data
    assert b'full card' in resp.data
    assert b'does not follow the checkboxes' in resp.data
    assert b'No phone number' in resp.data
    # Credit link to QR Workbench, external-link rules applied.
    assert (
        b'href="https://enonymous1.github.io/qr-workbench/" '
        b'target="_blank" rel="noopener noreferrer" '
        b'data-destination="Opens enonymous1.github.io in a new tab">'
        b'QR Workbench</a>'
    ) in resp.data
    # Alt text names the payload, not just "QR code".
    assert b'alt="QR code encoding Justin P. Lyons' in resp.data
    qr = pathlib.Path('static/images/contact-qr.png')
    assert qr.is_file() and qr.stat().st_size > 0
    assert qr.read_bytes()[:8] == b'\x89PNG\r\n\x1a\n'
    vcf = client.get('/justin-lyons.vcf').data
    assert b'TEL' not in vcf
    assert hashlib.sha256(vcf).hexdigest() == (
        '375cc36cb8bab6139e6eea1854e90b3ae5d9e9a678abe19cea1cc7d0f824f44d'
    ), 'card changed: regenerate static/images/contact-qr.png and re-verify by decoding'


def test_homepage_links_to_retro_mode(client):
    resp = client.get('/')
    assert b'/retro/' in resp.data
    assert b'id="myspace-modal-open"' in resp.data


def test_retro_page_is_a_skin_not_a_second_portfolio(client):
    resp = client.get('/retro/')
    assert resp.status_code == 200
    assert b'Back to the clean site' in resp.data
    assert b'Justin P. Lyons' in resp.data
    assert b'repo-sync' in resp.data
    # Guardrails agreed for retro mode: no autoplay audio element. The page
    # says "no autoplay" in prose, so test for the attribute/element, not
    # the word, or the note itself trips the test.
    assert b'autoplay=' not in resp.data
    assert b'<audio' not in resp.data
    assert b'Top 8 here means a curated showcase of 8 repos' in resp.data
    # The showcase list reaches the page as config JSON, and the grid
    # module reads it from there.
    assert b'retroShowcase' in resp.data
    top8_js = client.get('/static/js/retro-top8.js').data
    assert b'retroShowcase' in top8_js


def test_retro_grid_cannot_overflow_on_long_repo_names():

    import pathlib

    css = pathlib.Path('static/css/retro.css').read_text()
    # Grid tracks must allow shrinking below their longest unbreakable word
    # (repo names with underscores), or the right-hand cards flow past the
    # page container — the bug reported from the Top 8 screenshot.
    assert 'minmax(0, 1fr)' in css
    assert 'overflow-wrap: anywhere' in css


def test_profile_photo_is_a_local_image_not_the_silhouette():

    from config.projects import ABOUT_ME

    assert ABOUT_ME.profile_image == 'images/profile.jpg'
    import pathlib

    photo = pathlib.Path('static') / ABOUT_ME.profile_image
    assert photo.exists()
    assert photo.read_bytes()[:3] == b'\xff\xd8\xff'  # JPEG magic bytes


def test_vcard_section_titles_repeat_the_active_tab(client):
    resp = client.get('/')
    # Each section opens with a title mirroring its tab, like the demo:
    # About -> "About Me", Projects -> "Projects", Contact -> "Contact".
    assert b'class="vcard-section-title">About Me</h2>' in resp.data
    assert b'class="vcard-section-title">Projects</h2>' in resp.data
    assert b'class="vcard-section-title">Websites</h2>' in resp.data
    assert b'class="vcard-section-title">Contact</h2>' in resp.data
    assert b'Featured Projects' not in resp.data
    # Poppins, the demo's font, loaded only on the homepage.
    assert b'vendor/poppins/poppins.css' in resp.data  # vendored, no Google Fonts CDN

    css = client.get('/static/css/vcard.css').data.decode()
    assert '--vcard-radius: 20px' in css
    assert 'font-size: 36px' in css
    assert 'vcard-section-title::after' in css
    assert '.vcard-main .vcard-section-title' in css
    # Avatar is a rounded square now, not a circle. (The 50% in the
    # file belongs to .lang-dot, which is meant to be round.)
    avatar_rule = css.split('.vcard-avatar')[1].split('}')[0]
    assert '50%' not in avatar_rule


def test_vcard_css_is_cache_busted(client):
    resp = client.get('/')
    assert b'css/vcard.css?v=' in resp.data


def test_repo_preview_modal_present(client):
    resp = client.get('/')
    assert b'id="repo-modal"' in resp.data
    assert b'id="repo-modal-content"' in resp.data
    assert b'data-modal-close' in resp.data
    # Card markup (including data-repo-name) is rendered by the grid module.
    assert b'data-repo-name' in client.get('/static/js/projects.js').data
    # The modal code lives in modules; the GitHub user reaches it
    # through page config, not a hardcoded URL in the markup.
    assert b'js/repo-modal.js' in resp.data
    assert b'js/readme-md.js' in resp.data
    modal_js = client.get('/static/js/repo-modal.js').data
    assert b'openRepoModal' in modal_js
    assert b'api.github.com/repos/' in modal_js
    readme_js = client.get('/static/js/readme-md.js').data
    assert b'renderMarkdown' in readme_js
    assert b'githubUser' in resp.data
    css = client.get('/static/css/vcard.css').data.decode()
    assert '.repo-modal' in css
    assert '.repo-modal-card' in css
    assert '.repo-card-thumb' in css


def test_sidebar_pokemon_go_button_opens_modal(client):
    # The Poké Ball sits in the sidebar social row next to GitHub,
    # LinkedIn and email; it opens a modal with the trainer name and
    # friend code, plus a Copy button. The About highlights no longer
    # carry the line — the modal is its only home on the clean site.
    home = client.get('/').data
    assert b'id="pokemon-modal-open"' in home
    assert 'Pokémon GO — Trainer enonymous1'.encode() in home
    assert b'id="pokemon-modal"' in home
    assert b'Trainer enonymous1' in home
    assert b'8456 7104 2978' in home
    assert b'id="pokemon-copy-code"' in home
    assert 'Plays Pokémon GO'.encode() not in home
    # The modal is shared with the blog post pages, and the narrow card
    # and button box rules ship in the same stylesheet.
    post = client.get('/blog/interesting-links/').data
    assert b'id="pokemon-modal"' in post
    assert b'repo-modal-card pokemon-card' in home
    assert b'.vcard-social button' in client.get('/static/css/vcard.css?v=20261121-02').data


def test_social_row_hover_and_tooltips_are_unified(client):
    """All five social icons share hover/focus style and tooltip.

    The three links carried the custom floating tooltip while the
    Pokemon and retro buttons fell back to the native title tooltip,
    so hovering the row showed two different styles. Every icon now
    has the same wrap, tooltip, and focus-visible rule, and no
    native title remains to double up.
    """
    home = client.get('/').data.decode()
    for tip in (
        'tip-social-github',
        'tip-social-linkedin',
        'tip-social-email',
        'tip-social-pokemon',
        'tip-social-retro',
    ):
        assert f'aria-describedby="{tip}"' in home, tip
        assert f'id="{tip}"' in home, tip
    assert 'title="Pokémon GO' not in home
    assert 'title="Retro mode' not in home
    css = client.get('/static/css/vcard.css').data.decode()
    assert '.vcard-social button:focus-visible' in css
    assert '.vcard-social a:focus-visible' in css


def test_retro_contact_lists_pokemon_go(client):
    # Retro has no modals, so the trainer card stays a plain line in
    # its Contacting Justin list instead of disappearing with the
    # About highlight it used to ride on.
    retro = client.get('/retro/').data
    assert b'Trainer enonymous1' in retro
    assert b'8456 7104 2978' in retro


def test_websites_tab_sorts_web_languages_first(client):
    # Default order is curated (flagships first, then recency) since
    # 2026-12-19; web-first remains an option delegating to the shared
    # sortWebsites helper in repo-loader.js.
    projects_js = client.get('/static/js/projects.js').data
    assert b"websiteSortKey = 'curated'" in projects_js
    assert b'return sortWebsites(repos);' in projects_js
    assert b'WEBSITES_INITIAL_COUNT = 12' in projects_js
    loader_js = client.get('/static/js/repo-loader.js').data
    assert b"WEBSITE_FIRST_LANGUAGES = ['HTML', 'JavaScript', 'TypeScript']" in loader_js


def test_homepage_vcard_tabs(client):
    resp = client.get('/')
    assert b'vcard-layout' in resp.data
    assert b'vcard-sidebar' in resp.data
    for tab in (
        b'data-vcard-tab="about"',
        b'data-vcard-tab="projects"',
        b'data-vcard-tab="websites"',
        b'data-vcard-tab="services"',
        b'data-vcard-tab="contact"',
    ):
        assert tab in resp.data
    assert b'data-vcard-section="projects"' in resp.data
    assert b'data-vcard-section="websites"' in resp.data
    assert b'id="websites-grid"' in resp.data
    # Nav order: Websites (live showcase) before Projects (full catalog).
    websites_tab = resp.data.index(b'data-vcard-tab="websites"')
    projects_tab = resp.data.index(b'data-vcard-tab="projects"')
    assert websites_tab < projects_tab
    # Services sits right before Contact: see the work, then hire him.
    services_tab = resp.data.index(b'data-vcard-tab="services"')
    contact_tab = resp.data.index(b'data-vcard-tab="contact"')
    assert services_tab < contact_tab
    # CV has no nav button: it opens from the sidebar's View CV link,
    # which switches to the CV tab in place (plain /#cv navigation on
    # pages without tabs.js). The section and #cv deep link still work.
    assert b'data-vcard-tab="cv"' not in resp.data
    assert b'id="sidebar-cv"' in resp.data
    assert b'href="/#cv"' in resp.data
    # The Websites tab deep-links like the others.
    tabs_js = client.get('/static/js/tabs.js').data
    assert b"'websites'" in tabs_js
    # The sidebar's View CV link is intercepted by tabs.js so it
    # switches tabs in place instead of navigating, and it carries
    # the selected state while the CV tab is showing (the nav has no
    # CV button to carry it).
    assert b'sidebar-cv' in tabs_js
    assert b'aria-current' in tabs_js
    # The old sticky contact footer is gone: sidebar + Contact tab cover it.
    assert b"Let's Connect" not in resp.data
    # Homepage is standalone: no global top nav, but the theme toggle
    # moved into the topbar so light/dark is still reachable.
    assert b'id="main-navbar"' not in resp.data
    assert b'id="theme-toggle"' in resp.data


def test_other_pages_keep_global_nav(client):
    # base.html now serves only the 404 page; it still carries the nav.
    resp = client.get('/no-such-page/')
    assert resp.status_code == 404
    assert b'id="main-navbar"' in resp.data


def test_vcard_layout_is_stable_across_tabs(client):

    css = client.get('/static/css/vcard.css').data.decode()
    # Tabs are anchored top-right inside the card, and the layout reserves
    # scrollbar space + a minimum card height.
    assert 'scrollbar-gutter: stable' in css
    assert 'min-height: 560px' in css
    assert 'position: absolute' in css
    # The actual Contact-shift cause: base.css makes <body> a flex column
    # app shell, and a standalone homepage with mx-auto shrinks to its
    # content width (Contact is narrow, About/Projects hit the cap).
    # The homepage body is a normal block document instead, and the
    # wrapper is explicitly full-width, so its width no longer depends
    # on which tab is active.
    assert 'body.vcard-page' in css
    assert 'display: block' in css
    resp = client.get('/')
    assert b'class="vcard-page"' in resp.data
    # Wrapper cap widened 1280px -> 1600px on 2026-11-25 (dead space at
    # 2560px fell from ~640px to ~480px per side); the w-full + cap
    # structure above is unchanged, so the width still cannot depend
    # on which tab is active.
    assert b'w-full max-w-[1600px]' in resp.data


def test_retro_theme_toggle(client):

    resp = client.get('/retro/')
    assert b'id="retro-theme-toggle"' in resp.data
    assert b'jpl_retro_theme' in resp.data
    import pathlib

    css = pathlib.Path('static/css/retro.css').read_text()
    assert '[data-theme="dark"]' in css
    assert '--retro-content-bg' in css


def test_no_baked_in_project_routes_remain():
    app = create_app()
    endpoints = {rule.endpoint for rule in app.url_map.iter_rules()}
    assert 'gsa_mas_checklist.gsa_mas_checklist' not in endpoints
    assert 'schedule_maker.schedule_maker' not in endpoints
    assert 'projects' not in endpoints
    # What remains: homepage, retro, and the 404 handler (not a route).
    assert 'widget_demo' not in endpoints
    assert {'index', 'retro'} <= endpoints


def test_latin_quips_easter_egg(client):
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'id="latin-quip"' in resp.data
    assert b'course of life' in resp.data
    assert b'latin-quips.js' in resp.data
    # The quips live in the JS file, not the initial HTML.
    js = client.get('/static/latin-quips.js')
    assert js.status_code == 200
    assert b'Ex memoria' in js.data
    assert b'dum (verum) { spero; }' in js.data
    assert b'Condo, ergo sum' in js.data
    assert b'in localhost' in js.data
    assert b'Tabula rasa' in js.data
    assert b'Deus ex machina' in js.data
    # Blog post pages have no CV section, so no Latin quip button.
    post = client.get('/blog/interesting-links/')
    assert b'id="latin-quip"' not in post.data


def test_project_thumbnails_mapping(client):
    import os

    from config.projects import PROJECT_THUMBNAILS

    assert PROJECT_THUMBNAILS
    for repo, path in PROJECT_THUMBNAILS.items():
        assert repo and path.startswith('images/project-thumbs/')
        full = os.path.join('static', path)
        assert os.path.isfile(full), f'missing thumbnail file: {full}'
        assert os.path.getsize(full) > 0
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'projectThumbnails' in resp.data
    for path in PROJECT_THUMBNAILS.values():
        assert path.encode() in resp.data
    # No thumbnail or site button on the retro list: cards only.
    retro = client.get('/retro/')
    assert b'repo-card-thumb' not in retro.data


def test_wide_thumbnails_mapping(client):
    import os

    from config.projects import PROJECT_THUMBNAILS, WIDE_THUMBNAILS

    # Wide composites are a subset of the thumbnail map, one file each,
    # and the homepage injects the set so renderRepoCard can add the
    # wider thumb class for exactly those repos.
    assert WIDE_THUMBNAILS
    assert WIDE_THUMBNAILS <= set(PROJECT_THUMBNAILS)
    for repo in WIDE_THUMBNAILS:
        full = os.path.join('static', PROJECT_THUMBNAILS[repo])
        assert os.path.isfile(full), f'missing wide thumbnail file: {full}'
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'wideThumbnails' in resp.data
    for repo in WIDE_THUMBNAILS:
        assert repo.encode() in resp.data
    css = client.get('/static/css/vcard.css').data.decode()
    wide_rule = css.split('.repo-card-thumb-wide')[1].split('}')[0]
    assert 'aspect-ratio: 9 / 4' in wide_rule


def test_thumbnail_urls_are_hash_busted(client):
    import hashlib
    import os

    from config.projects import PROJECT_THUMBNAILS

    # Injected thumbnail paths carry the asset_url content hash, so
    # sync_thumbs.py replacing a file in place changes its URL and
    # returning browsers do not keep showing the cached old image.
    resp = client.get('/')
    assert resp.status_code == 200
    for path in PROJECT_THUMBNAILS.values():
        digest = hashlib.sha256(open(os.path.join('static', path), 'rb').read()).hexdigest()[:8]
        assert f'{path}?v={digest}'.encode() in resp.data, f'unhashed thumbnail: {path}'


def test_wide_thumbnails_are_standard_composite_size():
    import os
    import struct

    from config.projects import PROJECT_THUMBNAILS, WIDE_THUMBNAILS

    # Wide composites are all the standard 1221x540 (desktop pane +
    # gap + mobile pane, see scripts/sync_thumbs.py); a different
    # size means a hand-made file drifted from the recipe. PNG IHDR
    # parsing keeps this stdlib-only, like the rest of CI.
    for repo in WIDE_THUMBNAILS:
        full = os.path.join('static', PROJECT_THUMBNAILS[repo])
        with open(full, 'rb') as fh:
            head = fh.read(24)
        assert head[:8] == b'\x89PNG\r\n\x1a\n', f'wide thumbnail not PNG: {full}'
        assert struct.unpack('>II', head[16:24]) == (1221, 540), f'wide size drift: {full}'


def test_sync_thumbs_composite_and_classify():
    import importlib.util
    import io

    pytest.importorskip('PIL')
    from PIL import Image

    spec = importlib.util.spec_from_file_location('sync_thumbs', 'scripts/sync_thumbs.py')
    sync = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sync)

    def png(size, color):
        buf = io.BytesIO()
        Image.new('RGB', size, color).save(buf, 'PNG')
        return buf.getvalue()

    # Full-page mobile captures crop to the first viewport pane.
    out = sync.composite(png((1440, 900), (10, 20, 30)), png((1082, 2202), (40, 50, 60)))
    assert Image.open(io.BytesIO(out)).size == (1221, 540)

    entry = {'desktop_sha256': 'd', 'mobile_sha256': 'm', 'thumbnail_sha256': 't'}
    assert sync.classify(entry, 'd', 'm', 't') == 'current'
    assert sync.classify(entry, 'changed', 'm', 't') == 'stale'
    assert sync.classify(entry, 'd', 'm', 'edited') == 'modified'
    assert sync.classify(None, 'd', 'm', 't') == 'unknown'


def test_missing_thumbnail_is_reported_not_blocking():
    import json

    from config.project_pages import pages_from_repos
    from project_attention import collect_findings

    # Replaced 2026-12-30 at Justin's pick (anti-drift A+B+C): the
    # old test_every_website_repo_has_a_thumbnail blocked every
    # deploy until a hand-made thumbnail landed, and froze the site
    # at least five times in December when a new live repo entered
    # the snapshot. A missing thumbnail is external-data quality,
    # so it now goes to the attention issue instead. This guard
    # proves the report names exactly the eligible repos without a
    # thumbnail (mapping or convention file), so nothing is lost
    # silently, while a bot snapshot with a new site stays green.
    repos = json.load(open('static/data/repos.json'))
    pages = pages_from_repos(repos)
    assert pages
    missing = sorted(page.name for page in pages if not page.thumbnail)
    reported = sorted(
        finding['repo']
        for finding in collect_findings(repos)
        if finding['kind'] == 'missing-thumbnail'
    )
    assert reported == missing


def test_project_card_buttons_are_labeled(client):
    resp = client.get('/')
    assert resp.status_code == 200
    # Buttons carry their destination as visible text now; the old
    # ambiguous hover-only "Preview" hint is gone. Button labels live
    # in the grid module's card template.
    # "Live site" since 2026-12-19: homepage-field sites are not all Pages.
    assert b'Live site' in client.get('/static/js/projects.js').data
    assert b'repo-card-hint' not in resp.data


def test_project_thumbnails_fit_container(client):
    css = client.get('/static/css/vcard.css').data.decode()
    # The thumbnail rule scales to fit (contain), never crop: cover
    # cut the top and bottom off non-16:9 screenshots. (The avatar
    # rule elsewhere legitimately still uses cover.)
    thumb_rule = css.split('.repo-card-thumb')[1].split('}')[0]
    assert 'object-fit: contain' in thumb_rule


def test_project_modal_scrollbar_is_themed(client):
    css = client.get('/static/css/vcard.css').data.decode()
    thumb_rule = css.split('.repo-modal-card::-webkit-scrollbar-thumb')[1].split('}')[0]
    # Thumb in the border color, not the secondary text color: #b0b0b0
    # in dark mode read as a bright, unstyled bar (caught from a
    # screenshot of the voice-generator preview).
    assert 'var(--border-color)' in thumb_rule
    assert 'scrollbar-width: thin' in css
    assert 'scrollbar-color: var(--border-color)' in css


def test_repo_preview_modal_is_wide(client):
    # The repo preview renders README tables, so it alone gets the
    # wider card: 90vw up to a 1200px cap. Glossary/location/avatar
    # modals keep the 720px one. At 720px "Backend" squeezed into
    # "Backe nd" in the voice-generator preview. Table cells break words
    # only when a token cannot fit, instead of the container's `anywhere`.
    resp = client.get('/')
    assert b'repo-modal-card repo-modal-wide' in resp.data
    css = client.get('/static/css/vcard.css').data.decode()
    wide_rule = css.split('.repo-modal-card.repo-modal-wide')[1].split('}')[0]
    assert 'min(90vw, 1200px)' in wide_rule
    cell_rule = css.split('.repo-modal-readme td,')[1].split('}')[0]
    assert 'overflow-wrap: break-word' in cell_rule


def test_readme_images_flow_inline_for_badge_rows(client):
    # Tailwind's preflight makes every img display:block, which stacked
    # README badge rows vertically (cs-word-histogram's CI/License/.NET
    # badges). The modal rule must put images back inline so a badge
    # paragraph flows side by side like GitHub.
    css = client.get('/static/css/vcard.css').data.decode()
    img_rule = css.split('.repo-modal-readme img {')[1].split('}')[0]
    assert 'display: inline-block' in img_rule


def test_mermaid_diagrams_render_from_vendored_library(client):
    # 29 READMEs carry mermaid fences. The library is vendored and
    # lazy-loaded by the modal only when a README has a diagram; the
    # placeholder's <pre> is the fallback if it never renders.
    import os

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    bundle = os.path.join(root, 'static', 'vendor', 'mermaid.min.js')
    assert os.path.isfile(bundle)
    assert os.path.getsize(bundle) > 2_000_000  # the real bundle, not a stub
    modal_js = client.get('/static/js/repo-modal.js').data
    assert b'/static/vendor/mermaid.min.js' in modal_js
    assert b'renderMermaidDiagrams' in modal_js
    assert b'repo-modal-mermaid' in modal_js
    # GitHub turns a literal \n in a label into a line break; stock
    # mermaid does not, so the loader rewrites it before rendering.
    assert b"replace(/\\\\n/g, '<br/>')" in modal_js
    css = client.get('/static/css/vcard.css').data.decode()
    assert '.repo-modal-mermaid' in css
    # Diagram SVGs center via auto inline margins, not holder
    # text-align: Mermaid caps the SVG at its natural width inline,
    # so a block SVG otherwise hugs the left edge of the column.
    for selector in ('.blog-mermaid svg', '.repo-modal-mermaid svg'):
        block = css.split(selector + ' {', 1)[1].split('}', 1)[0]
        assert 'display: block' in block
        assert 'margin-inline: auto' in block
    # The homepage itself does not load the library up front.
    assert b'mermaid.min.js' not in client.get('/').data


def test_homepage_and_retro_load_js_modules_with_config(client):
    # Page config carries site identity to the modules; retro loads its
    # own pair of modules, not the homepage grid/modal code.
    home = client.get('/')
    assert b'js/repo-loader.js' in home.data
    assert b'js/projects.js' in home.data
    assert b'js/repo-modal.js' in home.data
    assert b'js/tabs.js' in home.data
    assert b'js/contact.js' in home.data
    assert b'githubUser' in home.data
    assert b'contactEmail' in home.data
    retro = client.get('/retro/')
    assert b'js/repo-loader.js' in retro.data
    assert b'js/retro-top8.js' in retro.data
    assert b'js/retro-theme.js' in retro.data
    assert b'retroShowcase' in retro.data
    assert b'js/projects.js' not in retro.data
    assert b'js/repo-modal.js' not in retro.data


def test_every_rendered_js_css_ref_is_hash_busted(client):
    # Regression guard for the 2026-12-15 glossary-modal cache miss:
    # templates that loaded JS/CSS via url_for('static', ...) served
    # stale cached scripts, hiding new features on returning browsers.
    routes = [
        '/',
        '/blog/',
        '/blog/interesting-links/',
        '/blog/tag/gig-work/',
        '/retro/',
        '/no-such-page/',
    ]
    for route in routes:
        html = client.get(route).data.decode()
        refs = re.findall(r'(?:src|href)="(/static/[^"]+\.(?:js|css)[^"]*)"', html)
        assert refs, route
        un_busted = [url for url in refs if not re.search(r'\?v=[0-9a-f]{8}$', url)]
        assert not un_busted, f'{route}: un-busted assets {un_busted}'


def test_no_native_title_tooltips_outside_allowlist():
    """Custom floating tooltip everywhere; no native title tooltips.

    Justin caught Save contact / View CV still showing the browser's
    native title bubble after the social row was unified
    (2026-12-20). Scan templates, site JS, and published posts for
    title= attributes. Allowlisted, with reasons: iframe title
    (required accessible name for the map frame, not a tooltip) and
    the RSS alternate link title (feed metadata name, never shown
    on hover). URL query parameters such as the Reddit share
    title= are not attributes and are excluded by requiring
    whitespace before title and a quote after the equals sign.
    """
    root = Path(__file__).resolve().parent.parent
    allowlist = (
        '<iframe title="Map of Fredericksburg, Virginia"',
        '<link rel="alternate" type="application/rss+xml" title=',
    )
    offenders = []
    paths = (
        list((root / 'templates').glob('*.html'))
        + list((root / 'static' / 'js').glob('*.js'))
        + [root / 'static' / 'glossary-modal.js', root / 'static' / 'global-theme.js']
        + list((root / 'content' / 'posts').glob('*.md'))
    )
    for path in paths:
        for lineno, line in enumerate(path.read_text().splitlines(), 1):
            if re.search(r'\stitle="', line) and not any(a in line for a in allowlist):
                offenders.append(f'{path.relative_to(root)}:{lineno}: {line.strip()[:100]}')
    assert not offenders, 'native title attributes remain:\n' + '\n'.join(offenders)
