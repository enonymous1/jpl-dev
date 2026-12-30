#!/usr/bin/env python3
"""
JPL Development Portfolio - Flask Web Application

A Flask-based web application showcasing development projects and tools.
This application supports both live development and static site generation
for deployment to GitHub Pages.

Features:
- Project data comes from GitHub (repos.json / live API), not a baked-in catalog
- Static site generation with Flask-Frozen
- Responsive design with modern CSS architecture

Author: JPL Development
Date: July 2025
"""

import json
import os
from datetime import UTC, datetime
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

from flask import Flask, Response, abort, render_template
from flask_frozen import Freezer

from config.blog import load_posts, posts_for_tag, related_posts, tag_counts, tag_url_path
from config.project_pages import (
    PROJECT_REDIRECTS,
    convention_thumbnail,
    project_pages,
    related_projects,
    thumbnail_for,
    validate_redirects,
)
from config.project_pages import project_page as lookup_project_page
from config.projects import (
    ABOUT_ME,
    FLAGSHIP_PROJECTS,
    GLOSSARY,
    LOCATION_FACTS,
    POKEMON_GO,
    PROJECT_THUMBNAILS,
    RETRO_SHOWCASE,
    ROLE_DEFINITIONS,
    WIDE_THUMBNAILS,
)
from config.repo_stats import site_stats
from config.resume import (
    RESUME_CERTIFICATIONS,
    RESUME_EDUCATION,
    RESUME_EDUCATION_NOTE,
    RESUME_HEADLINE,
    RESUME_JOBS,
    RESUME_LANGUAGES,
    RESUME_LOCATION,
    RESUME_SUMMARY,
    RESUME_TOP_SKILLS,
)
from config.services import SERVICES, WHENWHERE_CARD
from config.site import CONTACT_EMAIL, GITHUB_USER, INDEXNOW_KEY, LINKEDIN_SLUG, SITE_URL
from config.videos import VIDEO_SECTIONS


def _glossary_context():
    """Glossary + role definitions as plain dicts for template JSON.

    Built once here instead of twice (index and blog post used to carry
    identical comprehensions), so the shape template JSON takes can only
    change in one place.
    """
    return {
        'glossary_data': {
            term: {
                'definition': entry.definition,
                'url': entry.url,
                'icon': (
                    asset_url(f'vendor/simple-icons/{entry.icon}.svg') if entry.icon else None
                ),
                # Worked example on this site, or None. The modal
                # renders it as a same-tab link next to Official site.
                'exampleUrl': entry.example_url,
                'exampleLabel': entry.example_label,
                'stats': entry.stats,
                'detailTitle': entry.detail_title,
                'detailItems': list(entry.detail_items),
                'detailAttribution': entry.detail_attribution,
                'detailUrl': entry.detail_url,
                'detailUrlLabel': entry.detail_url_label,
            }
            for term, entry in GLOSSARY.items()
        },
        'role_definitions': {
            term: {
                'definition': entry.definition,
                'url': entry.url,
                'exampleUrl': entry.example_url,
                'exampleLabel': entry.example_label,
            }
            for term, entry in ROLE_DEFINITIONS.items()
        },
        # Service demo repo labels, so the glossary modal can point a
        # skill at the services whose demos use it (matched against
        # the repo snapshot in the browser; non-repo labels like
        # 'this site' simply never match).
        'service_demos': [
            {'name': service['name'], 'demos': [d['label'] for d in service['demos']]}
            for service in SERVICES
        ],
    }


def _hashed_thumbnail(path):
    """Thumbnail path with the asset_url content hash appended.

    Card, modal, and service-demo images render from injected paths
    (``/static/`` + path in JS), so the hash rides on the path
    itself: replacing a thumbnail file in place, as
    scripts/sync_thumbs.py does, changes its URL and returning
    browsers fetch the new image instead of a cached old one.
    """
    return asset_url(path)[len('/static/') :] if path else ''


def _snapshot_repo_names():
    repos_path = Path(__file__).parent / 'static' / 'data' / 'repos.json'
    if not repos_path.exists():
        return []
    return [repo['name'] for repo in json.loads(repos_path.read_text(encoding='utf-8'))]


