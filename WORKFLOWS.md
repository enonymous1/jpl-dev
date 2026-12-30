# Workflows

What automation runs on this repo, when, and why. Update this file
in the same commit as any workflow change, so it never describes a
setup that no longer exists.

This file lives at the repo root rather than `docs/` (the layout
used in the C# repos) because here `docs/` is the Frozen-Flask
build output: gitignored, regenerated on every deploy, and wiped
by every local freeze run.

## At a glance

| Automation | File | When it runs | What it does |
| --- | --- | --- | --- |
| CI and Deploy to GitHub Pages | `.github/workflows/deploy.yml` | Push to `main`, pull requests to `main`, manual dispatch, and daily at 12:00 UTC | Lint, test (Python 3.11 + 3.12, plus the JS module tests), re-snapshot repo metadata, freeze the site, deploy it to GitHub Pages, then ping IndexNow with the live sitemap |
| Refresh repo snapshot | `.github/workflows/refresh-repos.yml` | Daily at 13:00 UTC, and manual dispatch | Re-fetches public repo metadata, syncs card thumbnails from repos' screenshot pairs, commits the snapshot, provenance sidecar, and changed thumbnails back to `main`, and maintains the project-data section of the attention issue |
| Site health checks | `.github/workflows/site-health.yml` | Mondays at 14:00 UTC, and manual dispatch | Checks every live project URL still resolves and the snapshot is fresh; findings go to the attention issue, never block a deploy |
| Dependabot | `.github/dependabot.yml` | Monthly (version updates); security updates as needed | One grouped PR for GitHub Actions bumps, one grouped PR for pip bumps |

## CI and Deploy to GitHub Pages

- **Triggers:** pushes to `main`, pull requests to `main`, manual
  `workflow_dispatch` (re-deploy without a new commit), and a
  daily schedule at 12:00 UTC (07:00 EST / 08:00 EDT). The daily
  run exists so new repos, stars, and descriptions land on the
  site without a push: the build re-snapshots repo metadata and
  redeploys. GitHub pauses scheduled runs after 60 days with no
  repo activity.
- **Jobs, in order:**
  1. `test` — matrix over Python 3.11 and 3.12 (the code needs
     3.11+; `.python-version` pins 3.12). Installs both
     requirements files, runs `ruff check` and
     `ruff format --check`, then `pytest`, then the JS module
     tests (`node --test tests/js/test_modules.test.js` on
     Node 24). Nothing builds or deploys unless this passes.
  2. `build` — Python 3.12, runtime requirements only (pytest and
     ruff never enter the build). Snapshots repo metadata to
     `static/data/repos.json` via `scripts/fetch_repos.py`
     (on an API failure the script keeps the cached file and
     warns instead of failing the deploy), freezes the site into
     `docs/` with `scripts/freeze.py`, copies the root `CNAME`
     into `docs/` (after freeze, before upload — the deploy step
     consumes the artifact, not the folder), and uploads `docs/`
     as the Pages artifact.
  3. `deploy` — its own job, gated to `refs/heads/main`, so pull
     requests run lint/test/build for validation but never
     deploy. Scheduled runs pass the gate because they run on the
     default branch. No checkout: `deploy-pages` only needs the
     uploaded artifact. This is the only job with write
     permissions (`pages: write`, `id-token: write`), and it
     publishes to the `github-pages` environment.
  4. `indexnow` — needs `deploy`, so it runs only after a
     successful publish (a skipped deploy on a pull request skips
     it too). Checks out the repo and runs `scripts/indexnow.py`,
     which fetches the live sitemap and submits its URLs to
     IndexNow (Bing, Yandex, and other participants; Google does
     not use IndexNow and refetches via robots.txt). Ownership is
     proven by the key file frozen at the site root
     (`INDEXNOW_KEY` in `config/site.py`, public by design).
     Failure is a warning only: the script exits 0 on error and
     the step is `continue-on-error`, so a missed ping can never
     turn a good deploy red.
- **Why build and deploy are separate jobs:** re-running a failed
  deploy must never re-upload the artifact. The old single
  build-and-deploy job produced a "multiple artifacts named
  github-pages" failure on re-run (run 86, 2026-11-24), and a
  same-job deploy once reported 0 artifacts with the artifact
  present (run 87, 2026-11-25). The job handoff fixes both: a
  failed deploy re-runs alone, against the one artifact the build
  uploaded.
- **Permissions:** `contents: read` workflow-wide; only the
  deploy job adds the Pages write scopes above. CI never writes
  to the repo.
- **Concurrency:** one run in the `pages` group at a time, and a
  running deploy is never cancelled mid-flight
  (`cancel-in-progress: false`) — a queued run waits instead.
- **Why:** every change that lands on `main` is linted, tested on
  both supported Pythons, and frozen before it can deploy, and
  the site refreshes its project listings daily even when nobody
  pushes.

## Refresh repo snapshot

- **Trigger:** daily at 13:00 UTC (08:00 EST / 09:00 EDT), an
  hour after the deploy workflow's daily run so the two never
  race over the snapshot, plus manual `workflow_dispatch`.
  Schedule-only on purpose: this job pushes a commit to `main`,
  and a push trigger would make that commit re-trigger the job.
- **Steps:** full-history checkout (`fetch-depth: 0`, so the
  commit-back step can rebase), Python 3.12, dev requirements
  (Pillow, for the thumbnail sync; the fetch and report scripts
  are stdlib-only), then `scripts/fetch_repos.py`. `GITHUB_TOKEN`
  raises the API rate limit from 60 to 5,000/hour. Fresh data is
  schema-validated before writing; on an API or validation
  failure the script keeps the cached file, records the fallback
  in `static/data/repos-meta.json`, and exits 0, so a bad fetch
  can never commit a truncated or malformed snapshot. Then
  `scripts/sync_thumbs.py` composites thumbnails from each live
  repo's standard screenshot pair (convention path for unmapped
  repos, SKIP list respected); its failure is held and re-raised
  as a red run only after the commit and issue steps, so it can
  never block the snapshot landing.
