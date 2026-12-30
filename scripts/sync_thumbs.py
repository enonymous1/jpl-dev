"""Sync card thumbnails from each live repo's own screenshots.

Repos that follow the portfolio screenshot convention carry
``screenshots/desktop-dark.png`` + ``screenshots/mobile-dark.png``.
This script fetches that pair from the repo's pushed default branch
(raw.githubusercontent, build-time only: the served site still makes
zero third-party requests), composites it into the standard
1221x540 wide thumbnail, and writes the file only when the composite
actually changed. Repos without the pair are skipped and reported,
never faked; their thumbnails stay manual captures.

A manifest (``scripts/thumbnail-sync-manifest.json``) records the
source screenshot hashes behind each synced thumbnail, so staleness
is a hash comparison instead of eyeballing every card:

    python scripts/sync_thumbs.py --report   # coverage + staleness, no writes
    python scripts/sync_thumbs.py            # sync changed thumbnails
    python scripts/sync_thumbs.py --repo exif-scrub
    python scripts/sync_thumbs.py --local-root ~/workspace

``--local-root`` reads the pair from local checkouts instead of
GitHub, which includes screenshot refreshes not pushed yet; the
report says which source was used either way. Pillow is required
(pinned in requirements-dev.txt).

Since 2026-12-30 the refresh workflow runs this daily and commits
changed composites with the snapshot. A repo with the pair but no
manual PROJECT_THUMBNAILS entry syncs to the convention path
static/images/project-thumbs/<name>.png, which the site picks up
without a mapping entry, so a new live repo with the pair gets a
thumbnail with zero manual steps. The mapping remains the override
for hand-made captures, and a mapped non-wide thumbnail is never
overwritten by a wide composite. SKIP entries are respected in
both modes. What stays manual: repos without the screenshot pair
(their captures are hand-made), and SKIP repos until the upstream
shot is retaken.
"""

import argparse
import hashlib
import io
import json
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.projects import PROJECT_THUMBNAILS, WIDE_THUMBNAILS  # noqa: E402

MANIFEST_PATH = ROOT / 'scripts' / 'thumbnail-sync-manifest.json'
REPOS_PATH = ROOT / 'static' / 'data' / 'repos.json'
HIDDEN = {'jpl-dev', 'enonymous1'}

# Repos with the pair whose upstream screenshot would degrade the
# card. Remove an entry when the upstream shot is retaken.
SKIP = {
    # desktop-dark.png there is a scrolled capture (Past audits table,
    # no header or hero); the current thumbnail is a live capture of
    # the landing view. Verified by eye 2026-12-19.
    'seo-site-auditor': 'upstream desktop screenshot is scrolled past the hero',
}

# Composite recipe, matching the manual captures: desktop pane 960px
# wide, mobile pane 249px (a 390x844 viewport at the same height),
# 12px transparent gap, 540px tall. Sources are resized to pane
# width and top-cropped (or transparent-padded) to pane height, so
# full-page mobile captures show their first viewport, not a sliver.
DESKTOP_W, MOBILE_W, GAP, HEIGHT = 960, 249, 12, 540
WIDTH = DESKTOP_W + GAP + MOBILE_W  # 1221


def _pane(image, width):
    from PIL import Image

    scale = width / image.width
    resized = image.resize((width, max(1, round(image.height * scale))), Image.LANCZOS)
    pane = Image.new('RGBA', (width, HEIGHT), (0, 0, 0, 0))
    pane.alpha_composite(resized.convert('RGBA'), (0, 0))
    return pane


def composite(desktop_bytes, mobile_bytes):
    """Desktop + mobile screenshot bytes -> 1221x540 PNG bytes."""
    from PIL import Image

    canvas = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, 0))
    canvas.alpha_composite(_pane(Image.open(io.BytesIO(desktop_bytes)), DESKTOP_W), (0, 0))
    canvas.alpha_composite(
        _pane(Image.open(io.BytesIO(mobile_bytes)), MOBILE_W), (DESKTOP_W + GAP, 0)
    )
    out = io.BytesIO()
    canvas.save(out, 'PNG', optimize=True)
    return out.getvalue()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def classify(entry, desktop_hash, mobile_hash, thumb_hash):
    """Staleness of one thumbnail against its repo screenshots.

    ``current``: manifest source hashes match the repo's pair and the
    thumbnail on disk is the composite those sources produced.
    ``stale``: the repo screenshots changed since the last sync.
    ``modified``: sources match but the thumbnail file was changed
    locally since syncing. ``unknown``: never synced, so there is no
    recorded source to compare against.
    """
    if not entry:
        return 'unknown'
    if entry.get('desktop_sha256') != desktop_hash or entry.get('mobile_sha256') != mobile_hash:
        return 'stale'
    if entry.get('thumbnail_sha256') != thumb_hash:
        return 'modified'
    return 'current'