def _project_thumbnails():
    """Card thumbnail map: manual mapping plus convention fallbacks.

    A repo with no PROJECT_THUMBNAILS entry but an auto-synced
    composite at images/project-thumbs/<name>.png (written by
    scripts/sync_thumbs.py in the refresh workflow) shows that
    composite on its card with no manual step. The mapping stays
    the override for hand-made captures.
    """
    thumbs = {repo: _hashed_thumbnail(path) for repo, path in PROJECT_THUMBNAILS.items()}
    for name in _snapshot_repo_names():
        if name not in thumbs:
            convention = convention_thumbnail(name)
            if convention:
                thumbs[name] = _hashed_thumbnail(convention)
    return thumbs


def _wide_thumbnails():
    """Wide-card names: the curated set plus convention composites.

    Auto-synced composites are the standard wide recipe by
    construction, so a convention thumbnail renders in the wide
    box without a WIDE_THUMBNAILS entry.
    """
    wide = set(WIDE_THUMBNAILS)
    for name in _snapshot_repo_names():
        if name not in PROJECT_THUMBNAILS and convention_thumbnail(name):
            wide.add(name)
    return sorted(wide)


def _services_data():
    """Services with demo evidence for the service modal.

    A demo label that names a repo is enriched from the same snapshot
    the grids render (description, GitHub and live links) plus the
    card thumbnail map, so the modal shows the work behind the claim
    without leaving the site. Text-only demos (work that is not
    public) pass through with no links or image. Rendered as JSON
    for services.js; the cards themselves render from SERVICES.
    """
    repos_path = Path(__file__).parent / 'static' / 'data' / 'repos.json'
    repos = {}
    if repos_path.exists():
        repos = {r['name']: r for r in json.loads(repos_path.read_text())}
    data = []
    for service in SERVICES:
        demos = []
        for demo in service['demos']:
            label = demo['label']
            repo = repos.get(label)
            links = []
            if repo:
                links.append({'label': 'GitHub', 'url': repo['html_url']})
                live = repo.get('homepage') or ''
                if demo.get('url') and demo['url'] != repo['html_url']:
                    live = demo['url']
                if live:
                    links.append({'label': 'Live site', 'url': live})
            elif demo.get('url'):
                links.append({'label': 'Visit', 'url': demo['url']})
            demos.append(
                {
                    'label': label,
                    'description': (repo or {}).get('description') or '',
                    'thumb': _hashed_thumbnail(thumbnail_for(label)),
                    'links': links,
                }
            )
        data.append(
            {
                'name': service['name'],
                'icon': service['icon'],
                'blurb': service['blurb'],
                'demos': demos,
            }
        )
    return data


def _sidebar_modal_context():
    """Content for the sidebar's server-rendered modals.

    The Fredericksburg facts for the location modal and the Pokémon GO
    trainer card for the Poké Ball modal. Rendered server-side into the
    modal partials, so the frozen site needs no JavaScript data for
    them; the modal scripts only open and close the dialogs.
    """
    return {'location_facts': LOCATION_FACTS, 'pokemon_go': POKEMON_GO}


def _vcard_lines():
    """vCard lines from the same config as the sidebar.

    Single source of truth for the contact card: the /justin-lyons.vcf
    route, the modal's server-rendered preview, and the modal's
    per-field checkbox lines all render from these values. No phone
    number by design: the number stays unpublished, and a downloadable
    file publishes it just as much as the page would.
    """
    given, *middle, family = ABOUT_ME.name.split()
    return [
        'BEGIN:VCARD',
        'VERSION:3.0',
        f'FN:{ABOUT_ME.name}',
        f'N:{family};{given};{" ".join(middle)};;',
        f'TITLE:{" | ".join(ABOUT_ME.badges)}',
        f'EMAIL;TYPE=INTERNET:{CONTACT_EMAIL}',
        f'URL:{SITE_URL}',
        f'URL;TYPE=GitHub:https://github.com/{GITHUB_USER}',
        f'URL;TYPE=LinkedIn:https://linkedin.com/in/{LINKEDIN_SLUG}',
        'ADR;TYPE=HOME:;;Fredericksburg;VA;;;United States',
        'END:VCARD',
    ]


_ASSET_HASHES = {}