- **Commit-back:** commits `static/data/repos.json`,
  `static/data/repos-meta.json`, changed files under
  `static/images/project-thumbs/`, and the thumbnail sync
  manifest, only when something actually changed, as
  `github-actions[bot]` with the message
  `chore: refresh repo snapshot and thumbnails`. The sidecar
  `fetched_at` moves on every successful fetch, so an idle day
  still commits: that heartbeat is what the health workflow's
  staleness check reads. It rebases onto `main` before pushing,
  so a push that landed after checkout does not reject the push;
  a genuine conflict aborts and fails the run, and the next
  scheduled run retries. The push triggers the deploy workflow,
  so a changed snapshot also redeploys the site.
- **Attention issue:** after the commit,
  `scripts/project_attention.py` scans the snapshot for
  external-data quality problems (missing thumbnail, empty,
  short, or duplicate description, missing topics or language,
  duplicate or invalid live URL) and
  `scripts/attention_issue.py` writes them into the
  `project-data` section of the one auto-maintained attention
  issue, closing it when every section is clean. Findings never
  block this commit or any deploy; that split is deliberate,
  after the old missing-thumbnail guard froze deploys repeatedly
  in December 2026.
- **Permissions:** `contents: write` for the commit-back and
  `issues: write` for the attention issue. If the push step
  starts failing, branch protection against the default
  `GITHUB_TOKEN` is the first place to look.
- **Concurrency:** one run in the `refresh-repos` group at a
  time; a second run never commits on top of a first that is
  still pushing.
- **Why:** the deploy workflow re-snapshots on every build but
  never commits it back, so without this the committed copy
  freezes at the last local run; it once sat at 18 repos while
  the live site served 101. The frozen site and local previews
  read the committed copy, so a stale one shows a fraction of
  the projects.

## Site health checks

- **Trigger:** Mondays at 14:00 UTC, after that day's deploy
  refresh (12:00) and snapshot refresh (13:00) so it judges the
  freshest committed state, plus manual `workflow_dispatch`.
  GitHub pauses scheduled runs after 60 days with no repo
  activity, and a paused workflow cannot report its own pause;
  the staleness section appears on the next run after activity
  resumes. That limit is documented, not solved.
- **Steps:** checkout, Python 3.12, then
  `scripts/site_health.py --sync-issue`. Stdlib only, no
  dependencies. Link health sends a HEAD request to every
  eligible project's live URL (GET fallback when HEAD is
  refused, redirects followed, one retry on network errors and
  5xx). A 403 or 429 is a bot block, reported as inconclusive
  and never counted as dead. Snapshot staleness reads
  `static/data/repos-meta.json` and alerts when the last
  successful fetch is over 3 days old, unknown, or a cache
  fallback.
- **Reporting:** findings go into the `link-health` and
  `snapshot` sections of the same attention issue the refresh
  workflow maintains, each workflow replacing only its own
  sections. The script exits 0 on findings; a red run means the
  checks themselves crashed.
- **Permissions:** `contents: read` plus `issues: write`. This
  workflow never writes to the repo and never gates a deploy.
