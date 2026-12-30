"""Tests for fetch_repos.py: filtering and Link-header pagination parsing."""

from fetch_repos import filter_repos, parse_next_link


def test_filter_drops_forks_and_archived():
    repos = [
        {'name': 'live', 'fork': False, 'archived': False},
        {'name': 'forked', 'fork': True, 'archived': False},
        {'name': 'old', 'fork': False, 'archived': True},
        {'name': 'plain'},  # missing keys default to kept
    ]
    assert [r['name'] for r in filter_repos(repos)] == ['live', 'plain']


def test_parse_next_link():
    header = (
        '<https://api.github.com/users/enonymous1/repos?page=2>; rel="next", '
        '<https://api.github.com/users/enonymous1/repos?page=1>; rel="prev"'
    )
    assert parse_next_link(header) == 'https://api.github.com/users/enonymous1/repos?page=2'


def test_parse_next_link_none_when_last_page():
    header = '<https://api.github.com/users/enonymous1/repos?page=1>; rel="prev"'
    assert parse_next_link(header) is None
    assert parse_next_link(None) is None
    assert parse_next_link('') is None


def test_slim_keeps_only_used_fields():
    from fetch_repos import REPO_FIELDS, _slim

    repo = {
        'name': 'demo',
        'full_name': 'enonymous1/demo',
        'html_url': 'https://github.com/enonymous1/demo',
        'license': {'key': 'mit', 'name': 'MIT License', 'url': 'https://example.invalid'},
        'owner': {'login': 'enonymous1'},
        'node_id': 'abc',
        'url': 'https://api.github.com/repos/enonymous1/demo',
        'clone_url': 'https://github.com/enonymous1/demo.git',
    }
    slim = _slim(repo)
    assert set(slim) == REPO_FIELDS | {'license'}
    assert slim['license'] == {'name': 'MIT License'}
    assert 'owner' not in slim and 'node_id' not in slim and 'url' not in slim
    assert _slim({'name': 'plain', 'license': None})['license'] is None
    assert _slim({'name': 'plain'})['license'] is None
    # Schemeless homepages gain https; explicit http is left for
    # schema validation to reject loudly.
    assert _slim({'name': 'plain', 'homepage': 'example.dev'})['homepage'] == (
        'https://example.dev'
    )
    assert _slim({'name': 'plain', 'homepage': 'http://example.dev'})['homepage'] == (
        'http://example.dev'
    )


def test_main_falls_back_to_cache(monkeypatch, tmp_path):
    import json

    import fetch_repos

    cache = tmp_path / 'repos.json'
    cache.write_text(json.dumps([{'name': 'kept'}]), encoding='utf-8')
    monkeypatch.setattr(fetch_repos, 'OUTPUT_PATH', str(cache))
    monkeypatch.setattr(fetch_repos, 'META_PATH', str(tmp_path / 'repos-meta.json'))
    monkeypatch.setattr(
        fetch_repos, 'fetch_repos', lambda: (_ for _ in ()).throw(RuntimeError('boom'))
    )
    assert fetch_repos.main() == 0
    assert json.loads(cache.read_text(encoding='utf-8')) == [{'name': 'kept'}]
    meta = json.loads((tmp_path / 'repos-meta.json').read_text(encoding='utf-8'))
    assert meta['source'] == 'cache-fallback'
    assert meta['fallback_reason'] == 'boom'
    assert meta['repo_count'] == 1


def test_main_fails_without_cache(monkeypatch, tmp_path):
    import fetch_repos

    monkeypatch.setattr(fetch_repos, 'OUTPUT_PATH', str(tmp_path / 'missing.json'))
    monkeypatch.setattr(fetch_repos, 'META_PATH', str(tmp_path / 'repos-meta.json'))
    monkeypatch.setattr(
        fetch_repos, 'fetch_repos', lambda: (_ for _ in ()).throw(RuntimeError('boom'))
    )
    assert fetch_repos.main() == 1


