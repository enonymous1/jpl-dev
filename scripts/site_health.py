#!/usr/bin/env python3
"""Weekly health checks: live project URLs and snapshot staleness.

Two checks, both reporting into the shared attention issue (see
scripts/attention_issue.py) and neither ever blocking a deploy:

- Link health: every eligible project's live URL gets a HEAD
  request (GET fallback when HEAD is refused), redirects followed,
  one retry on network errors and 5xx. A 403 or 429 is a bot block,
  reported as inconclusive, never as dead: several hosts challenge
  datacenter traffic that a real browser sails through.
- Snapshot staleness: static/data/repos-meta.json (written by
  scripts/fetch_repos.py) must show a successful API fetch within
  the last 3 days. Older, missing, or cache-fallback data means
  the daily refresh is failing silently, which is exactly the
  drift this exists to catch. Known limit: GitHub pauses scheduled
  workflows after 60 days without repo activity, and a paused
  health workflow cannot report its own pause; the staleness
  section appears on the next run after activity resumes.

    python scripts/site_health.py                 # print both sections
    python scripts/site_health.py --sync-issue    # also update the issue
    python scripts/site_health.py --links-only

Stdlib only. Exit 0 unless the checks themselves crash: findings
are to-dos in the issue, not run failures.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))

from config.project_pages import pages_from_repos  # noqa: E402

SNAPSHOT_PATH = ROOT / 'static' / 'data' / 'repos.json'
META_PATH = ROOT / 'static' / 'data' / 'repos-meta.json'
STALE_AFTER = timedelta(days=3)
TIMEOUT = 15
USER_AGENT = 'jpl-dev-health-check/1.0 (+https://justinlyons.dev/projects/)'


def _request(url, method, opener):
    """One HTTP attempt: (status, final_url) or raise URLError."""
    req = urllib.request.Request(url, method=method, headers={'User-Agent': USER_AGENT})
    try:
        with opener(req, timeout=TIMEOUT) as resp:
            return resp.status, resp.geturl()
    except urllib.error.HTTPError as exc:
        # An HTTP status is an answer, not a transport failure.
        return exc.code, exc.geturl() or url


def check_url(url, opener=urllib.request.urlopen):
    """Classify one live URL: ok, inconclusive, dead, or error.

    HEAD first; a 405/501 refusal retries as GET. Network errors
    and 5xx get one retry before counting as error. 403/429 are
    inconclusive (bot blocks), 404/410 and other 4xx are dead.
    """
    last_error = ''
    for attempt in range(2):
        try:
            status, final_url = _request(url, 'HEAD', opener)
            if status in (405, 501):
                status, final_url = _request(url, 'GET', opener)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = str(getattr(exc, 'reason', exc))
            continue
        if status < 400:
            return {'url': url, 'status': status, 'final_url': final_url, 'state': 'ok'}
        if status in (403, 429):
            return {'url': url, 'status': status, 'final_url': final_url, 'state': 'inconclusive'}
        if status >= 500 and attempt == 0:
            last_error = f'HTTP {status}'
            continue
        state = 'error' if status >= 500 else 'dead'
        return {'url': url, 'status': status, 'final_url': final_url, 'state': state}
    return {'url': url, 'status': None, 'final_url': url, 'state': 'error', 'detail': last_error}


def check_links(repos, opener=urllib.request.urlopen):
    """Check every eligible live URL; returns per-project results."""
    results = []
    for page in pages_from_repos(repos):
        result = check_url(page.live_url, opener=opener)
        result['repo'] = page.name
        results.append(result)
    return results


def render_link_section(results):
    """The link-health section body, or '' when all ok/inconclusive.

    Inconclusive results are listed only alongside real findings,
    so a bot-blocked host never keeps the issue open by itself.
    """
    bad = [r for r in results if r['state'] in ('dead', 'error')]
    if not bad:
        return ''
    inconclusive = [r for r in results if r['state'] == 'inconclusive']
    lines = ['## Live link health', '']
    for result in bad:
        status = result['status'] if result['status'] is not None else result.get('detail', '')
        lines.append(f'- `{result["repo"]}`: {result["url"]} returned {status} ({result["state"]})')
    lines.append('')
    lines.append(
        'Fix: confirm the site is meant to be live. Restore the Pages '
        'deployment, or clear the homepage field / disable Pages on the '
        'repo so its project page retires at the next snapshot.'
    )
    if inconclusive:
        lines.append('')
        lines.append('Inconclusive (bot-blocked, not counted as dead):')
        lines.append('')
        for result in inconclusive:
            lines.append(f'- `{result["repo"]}`: {result["url"]} returned {result["status"]}')
    return '\n'.join(lines) + '\n'


def staleness_findings(meta, now=None):
    """Snapshot staleness problems from repos-meta.json content."""
    now = now or datetime.now(UTC)
    findings = []
    if not meta:
        return ['repos-meta.json is missing or unreadable; fetch provenance is unknown.']
    if meta.get('source') == 'cache-fallback':
        reason = meta.get('fallback_reason') or 'no reason recorded'
        findings.append(f'Last snapshot fetch fell back to cache: {reason}')
    fetched_at = meta.get('fetched_at')
    if not fetched_at:
        findings.append(
            'Snapshot fetch time is unknown (fetched_at is null); '
            'the daily refresh has not recorded a successful fetch yet.'
        )
        return findings
    try:
        fetched = datetime.strptime(fetched_at, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=UTC)
    except ValueError:
        findings.append(f'Snapshot fetched_at is unparseable: {fetched_at!r}')
        return findings
    age = now - fetched
    if age > STALE_AFTER:
        findings.append(
            f'Snapshot was last fetched {fetched_at} '
            f'({age.days} days ago, limit {STALE_AFTER.days}). '
            'Check the Refresh repo snapshot workflow runs.'
        )
    return findings


def render_snapshot_section(meta, now=None):
    """The snapshot section body, or '' when fresh."""
    findings = staleness_findings(meta, now=now)
    if not findings:
        return ''
    lines = ['## Snapshot staleness', '']
    lines.extend(f'- {finding}' for finding in findings)
    lines.append('')
    lines.append(
        'Fix: open the Refresh repo snapshot workflow runs. A failing '
        'fetch keeps the cached snapshot and the site keeps deploying '
        'with old data, so this section is the only alarm.'
    )
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--links-only', action='store_true')
    parser.add_argument('--staleness-only', action='store_true')
    parser.add_argument(
        '--sync-issue',
        action='store_true',
        help='update the link-health and snapshot sections of the attention issue',
    )
    parser.add_argument('--dry-run', action='store_true', help='with --sync-issue, only report')
    args = parser.parse_args(argv)

    sections = {}
    if not args.staleness_only:
        repos = json.loads(SNAPSHOT_PATH.read_text(encoding='utf-8'))
        results = check_links(repos)
        for result in results:
            status = result['status'] if result['status'] is not None else result.get('detail', '')
            print(f'{result["state"]:12} {status} {result["repo"]} {result["url"]}', flush=True)
        ok = sum(1 for r in results if r['state'] == 'ok')
        print(f'Link health: {ok}/{len(results)} ok')
        sections['link-health'] = render_link_section(results)
    if not args.links_only:
        try:
            meta = json.loads(META_PATH.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            meta = {}
        sections['snapshot'] = render_snapshot_section(meta)
        print(sections['snapshot'] or 'Snapshot: fresh.')

    if args.sync_issue:
        import attention_issue

        for section, markdown in sections.items():
            action = attention_issue.sync_section(section, markdown, dry_run=args.dry_run)
            print(f'attention issue section {section}: {action}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
