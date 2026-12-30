#!/usr/bin/env python3
"""Site identity: the single source of truth for values used across the app.

``app.py``, ``scripts/freeze.py``, ``scripts/fetch_repos.py`` and the templates all used to
derive these independently (same env var, same default, same ``rstrip``),
which is how a renamed user or a moved domain drifts out of sync one file
at a time. Import from here; never re-derive them elsewhere.
"""

import os

SITE_URL = os.environ.get('SITE_URL', 'https://justinlyons.dev').rstrip('/')
GITHUB_USER = os.environ.get('GITHUB_USER', 'enonymous1')
LINKEDIN_SLUG = os.environ.get('LINKEDIN_SLUG', 'justinplyons')
CONTACT_EMAIL = os.environ.get('CONTACT_EMAIL', 'justinplyons@gmail.com')

# IndexNow ownership key (https://www.indexnow.org/documentation).
# Public by design: the frozen site serves it at /<key>.txt so search
# engines can verify the ping in scripts/indexnow.py really comes
# from this domain. It is not a secret and grants nothing beyond
# submitting this site's own URLs. Rotate by generating a new
# 32-character hex string here; the key file and the ping follow.
INDEXNOW_KEY = '5c74103d79b54aa697c31aa72fb2fe29'
