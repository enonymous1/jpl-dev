#!/usr/bin/env python3
"""Sync one section of the auto-maintained attention issue.

External-data quality problems never block a deploy (see
scripts/project_attention.py). Instead the automation keeps ONE
GitHub issue listing everything that needs a human, split into
sections owned by different workflows:

- ``project-data``: scripts/project_attention.py, daily refresh.
- ``link-health``: scripts/site_health.py, weekly health run.
- ``snapshot``: scripts/site_health.py staleness check, weekly.

Each run replaces only its own section and preserves the others.
When every section is empty the issue is closed; when findings
return it is recreated. The issue is found by a hidden marker
comment in its body, never by title alone, so a hand-written issue
with a similar title is never adopted or edited.

    python scripts/attention_issue.py --section project-data --body-file report.md
    python scripts/attention_issue.py --section link-health --body-file - --dry-run

An empty body file means that section is clean. Uses the gh CLI
(preinstalled on GitHub-hosted runners; GH_TOKEN must carry
issues:write). Stdlib only.
"""

import argparse
import json
import re
import subprocess
import sys

MARKER = '<!-- jpl-dev-attention -->'
TITLE = 'Project pages attention needed'
LABEL = 'automation'
SECTIONS = ('project-data', 'link-health', 'snapshot')

_HEADER = (
    f'{MARKER}\n'
    'Automation found project-page data that needs a human. '
    'Nothing here blocks a deploy; the site keeps shipping while '
    'these wait. This issue is rewritten by the refresh and '
    'health workflows, one section at a time, and closes itself '
    'when every section is clean. Manual edits are overwritten; '
    'closing it by hand just means it reopens on the next run '
    'while findings remain.\n'
)


def _section_pattern(section):
    return re.compile(
        rf'<!-- section:{re.escape(section)} -->\n(.*?)\n<!-- /section:{re.escape(section)} -->',
        re.DOTALL,
    )


def parse_sections(body):
    """Section name -> markdown, for every section present in a body."""
    sections = {}
    for section in SECTIONS:
        match = _section_pattern(section).search(body or '')
        if match:
            sections[section] = match.group(1).strip()
    return sections


def render_body(sections):
    """Full issue body from a section map; '' when all clean."""
    active = {name: text.strip() for name, text in sections.items() if text and text.strip()}
    if not active:
        return ''
    parts = [_HEADER]
    for section in SECTIONS:
        if section in active:
            parts.append(
                f'<!-- section:{section} -->\n{active[section]}\n<!-- /section:{section} -->\n'
            )
    return '\n'.join(parts)


def run_gh(args, input_text=None):
    """Run gh, returning stdout; raise RuntimeError on failure."""
    proc = subprocess.run(
        ['gh', *args],
        input=input_text,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f'gh {" ".join(args)} failed: {proc.stderr.strip()}')
    return proc.stdout


def find_open_issue(runner=run_gh):
    """The open attention issue as {number, body}, or None."""
    out = runner(
        [
            'issue',
            'list',
            '--state',
            'open',
            '--search',
            'jpl-dev-attention in:body',
            '--json',
            'number,body',
            '--limit',
            '20',
        ]
    )
    for issue in json.loads(out or '[]'):
        if MARKER in (issue.get('body') or ''):
            return issue
    return None


def sync_section(section, markdown, runner=run_gh, dry_run=False):
    """Replace one section; create, edit, or close as needed.

    Returns a short action string for logs and tests:
    ``created``, ``updated``, ``closed``, or ``noop``.
    """
    if section not in SECTIONS:
        raise ValueError(f'unknown section {section!r}; expected one of {SECTIONS}')
    issue = find_open_issue(runner)
    sections = parse_sections(issue['body']) if issue else {}
    sections[section] = (markdown or '').strip()
    body = render_body(sections)

    if not body:
        if not issue:
            return 'noop'
        if not dry_run:
            runner(
                [
                    'issue',
                    'close',
                    str(issue['number']),
                    '--comment',
                    'All attention checks are clean. Closing; automation '
                    'reopens a fresh issue if findings return.',
                ]
            )
        return 'closed'

    if dry_run:
        return 'updated' if issue else 'created'
    if issue:
        runner(['issue', 'edit', str(issue['number']), '--body-file', '-'], input_text=body)
        return 'updated'
    # Label is a nicety, never a blocker: create-or-update it, and
    # fall back to an unlabeled issue if that fails.
    try:
        runner(
            [
                'label',
                'create',
                LABEL,
                '--description',
                'Opened and maintained by repo automation',
                '--color',
                '0e8a16',
                '--force',
            ]
        )
        runner(
            ['issue', 'create', '--title', TITLE, '--label', LABEL, '--body-file', '-'],
            input_text=body,
        )
    except RuntimeError:
        runner(['issue', 'create', '--title', TITLE, '--body-file', '-'], input_text=body)
    return 'created'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--section', required=True, choices=SECTIONS)
    parser.add_argument(
        '--body-file',
        required=True,
        help='markdown for this section, or - for stdin; empty means clean',
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='report what would happen without creating, editing, or closing',
    )
    args = parser.parse_args(argv)

    if args.body_file == '-':
        markdown = sys.stdin.read()
    else:
        with open(args.body_file, encoding='utf-8') as f:
            markdown = f.read()
    action = sync_section(args.section, markdown, dry_run=args.dry_run)
    prefix = 'dry-run: would have ' if args.dry_run else ''
    print(f'attention issue section {args.section}: {prefix}{action}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