def asset_url(filename):
    """Static URL with a content-hash cache-bust (?v=<sha256[:8]>).

    Replaces hand-bumped version strings: the URL changes exactly when
    the file does, so a missed manual bump can no longer ship stale
    CSS/JS to returning visitors.
    """
    import hashlib
    from pathlib import Path

    if filename not in _ASSET_HASHES:
        path = Path(__file__).parent / 'static' / filename
        _ASSET_HASHES[filename] = hashlib.sha256(path.read_bytes()).hexdigest()[:8]
    return f'/static/{filename}?v={_ASSET_HASHES[filename]}'


def _site_context():
    """Site identity values every template renders from (see config/site.py)."""
    return {
        'site_url': SITE_URL,
        'github_user': GITHUB_USER,
        'linkedin_slug': LINKEDIN_SLUG,
        'contact_email': CONTACT_EMAIL,
        'vcard_text': '\r\n'.join(_vcard_lines()) + '\r\n',
        'site_stats': site_stats(),
    }


def _project_page_context(project):
    """SEO head values for one project page (see _project_head.html)."""
    canonical = f'{SITE_URL}{project.url_path}'
    og_image = (
        f'{SITE_URL}/static/{project.thumbnail}'
        if project.thumbnail
        else f'{SITE_URL}/static/images/og-card.png'
    )
    json_ld = {
        '@context': 'https://schema.org',
        # Both types are honest: a running web app and its source repo.
        # codeRepository belongs to SoftwareSourceCode, url to the app.
        '@type': ['SoftwareApplication', 'SoftwareSourceCode'],
        'name': project.display_name,
        'description': project.meta_description,
        'url': project.live_url,
        'codeRepository': project.github_url,
        'mainEntityOfPage': canonical,
        'applicationCategory': 'WebApplication',
        'operatingSystem': 'Web browser',
        'author': {'@type': 'Person', 'name': 'Justin P. Lyons', 'url': f'{SITE_URL}/'},
        'image': og_image,
    }
    if project.language:
        json_ld['programmingLanguage'] = project.language
    if project.updated_iso:
        json_ld['dateModified'] = project.updated_iso
    if project.topics:
        json_ld['keywords'] = ', '.join(project.topics)
    return {
        'page_title': f'{project.display_name} | Live Projects | Justin P. Lyons',
        'page_description': project.meta_description,
        'canonical_url': canonical,
        'og_image_url': og_image,
        'og_image_alt': f'{project.display_name} live site screenshot',
        'json_ld': json_ld,
    }


