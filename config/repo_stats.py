"""Counts behind the About tab's "About This Site" card.

Site numbers (posts, videos, repos, sites) come from the same loaders
and snapshot the grids render from, so they move when the content
moves. Repo numbers (files, lines, Python functions/classes) are
counted from the working tree at render time — Frozen-Flask renders
once at freeze time, so the deployed site carries the counts from the
commit it was frozen from, and a local dev server shows live counts.

Scope for the repo numbers: source files — Python, JavaScript, HTML,
CSS — including tests. Data files (repos.json), images, vendored
third-party code (static/vendor/), the generated docs/ output, and
caches are not his code and are excluded.

Word and character counts are deliberately NOT here: a "word" in code
is not a unit of anything (one minified line is one word, a long
string is many), and characters add nothing lines do not already say.
"""

import ast
import json
from functools import lru_cache
from pathlib import Path

from config.blog import load_posts
from config.videos import VIDEO_SECTIONS

_ROOT = Path(__file__).resolve().parent.parent
_SOURCE_SUFFIXES = {'.py', '.js', '.html', '.css'}
_SKIP_PARTS = {
    '.git',
    'docs',
    '__pycache__',
    'node_modules',
    '.venv',
    '.pytest_cache',
    '.ruff_cache',
    '.mypy_cache',
    # Vendored third-party bundles (mermaid) are not his code; counting
    # them would inflate the card by thousands of lines.
    'vendor',
}
_HIDDEN_NAMES = ('jpl-dev', 'enonymous1')


def _snapshot_counts():
    """(repos, sites) from the repos snapshot, mirroring the grids.

    The predicate is the Python form of hasWebsite() +
    filterActiveRepos() in static/js/repo-loader.js: a repo reaches
    the Websites grid when its homepage field is set or it has a
    Pages site, and forks, archived repos, and the two hidden-by-design
    names never do.
    """
    repos_path = _ROOT / 'static' / 'data' / 'repos.json'
    repos = json.loads(repos_path.read_text()) if repos_path.exists() else []
    sites = [
        r
        for r in repos
        if (r.get('homepage') or r.get('has_pages'))
        and not r.get('fork')
        and not r.get('archived')
        and r['name'] not in _HIDDEN_NAMES
    ]
    return len(repos), len(sites)


def _code_counts():
    """(files, lines, python functions, python classes) in the tree."""
    files = [
        p
        for p in _ROOT.rglob('*')
        if p.is_file()
        and p.suffix in _SOURCE_SUFFIXES
        and not any(part in _SKIP_PARTS for part in p.parts)
    ]
    lines = 0
    functions = 0
    classes = 0
    for path in files:
        data = path.read_bytes()
        lines += data.count(b'\n')
        if path.suffix == '.py':
            try:
                tree = ast.parse(data.decode('utf-8'))
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    functions += 1
                elif isinstance(node, ast.ClassDef):
                    classes += 1
    return len(files), lines, functions, classes


@lru_cache(maxsize=1)
def site_stats():
    """Numbers for the About tab's site card (see module docstring)."""
    repos, sites = _snapshot_counts()
    files, lines, functions, classes = _code_counts()
    return {
        'posts': len(load_posts()),
        'videos': sum(len(s['videos']) for s in VIDEO_SECTIONS),
        'repos': repos,
        'sites': sites,
        'files': files,
        'lines': lines,
        'py_functions': functions,
        'py_classes': classes,
    }