- **Concurrency:** one run in the `site-health` group at a time.
- **Why:** a Pages site turned off, a homepage field gone stale,
  or a silently failing daily refresh would otherwise leave
  project pages linking to dead sites, or serving old data,
  indefinitely and invisibly.

## Dependabot

- **Schedule:** monthly version updates for two ecosystems,
  `github-actions` and `pip`. Security updates are separate and
  are not held to this schedule.
- **Grouping:** each ecosystem is one group, so a month of bumps
  arrives as at most two PRs instead of one PR per dependency.
  Grouping is also correctness, not just tidiness:
  upload-pages-artifact and deploy-pages share the Pages
  artifact contract and must move together, and the pip group
  covers both requirements files, so the runtime pins (Flask,
  Frozen-Flask, Markdown) and the dev pins (pytest, ruff) are
  reviewed and CI-tested in one PR.
- **Why monthly:** this repo's dependencies move slowly. Monthly
  grouped PRs keep everything current with two reviews a month
  at most. Nothing auto-merges; a human merges after CI passes,
  and merging to `main` deploys, so a bad bump is caught by the
  test job before it can reach the site.

## Actions used

Every third-party action these workflows depend on, who makes it,
where to find it, and what it is for. Versions are the majors
pinned in the workflow files; Dependabot proposes bumps.

| Action | Vendor | Where to find it | Typical usage | Used here for |
| --- | --- | --- | --- | --- |
| `actions/checkout@v7` | GitHub (`actions` org) | [github.com/actions/checkout](https://github.com/actions/checkout) | First step of almost every workflow: clones the repo onto the runner at the commit that triggered the run | Checking out the code in the test, build, refresh, health, and indexnow jobs (full history in refresh, for the rebase) |
| `actions/setup-python@v7` | GitHub (`actions` org) | [github.com/actions/setup-python](https://github.com/actions/setup-python) | Installs a requested Python version on the runner, with optional pip caching keyed on requirements files | Python 3.11/3.12 in the test matrix, 3.12 in build, refresh, health, and indexnow; pip cache keyed on the requirements files each job installs |
| `actions/setup-node@v7` | GitHub (`actions` org) | [github.com/actions/setup-node](https://github.com/actions/setup-node) | Installs a requested Node.js version on the runner and puts `node`/`npx` on the PATH | Node 24 for the JS module tests |
| `actions/configure-pages@v6` | GitHub (`actions` org) | [github.com/actions/configure-pages](https://github.com/actions/configure-pages) | Prepares the runner for a GitHub Pages deployment: enables Pages if needed and exposes the site's base path/URL to later steps | Configuring Pages at the start of the build job |
| `actions/upload-pages-artifact@v5` | GitHub (`actions` org) | [github.com/actions/upload-pages-artifact](https://github.com/actions/upload-pages-artifact) | Packages a folder as the special `github-pages` artifact that the deploy step publishes; a thin wrapper over upload-artifact with the name and tarball format Pages expects | Uploading the frozen `docs/` folder from the build job |
| `actions/deploy-pages@v5` | GitHub (`actions` org) | [github.com/actions/deploy-pages](https://github.com/actions/deploy-pages) | Publishes the `github-pages` artifact to GitHub Pages and reports the deployed URL; needs `pages: write` and `id-token: write` | Deploying the site in the deploy job, gated to `main` |

Notes:

- Every action here is GitHub's own (`actions` org) — there is no
  community-action dependency in any workflow. The gh CLI used by the attention-issue sync is preinstalled on GitHub-hosted runners, not an action.
- upload-pages-artifact and deploy-pages are a matched pair
  with a shared artifact contract, which is why Dependabot
  groups them (and every other action) into one PR.
- Each action's own README is the reference for its inputs; the
  GitHub Marketplace listing for each is linked from its repo.

## Deliberately not automated

- **No deploy from pull requests** — PRs lint, test, and build,
  but the deploy job's `main` gate means only merged code (or the
  daily schedule) reaches the live site.
- **No push trigger on the snapshot refresh** — it commits to
  `main`, so a push trigger would loop; the schedule plus the
  deploy it triggers covers freshness.
- **No deploy blocking on external data** — a missing thumbnail,
  a dead live URL, or a stale snapshot opens attention-issue
  sections, never a red deploy. Only in-repo breakage (curated
  entries, JS/Python parity, snapshot schema, a bad redirect map)
  fails CI.
- **No auto-screenshot of live sites** — thumbnails sync only
  from repos carrying the standard screenshot pair; the rest stay
  manual captures, listed in the attention issue when missing.
- **No auto-merge** of Dependabot PRs, grouped or otherwise —
  merging to `main` deploys, so a human reads the bump first.