def create_app():
    """Application factory.

    The module-level ``app`` below is still created for ``scripts/freeze.py`` and for
    ``python app.py``, but tests and any future tooling should call this
    factory so each caller gets a fresh application instead of sharing
    import-time global state.
    """
    # Curated in this repo, so a bad rename-redirect map fails loud
    # at startup (and in CI) instead of shipping a broken hop.
    redirect_errors = validate_redirects(PROJECT_REDIRECTS, [p.name for p in project_pages()])
    if redirect_errors:
        raise RuntimeError('Invalid PROJECT_REDIRECTS: ' + '; '.join(redirect_errors))

    application = Flask(__name__)
    application.jinja_env.globals['asset_url'] = asset_url

    # Configure Flask-Frozen for static site generation
    application.config['FREEZER_DESTINATION'] = 'docs'
    application.config['FREEZER_RELATIVE_URLS'] = False
    # Protect manually-placed files in docs/ from being deleted on local freeze runs.
    # FREEZER_REMOVE_EXTRA_FILES defaults to True — without this, `python scripts/freeze.py`
    # silently deletes docs/CNAME, breaking the custom domain until CI re-injects it.
    application.config['FREEZER_DESTINATION_IGNORE'] = ['CNAME']

    @application.route('/')
    def index():
        """
        Render the main homepage.

        Returns:
            str: Rendered HTML template for the homepage
        """
        posts = load_posts()
        return render_template(
            'index.html',
            about=ABOUT_ME,
            **_glossary_context(),
            **_site_context(),
            **_sidebar_modal_context(),
            posts=posts,
            blog_tag_counts=tag_counts(posts),
            resume_headline=RESUME_HEADLINE,
            resume_location=RESUME_LOCATION,
            resume_summary=RESUME_SUMMARY,
            resume_jobs=RESUME_JOBS,
            resume_education=RESUME_EDUCATION,
            resume_education_note=RESUME_EDUCATION_NOTE,
            project_thumbnails=_project_thumbnails(),
            flagship_projects=FLAGSHIP_PROJECTS,
            wide_thumbnails=_wide_thumbnails(),
            video_sections=VIDEO_SECTIONS,
            services=SERVICES,
            services_data=_services_data(),
            whenwhere_card=WHENWHERE_CARD,
            resume_certifications=RESUME_CERTIFICATIONS,
            resume_languages=RESUME_LANGUAGES,
            resume_top_skills=RESUME_TOP_SKILLS,
        )

    @application.route('/blog/')
    def blog_board():
        """Editorial board index: every post as a sticky note, linking to
        the post pages. Standalone reader theme, no profile sidebar."""
        return render_template(
            'blog_board.html',
            posts=load_posts(),
            **_site_context(),
        )

    @application.route('/blog/<slug>/')
    def blog_post(slug):
        """Render one blog post. Unknown slugs 404 like any other route."""
        for post in load_posts():
            if post.slug == slug:
                return render_template(
                    'blog_post.html',
                    post=post,
                    related=related_posts(post),
                    about=ABOUT_ME,
                    **_glossary_context(),
                    **_site_context(),
                    **_sidebar_modal_context(),
                )
        abort(404)

    @application.route('/blog/tag/<tag>/')
    def blog_tag(tag):
        """List every post carrying ``tag``. Unknown tags 404, like
        unknown post slugs — a tag page only exists if a post uses it."""
        posts = posts_for_tag(tag)
        if not posts:
            abort(404)
        return render_template(
            'blog_tag.html',
            tag=tag,
            posts=posts,
            tag_url_path=tag_url_path(tag),
            about=ABOUT_ME,
            **_glossary_context(),
            **_site_context(),
            **_sidebar_modal_context(),
        )

    @application.route('/projects/')
    def projects_index():
        """Crawlable index of every live-site project.

        Server-rendered from the repo snapshot, unlike the homepage
        grids: a crawler (or a visitor with JavaScript off) gets every
        project name, description, and link in the initial HTML.
        """
        pages = project_pages()
        return render_template(
            'projects_index.html',
            projects=pages,
            page_title='Live Projects | Justin P. Lyons',
            page_description=(
                f'{len(pages)} live tools, dashboards, maps, and sites by '
                'Justin P. Lyons, each with a page here plus links to the '
                'running site and its GitHub source.'
            ),
            canonical_url=f'{SITE_URL}/projects/',
            og_image_url=f'{SITE_URL}/static/images/og-card.png',
            og_image_alt='JPL-DEV, Justin P. Lyons',
            json_ld={
                '@context': 'https://schema.org',
                '@type': 'ItemList',
                'name': 'Live Projects by Justin P. Lyons',
                'url': f'{SITE_URL}/projects/',
                'numberOfItems': len(pages),
                'itemListElement': [
                    {
                        '@type': 'ListItem',
                        'position': position,
                        'name': page.display_name,
                        'url': f'{SITE_URL}{page.url_path}',
                    }
                    for position, page in enumerate(pages, start=1)
                ],
            },
            **_site_context(),
        )

    @application.route('/projects/<name>/')
    def project_page(name):
        """One crawlable page per live-site repo. Repos without a live
        site (and unknown names) 404: the page exists to point at a
        running site, so eligibility is the route's whole contract.
        A renamed repo's old name (PROJECT_REDIRECTS) renders a
        redirect page instead, so the indexed URL hops to the new
        page rather than dying."""
        project = lookup_project_page(name)
        if project is None:
            target_name = PROJECT_REDIRECTS.get(name)
            target = lookup_project_page(target_name) if target_name else None
            if target is None:
                abort(404)
            return render_template(
                'project_redirect.html',
                old_name=name,
                target=target,
                canonical_url=f'{SITE_URL}{target.url_path}',
            )
        return render_template(
            'project_page.html',
            project=project,
            related=related_projects(project),
            **_project_page_context(project),
            **_site_context(),
        )

    @application.route('/feed.xml')
    def feed():
        """RSS feed for the blog, generated from the same post data."""
        items = ''
        for post in load_posts():
            pub_date = datetime.combine(post.date, datetime.min.time(), tzinfo=UTC)
            items += (
                '  <item>\n'
                f'    <title>{xml_escape(post.title)}</title>\n'
                f'    <link>{SITE_URL}{post.url_path}</link>\n'
                f'    <guid>{SITE_URL}{post.url_path}</guid>\n'
                f'    <pubDate>{pub_date.strftime("%a, %d %b %Y %H:%M:%S +0000")}</pubDate>\n'
                f'    <description>{xml_escape(post.summary)}</description>\n'
                '  </item>\n'
            )
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<rss version="2.0">\n'
            '<channel>\n'
            '  <title>Justin P. Lyons — Blog</title>\n'
            f'  <link>{SITE_URL}/</link>\n'
            '  <description>Posts by Justin P. Lyons.</description>\n'
            f'{items}</channel>\n'
            '</rss>\n'
        )
        return Response(xml, mimetype='application/rss+xml')

    @application.route('/justin-lyons.vcf')
    def contact_vcf():
        """vCard download, built from the same config as the sidebar.

        This is the full card: the direct link and the no-JavaScript
        fallback for the modal's download button. The modal's toggles
        build a subset client-side instead — the frozen site has no live
        Python runtime to customize the file per click. Lines are
        CRLF-joined per RFC 2426. Frozen like any other route, so the
        static site serves it with no live Python runtime.
        """
        return Response(
            '\r\n'.join(_vcard_lines()) + '\r\n',
            mimetype='text/vcard',
            headers={'Content-Disposition': 'attachment; filename="justin-lyons.vcf"'},
        )

    @application.route(f'/{INDEXNOW_KEY}.txt')
    def indexnow_key():
        """IndexNow ownership key file (config/site.py INDEXNOW_KEY).

        Frozen to the site root so search engines can verify the
        post-deploy ping in scripts/indexnow.py. Excluded from the
        sitemap by freeze.py's .txt rule, like security.txt.
        """
        return Response(INDEXNOW_KEY + '\n', mimetype='text/plain')

    @application.route('/site.webmanifest')
    def webmanifest():
        """Web app manifest at the root path browsers expect."""
        body = (Path(application.static_folder) / 'site.webmanifest').read_text(encoding='utf-8')
        return Response(body, mimetype='application/manifest+json')

    @application.route('/.well-known/security.txt')
    def security_txt():
        """security.txt (RFC 9116) at its well-known path."""
        body = (Path(application.static_folder) / '.well-known' / 'security.txt').read_text(
            encoding='utf-8'
        )
        return Response(body, mimetype='text/plain')

    @application.route('/retro/')
    def retro():
        """Render the optional retro mode: a MySpace-style skin over the
        same About and Projects data as the clean homepage. The clean site
        stays the default; this page is reached only via its link, and it
        links back. It is frozen like any other route, so it works on the
        static GitHub Pages site with no live Python runtime."""
        return render_template(
            'retro.html',
            about=ABOUT_ME,
            retro_showcase=RETRO_SHOWCASE,
            **_site_context(),
            **_sidebar_modal_context(),
        )

    @application.errorhandler(404)
    def page_not_found(error):
        """Render the 404 page. ``scripts/freeze.py`` also writes it to ``docs/404.html``
        so GitHub Pages serves it for unknown paths on the static site."""
        return render_template('404.html', **_site_context()), 404

    return application


# Module-level application, kept for scripts/freeze.py and `python app.py`.
app = create_app()

# Initialize the static site generator
freezer = Freezer(app)


if __name__ == '__main__':
    # Run the Flask development server only when FLASK_ENV=development.
    # Production deployment uses the static files generated by scripts/freeze.py.
    # Note: earlier versions killed a previous dev server via a PID file
    # (.flask.pid / taskkill). That was removed: it could kill an unrelated
    # process if a PID was reused, and restarting the dev server in a fresh
    # terminal is the standard replacement.
    debug_mode = os.environ.get('FLASK_ENV', '').lower() == 'development'
    app.run(debug=debug_mode)