def thumbnail_target(name):
    """(relative thumbnail path, skip reason) for a repo with the pair.

    SKIP wins first. A mapped non-wide thumbnail is a hand-made
    capture and is never overwritten. Everything else syncs: mapped
    wide repos to their mapping path, unmapped repos to the
    convention path the site reads without a mapping entry.
    """
    if name in SKIP:
        return '', SKIP[name]
    if name in PROJECT_THUMBNAILS and name not in WIDE_THUMBNAILS:
        return '', 'thumbnail is not wide'
    return PROJECT_THUMBNAILS.get(name, f'images/project-thumbs/{name}.png'), ''


def live_repos():
    repos = json.loads(REPOS_PATH.read_text())
    return [
        r
        for r in repos
        if (r.get('homepage') or r.get('has_pages'))
        and not r.get('fork')
        and not r.get('archived')
        and r['name'] not in HIDDEN
    ]


def fetch_pair(repo, local_root):
    """(desktop_bytes, mobile_bytes) or None when the pair is absent."""
    if local_root:
        base = Path(local_root).expanduser() / repo['name'] / 'screenshots'
        desktop, mobile = base / 'desktop-dark.png', base / 'mobile-dark.png'
        if desktop.is_file() and mobile.is_file():
            return desktop.read_bytes(), mobile.read_bytes()
        return None
    branch = repo.get('default_branch') or 'main'
    pair = []
    for name in ('desktop-dark.png', 'mobile-dark.png'):
        url = f'https://raw.githubusercontent.com/{repo["full_name"]}/{branch}/screenshots/{name}'
        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                pair.append(resp.read())
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            raise
    return tuple(pair)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        '--report',
        action='store_true',
        help='coverage and staleness report only; write nothing',
    )
    parser.add_argument('--repo', action='append', default=[], help='limit to this repo')
    parser.add_argument(
        '--local-root',
        metavar='DIR',
        help='read screenshots from local checkouts under DIR instead of GitHub',
    )
    args = parser.parse_args(argv)

    try:
        import PIL  # noqa: F401
    except ImportError:
        print('Pillow is required: pip install Pillow', file=sys.stderr)
        return 2

    manifest = {}
    if MANIFEST_PATH.exists():
        manifest = json.loads(MANIFEST_PATH.read_text())

    repos = live_repos()
    if args.repo:
        repos = [r for r in repos if r['name'] in args.repo]
    source = f'local checkouts under {args.local_root}' if args.local_root else 'GitHub'
    print(f'Source: {source}; {len(repos)} live website repos', flush=True)

    covered, missing, skipped, changed, errors = [], [], [], [], []
    for i, repo in enumerate(repos, 1):
        name = repo['name']
        prefix = f'[{i}/{len(repos)}] {name}:'
        try:
            pair = fetch_pair(repo, args.local_root)
        except Exception as exc:  # network errors are reported, not hidden
            errors.append(name)
            print(f'{prefix} fetch failed ({exc})', flush=True)
            continue
        if pair is None:
            missing.append(name)
            print(f'{prefix} no standard screenshot pair, skipped', flush=True)
            continue
        thumb_relative, skip_reason = thumbnail_target(name)
        if skip_reason:
            skipped.append(name)
            print(f'{prefix} pair found but skipped: {skip_reason}', flush=True)
            continue
        covered.append(name)
        desktop_hash, mobile_hash = sha256(pair[0]), sha256(pair[1])
        thumb_path = ROOT / 'static' / thumb_relative
        thumb_hash = sha256(thumb_path.read_bytes()) if thumb_path.exists() else ''
        state = classify(manifest.get(name), desktop_hash, mobile_hash, thumb_hash)
        if args.report:
            print(f'{prefix} pair found, thumbnail {state}', flush=True)
            continue
        new_bytes = composite(*pair)
        if sha256(new_bytes) == thumb_hash:
            print(f'{prefix} unchanged ({state})', flush=True)
        else:
            thumb_path.parent.mkdir(parents=True, exist_ok=True)
            thumb_path.write_bytes(new_bytes)
            changed.append(name)
            print(f'{prefix} thumbnail updated ({state} -> synced)', flush=True)
        entry = {
            'desktop_sha256': desktop_hash,
            'mobile_sha256': mobile_hash,
            'thumbnail_sha256': sha256(new_bytes),
            'synced': date.today().isoformat(),
            'source': 'local' if args.local_root else 'github',
        }
        # Only rewrite the entry when the hashes or source moved:
        # the refresh workflow commits this file, and a synced-date
        # bump alone would churn a commit every day.
        old = manifest.get(name) or {}
        if any(old.get(key) != entry[key] for key in entry if key != 'synced'):
            manifest[name] = entry

    if not args.report and covered:
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')

    pair_count = len(covered) + len(skipped)
    print(
        f'\nCoverage: {pair_count}/{len(repos)} live repos have the standard pair,'
        f' {len(covered)} syncable ({len(missing)} without pair,'
        f' {len(skipped)} skipped, {len(errors)} fetch errors)'
    )
    if missing:
        print('Without pair: ' + ', '.join(sorted(missing)))
    if skipped:
        print('Pair found but skipped: ' + ', '.join(sorted(skipped)))
    if not args.report:
        print(
            f'Thumbnails changed: {len(changed)}' + (f' ({", ".join(changed)})' if changed else '')
        )
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