def _valid_repo(name='demo-tool', **overrides):
    repo = {
        'name': name,
        'full_name': f'enonymous1/{name}',
        'description': 'Demo.',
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


def test_validate_snapshot_accepts_committed_snapshot():
    import json
    from pathlib import Path

    from fetch_repos import validate_snapshot

    repos = json.loads(Path('static/data/repos.json').read_text(encoding='utf-8'))
    assert validate_snapshot(repos) == []
    assert validate_snapshot([_valid_repo()]) == []


def test_validate_snapshot_rejects_each_drift():
    from fetch_repos import validate_snapshot

    cases = [
        ([], 'non-empty'),
        ([_valid_repo(), _valid_repo()], 'duplicate repo name'),
        ([_valid_repo(name='Demo'), _valid_repo(name='demo')], 'duplicate repo name'),
        ([{k: v for k, v in _valid_repo().items() if k != 'topics'}], 'missing fields'),
        ([_valid_repo(name='')], 'non-empty string'),
        ([_valid_repo(description=42)], 'description is not a string'),
        ([_valid_repo(stargazers_count='3')], 'stargazers_count is not an integer'),
        ([_valid_repo(has_pages='yes')], 'has_pages is not a boolean'),
        ([_valid_repo(topics='demo')], 'topics is not a list'),
        ([_valid_repo(license={'name': 7})], 'license is not'),
        ([_valid_repo(homepage='http://insecure.example.dev/')], 'homepage is not a valid https'),
        ([_valid_repo(homepage='not a url')], 'homepage is not a valid https'),
        ([_valid_repo(html_url='ftp://example.dev/')], 'html_url is not a valid https'),
        (
            [
                _valid_repo(name='one', homepage='https://example.dev/shared/'),
                _valid_repo(name='two', homepage='https://example.dev/shared/'),
            ],
            'duplicate live URL',
        ),
    ]
    for repos, fragment in cases:
        errors = validate_snapshot(repos)
        assert any(fragment in error for error in errors), (fragment, errors)


def test_main_invalid_fresh_data_falls_back_to_cache(monkeypatch, tmp_path):
    import json

    import fetch_repos

    cache = tmp_path / 'repos.json'
    cache.write_text(json.dumps([_valid_repo(name='kept')]), encoding='utf-8')
    monkeypatch.setattr(fetch_repos, 'OUTPUT_PATH', str(cache))
    monkeypatch.setattr(fetch_repos, 'META_PATH', str(tmp_path / 'repos-meta.json'))
    # Fresh data with a duplicate live URL: schema validation must
    # keep the cache instead of publishing it.
    fresh = [
        _valid_repo(name='one', homepage='https://example.dev/shared/'),
        _valid_repo(name='two', homepage='https://example.dev/shared/'),
    ]
    monkeypatch.setattr(fetch_repos, 'fetch_repos', lambda: fresh)
    assert fetch_repos.main() == 0
    kept = json.loads(cache.read_text(encoding='utf-8'))
    assert [repo['name'] for repo in kept] == ['kept']
    meta = json.loads((tmp_path / 'repos-meta.json').read_text(encoding='utf-8'))
    assert meta['source'] == 'cache-fallback'
    assert 'schema validation' in meta['fallback_reason']


def test_write_meta_fallback_preserves_fetched_at(monkeypatch, tmp_path):
    import json

    import fetch_repos

    meta_path = tmp_path / 'repos-meta.json'
    monkeypatch.setattr(fetch_repos, 'META_PATH', str(meta_path))
    fetch_repos.write_meta('api', 120)
    first = json.loads(meta_path.read_text(encoding='utf-8'))
    assert first['source'] == 'api'
    assert first['fetched_at'].endswith('Z')
    fetch_repos.write_meta('cache-fallback', 120, fallback_reason='boom')
    second = json.loads(meta_path.read_text(encoding='utf-8'))
    # The staleness clock measures data age, not attempt age.
    assert second['fetched_at'] == first['fetched_at']
    assert second['source'] == 'cache-fallback'
