#!/usr/bin/env python3
"""Attention report: external-data quality problems on project pages.

Design principle (2026-12-30): blocking guards only for things
controlled in this repo. Problems in data that comes from GitHub
(a live repo with no thumbnail yet, an empty description, a
duplicate live URL) never block a deploy. They are collected here
and surfaced in one auto-maintained GitHub issue by
scripts/attention_issue.py, run from the refresh workflow.

    python scripts/project_attention.py              # markdown report
    python scripts/project_attention.py --format json
    python scripts/project_attention.py --check      # exit 1 on findings

Report mode always exits 0: a finding is a to-do, not a failure.
Stdlib only, like the rest of the automation scripts.
"""

import argparse
import json
import sys
import urllib.parse
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.project_pages import pages_from_repos  # noqa: E402

SNAPSHOT_PATH = ROOT / 'static' / 'data' / 'repos.json'
SHORT_DESCRIPTION = 40

# How to fix each finding kind, shown in the issue so the fix does
# not require reading this script.
FIXES = {
    'missing-thumbnail': (
        'Add screenshots/desktop-dark.png and screenshots/mobile-dark.png '
        'to the repo (the refresh workflow composites them automatically), '
        'or add a manual capture plus a PROJECT_THUMBNAILS entry in '
        'config/projects.py.'
    ),
    'empty-description': 'Set a description on the GitHub repo.',
    'short-description': (
        f'Expand the GitHub repo description past {SHORT_DESCRIPTION} characters; '
        'it is the project page lede and meta description.'
    ),
    'duplicate-description': (
        'Give each repo its own GitHub description; duplicates read as '
        'duplicate pages to search engines.'
    ),
    'missing-topics': 'Add topics on the GitHub repo; they drive related-project links.',
    'missing-language': (
        'GitHub detected no primary language. Check the repo contents; '
        'the page simply omits the language fact until then.'
    ),
    'duplicate-live-url': (
        'Two eligible repos claim one live URL. Fix the homepage field '
        'on the repo that does not own the site.'
    ),
    'invalid-live-url': 'Fix the homepage field on the GitHub repo to a valid https URL.',
}

KIND_TITLES = {
    'missing-thumbnail': 'Missing thumbnails',
    'empty-description': 'Empty descriptions',
    'short-description': 'Short descriptions',
    'duplicate-description': 'Duplicate descriptions',
    'missing-topics': 'Missing topics',
    'missing-language': 'Missing language',
    'duplicate-live-url': 'Duplicate live URLs',
    'invalid-live-url': 'Invalid live URLs',
}


def _finding(kind, repo, detail):
    return {'kind': kind, 'repo': repo, 'detail': detail, 'fix': FIXES[kind]}


def collect_findings(repos):
    """Every attention finding for a snapshot, in a stable order.

    Eligibility and page data come from config/project_pages.py, so
    the report covers exactly the repos that get project pages.
    """
    pages = pages_from_repos(repos)
    findings = []

    # Fallback copy for empty descriptions is per-repo unique, so
    # duplicates are judged on the raw snapshot description instead.
    raw_by_name = {repo['name']: (repo.get('description') or '').strip() for repo in repos}
    raw_counts = Counter(
        raw_by_name[page.name].lower() for page in pages if raw_by_name.get(page.name)
    )

    live_urls = Counter(page.live_url for page in pages)

    for page in sorted(pages, key=lambda p: p.name.lower()):
        raw = raw_by_name.get(page.name, '')
        if not page.thumbnail:
            findings.append(
                _finding('missing-thumbnail', page.name, 'no thumbnail mapping or convention file')
            )
        if not raw:
            findings.append(_finding('empty-description', page.name, 'description is empty'))
        elif len(raw) < SHORT_DESCRIPTION:
            findings.append(
                _finding(
                    'short-description',
                    page.name,
                    f'description is {len(raw)} characters: {raw!r}',
                )
            )
        if raw and raw_counts[raw.lower()] > 1:
            findings.append(
                _finding(
                    'duplicate-description',
                    page.name,
                    f'shares its description with {raw_counts[raw.lower()] - 1} other repo(s)',
                )
            )
        if not page.topics:
            findings.append(_finding('missing-topics', page.name, 'no topics on the repo'))
        if not page.language:
            findings.append(_finding('missing-language', page.name, 'no primary language detected'))
        parsed = urllib.parse.urlparse(page.live_url)
        if parsed.scheme != 'https' or not parsed.netloc:
            findings.append(
                _finding('invalid-live-url', page.name, f'live URL is {page.live_url!r}')
            )
        elif live_urls[page.live_url] > 1:
            findings.append(
                _finding(
                    'duplicate-live-url',
                    page.name,
                    f'live URL {page.live_url} is claimed by {live_urls[page.live_url]} repos',
                )
            )
    return findings


def render_markdown(findings):
    """The project-data section body, or '' when clean.

    Empty means clean: scripts/attention_issue.py treats an empty
    section as resolved and closes the issue when every section is.
    """
    if not findings:
        return ''
    lines = ['## Project data', '']
    for kind in KIND_TITLES:
        group = [f for f in findings if f['kind'] == kind]
        if not group:
            continue
        lines.append(f'### {KIND_TITLES[kind]}')
        lines.append('')
        for finding in group:
            lines.append(f'- `{finding["repo"]}`: {finding["detail"]}')
        lines.append('')
        lines.append(f'Fix: {FIXES[kind]}')
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--format', choices=('md', 'json'), default='md')
    parser.add_argument(
        '--snapshot',
        default=str(SNAPSHOT_PATH),
        help='repos.json to scan (default: the committed snapshot)',
    )
    parser.add_argument(
        '--check',
        action='store_true',
        help='exit 1 when findings exist (local use; automation never gates on this)',
    )
    parser.add_argument(
        '--body-file',
        metavar='PATH',
        help='also write the issue section markdown here (empty file when clean)',
    )
    args = parser.parse_args(argv)

    repos = json.loads(Path(args.snapshot).read_text(encoding='utf-8'))
    findings = collect_findings(repos)
    if args.body_file:
        Path(args.body_file).write_text(render_markdown(findings), encoding='utf-8')
    if args.format == 'json':
        print(json.dumps({'findings': findings, 'clean': not findings}, indent=2))
    else:
        report = render_markdown(findings)
        print(report if report else 'Project data: clean, no findings.')
    return 1 if (args.check and findings) else 0


if __name__ == '__main__':
    raise SystemExit(main())
