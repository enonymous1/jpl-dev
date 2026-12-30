#!/usr/bin/env python3
"""
Static Site Generator for the JPL Development Portfolio.

This script uses Flask-Frozen to crawl the Flask application and generate a
static version suitable for GitHub Pages deployment. It is intended to run at
build time and produce flat HTML/CSS/JS output in the configured output
directory.

After freezing it also writes the files Flask-Frozen does not generate on
its own: ``404.html`` (served by GitHub Pages for unknown paths),
``robots.txt`` and ``sitemap.xml`` (both built from the frozen routes).
"""

import logging
import os
import sys

# The scripts live in scripts/, one level below the repo root; the app
# and config packages live at the root, so that is what goes on sys.path
# (this file used to live at the root itself).
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from app import freezer  # noqa: E402
from config.site import CONTACT_EMAIL, GITHUB_USER, LINKEDIN_SLUG, SITE_URL  # noqa: E402

logger = logging.getLogger(__name__)

# AI training crawlers kept out of robots.txt's blanket Allow. These are
# the established training/bot user-agents (OpenAI, Anthropic, Common
# Crawl, Google's AI training, Perplexity, Apple, Meta, ByteDance,
# Cohere, DuckDuckGo, You.com) — not search crawlers. Googlebot,
# Bingbot and Applebot stay allowed, so search indexing is unaffected.
# Robots.txt is a request, not a lock: a scraper that ignores it
# ignores these lines too.
AI_TRAINING_BOTS = [
    'GPTBot',
    'ChatGPT-User',
    'OAI-SearchBot',
    'CCBot',
    'ClaudeBot',
    'anthropic-ai',
    'Google-Extended',
    'PerplexityBot',
    'Applebot-Extended',
    'Meta-ExternalAgent',
    'Bytespider',
    'cohere-ai',
    'DuckAssistBot',
    'YouBot',
]

# Endpoints whose parameterized routes a @freezer.register_generator
# above already covers. Anything parameterized outside this set (and
# outside 'static') must fail the build: a missing generator would
# otherwise ship a site silently missing pages.
GENERATOR_COVERED_ENDPOINTS = {'blog_post', 'blog_tag', 'project_page'}


@freezer.register_generator
def blog_post():
    """Yield one frozen URL per blog post for the /blog/<slug>/ route."""
    from config.blog import load_posts

    for post in load_posts():
        yield {'slug': post.slug}


@freezer.register_generator
def project_page():
    """Yield one frozen URL per live-site project for /projects/<name>/.

    Rename redirects (PROJECT_REDIRECTS) yield their old names too,
    so the frozen site carries the redirect page; they stay out of
    the sitemap because _static_routes only adds eligible pages.
    """
    from config.project_pages import PROJECT_REDIRECTS, project_pages

    for page in project_pages():
        yield {'name': page.name}
    for old_name in sorted(PROJECT_REDIRECTS):
        yield {'name': old_name}


@freezer.register_generator
def blog_tag():
    """Yield one frozen URL per tag for the /blog/tag/<tag>/ route."""
    from config.blog import all_tags

    for tag in all_tags():
        yield {'tag': tag}


def _check_dynamic_routes():
    """Fail the build on parameterized routes without a generator.

    Flask-Frozen cannot freeze routes containing URL parameters without
    an explicit generator. This used to log a warning, which also fired
    spuriously for blog_post (it does have a generator) and was easy to
    miss in a green build. Now it raises, and only for routes that are
    genuinely uncovered.
    """
    uncovered = [
        rule
        for rule in freezer.app.url_map.iter_rules()
        if '<' in rule.rule
        and rule.endpoint != 'static'
        and rule.endpoint not in GENERATOR_COVERED_ENDPOINTS
    ]
    if uncovered:
        details = ', '.join(f'{rule.endpoint}: {rule.rule}' for rule in uncovered)
        raise RuntimeError(
            'Parameterized routes without a freezer generator: ' + details + '. '
            'Add a @freezer.register_generator function in scripts/freeze.py for each.'
        )
    logger.info('All parameterized routes have a freezer generator.')


def _static_routes():
    """All frozen, parameter-free routes except the static endpoint itself."""
    routes = []
    for rule in freezer.app.url_map.iter_rules():
        if rule.endpoint == 'static' or '<' in rule.rule:
            continue
        # The vCard is a downloadable contact file, not a page: it
        # freezes to justin-lyons.vcf but does not belong in the sitemap.
        if rule.rule.endswith(('.vcf', '.xml', '.webmanifest', '.txt')):
            continue
        # Retro is a novelty skin, not a page to rank.
        if rule.rule == '/retro/':
            continue
        routes.append(rule.rule)
    # Parameterized blog routes are frozen via the generators above but
    # skipped by the loop, so add their URLs for the sitemap.
    from config.blog import all_tags, load_posts, tag_url_path

    routes.extend(post.url_path for post in load_posts())
    routes.extend(tag_url_path(tag) for tag in all_tags())
    # Project pages likewise: /projects/ itself is parameter-free and
    # already in the loop above; each /projects/<name>/ comes from the
    # same eligibility rule the freezer generator uses.
    from config.project_pages import project_pages

    routes.extend(page.url_path for page in project_pages())
    return sorted(set(routes))


def _write_static_extras(destination):
    """Write 404.html, robots.txt and sitemap.xml into the frozen output."""
    # 404: render through the app so it shares base.html, then write it flat.
    # GitHub Pages serves docs/404.html for any unknown path. The error
    # handler's context is passed explicitly: under a bare test request
    # context there is no error handler run to supply it.
    with freezer.app.test_request_context():
        from flask import render_template

        not_found = render_template(
            '404.html',
            site_url=SITE_URL,
            github_user=GITHUB_USER,
            linkedin_slug=LINKEDIN_SLUG,
            contact_email=CONTACT_EMAIL,
        )
    with open(os.path.join(destination, '404.html'), 'w', encoding='utf-8') as f:
        f.write(not_found)

    robots = f'User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n'
    robots += ''.join(f'\nUser-agent: {bot}\nDisallow: /\n' for bot in AI_TRAINING_BOTS)
    with open(os.path.join(destination, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write(robots)

    routes = _static_routes()
    # Honest lastmod: post dates for posts, omitted elsewhere (an
    # always-today lastmod teaches crawlers to ignore the field).
    from config.blog import load_posts

    post_dates = {post.url_path: post.date.isoformat() for post in load_posts()}
    # Project lastmod is the repo's last push date from the snapshot,
    # and the index takes the newest of them: both move only when the
    # underlying work moves.
    from config.project_pages import project_pages

    pages = project_pages()
    post_dates.update({page.url_path: page.updated_iso for page in pages if page.updated_iso})
    if pages:
        post_dates['/projects/'] = max(page.updated_iso for page in pages if page.updated_iso)
    urls = ''.join(
        f'  <url><loc>{SITE_URL}{route}</loc>'
        + (f'<lastmod>{post_dates[route]}</lastmod>' if route in post_dates else '')
        + '</url>\n'
        for route in routes
    )
    with open(os.path.join(destination, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f'{urls}</urlset>\n'
        )
    logger.info('Wrote 404.html, robots.txt and sitemap.xml (%d routes)', len(routes))


def main():
    """
    Generate the static site using Flask-Frozen.

    This function performs a build-time freeze of the Flask application,
    rendering every discovered route to static HTML and copying static assets.

    Raises:
        Exception: If static generation fails for any reason.
    """
    try:
        logger.info('Starting static site generation...')
        _check_dynamic_routes()
        freezer.freeze()
        _write_static_extras(freezer.app.config['FREEZER_DESTINATION'])
        logger.info('✓ Static site generated successfully in docs/ directory')
        logger.info('  Ready for GitHub Pages deployment')
    except Exception:
        logger.exception('✗ Error during static site generation')
        raise


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    try:
        main()
    except Exception:
        sys.exit(1)
