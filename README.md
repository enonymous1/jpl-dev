# jpl-dev — Justin P. Lyons Digital Portfolio

Personal portfolio site, live at [justinlyons.dev](https://justinlyons.dev).

![Homepage — About section with sidebar, hero line, and What I Build cards](screenshots/homepage.png)

## Description

A portfolio site built with Flask for development ergonomics and frozen
to static files for $0 GitHub Pages hosting. There is no live server, no
database, and no auth surface to maintain — the frozen site is plain
HTML, CSS, and JavaScript, and everything dynamic (project listings,
section switching, theme) happens in the browser.

Project listings come from GitHub, not a catalog in the repo: a CI step
snapshots public repo metadata into `static/data/repos.json` on every
push to main, and a daily scheduled workflow commits a refreshed
snapshot back to main, so the committed snapshot stays current even
without a push. The homepage loads that snapshot with a live GitHub
API fallback. The site
has two skins over the same data — the clean vCard homepage (default)
and an optional MySpace-style retro mode at `/retro/`.

## Prerequisites

- Python 3.11 or higher (the code uses PEP 585 built-in generics, e.g. `list[str]`)
- pip
- Node.js 24 — only needed to run the JavaScript module tests
- Git, for cloning and pushing

## Installation

```bash
git clone https://github.com/enonymous1/jpl-dev.git
cd jpl-dev

# Isolated environment (recommended)
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1

# Runtime dependencies
pip install -r requirements.txt

# Dev dependencies (tests + lint)
pip install -r requirements-dev.txt
```

All Python dependencies are pinned with `==` in the requirements files,
so an install today reproduces the CI environment.

## Local Development

### Run the dev server

```bash
python app.py
```

This serves the Flask app locally (the frozen build is what deploys, so
the dev server is for iteration only). For debug mode:

```bash
FLASK_ENV=development python app.py
```

On Windows, `scripts/dev.ps1` does the venv + install + dev server in
one step (`-Lan` also binds the LAN for phone preview, debugger off),
VS Code F5 runs the same server via `.vscode/launch.json`, and
`scripts/capture.ps1` saves dated desktop + mobile screenshots under
`screenshots/compare/` for visual comparison over time.

### Refresh GitHub repo data

```bash
# Fetches public repos (paginated, forks/archived filtered out) into
# static/data/repos.json. On an API failure it keeps the cached file
# and warns instead of failing the build. Set GITHUB_TOKEN to raise
# the API rate limit from 60 to 5,000 requests/hour.
python scripts/fetch_repos.py
```

Local dev works without this step: the homepage falls back to the live
GitHub API when the snapshot is absent or empty.

### Sync card thumbnails

Repos carrying the standard `screenshots/desktop-dark.png` +
`screenshots/mobile-dark.png` pair get their card thumbnail composited
from those screenshots (1221x540 desktop + mobile), so the card tracks
the repo's own current shots. The daily refresh workflow runs this
automatically and commits changed composites with the snapshot; a repo
with the pair but no manual thumbnail mapping syncs to the convention
path `static/images/project-thumbs/<name>.png`, which the site picks
up with no manual step. Repos without the pair keep their manual
capture. Thumbnail URLs carry a content hash, so a synced replacement
reaches returning browsers.

```bash
python scripts/sync_thumbs.py --report   # coverage + staleness, no writes
python scripts/sync_thumbs.py            # sync changed thumbnails
```

### Anti-drift automation

Blocking guards cover only what this repo controls: curated entries
(flagships, thumbnail mappings, display-name overrides) must point at
real repos, the Python and JavaScript eligibility rules must agree,
the rename-redirect map (`PROJECT_REDIRECTS` in
`config/project_pages.py`; add an old-name to new-name entry there
when a repo with a project page is renamed) must be valid, and fresh
snapshot data must pass schema validation before it replaces the
cache. External-data quality problems never block a deploy: a missing
thumbnail, an empty or duplicate description, a dead live URL, or a
stale snapshot land in one auto-maintained GitHub issue instead
(`scripts/project_attention.py`, `scripts/site_health.py`, and
`scripts/attention_issue.py`), maintained by the daily refresh and
weekly health workflows. After each successful deploy, the site
pings IndexNow with the live sitemap (`scripts/indexnow.py`); a
failed ping is a warning only. [WORKFLOWS.md](WORKFLOWS.md) is the
full map.

### Write a blog post

Posts are Markdown files in `content/posts/`, each starting with a
front-matter block (`title`, `slug`, `date` as `YYYY-MM-DD`, `summary`
required; `tags`, `pinned`, and `image` optional). An `image:` path
(a site-absolute `/static/` raster that must exist on disk, or the
build fails) becomes the card thumbnail on every surface, the hero
image on the post page, and the post's og:image when shared. Pinned posts sort first
regardless of date. Scaffold one with:

```bash
python scripts/new_post.py "My Post Title"
```

Unfinished posts belong in `content/drafts/`, which the loader never
reads, so they cannot publish by accident. Bad front matter (unknown
keys, duplicate slugs, bad dates, empty bodies) fails the build instead
of publishing half-rendered. Each post freezes to `/blog/<slug>/`,
appears in `sitemap.xml`, and is included in the RSS feed at `/feed.xml`.
The Blog tab only renders when at least one post exists.

### Utility CSS

`static/css/utilities.css` is the former Tailwind output, now a
committed static file (no build step). Add new utility classes by
hand or use `vcard.css`.

### Generate the static site

```bash
# Generates docs/ (gitignored build output; CI builds it for Pages)
python scripts/freeze.py
```

`scripts/freeze.py` also writes `404.html` (served by GitHub Pages for unknown
paths), `robots.txt`, and `sitemap.xml` from the frozen routes. Preview
the output with any static server rooted at `docs/`:

```bash
python -m http.server 8000 --directory docs
```

### Checks

```bash
ruff check .
ruff format --check .
pytest
node --test tests/js/test_modules.test.js
```

These are the exact commands CI runs; a push that fails any of them
does not deploy.

## Features

- **AdminLTE-style shell** — Fixed header (hamburger, section tabs and
  the Light/Dark/Auto theme picker anchored right), fixed footer, and
  a full-height collapsible sidebar carrying the brand, contact card,
  Skills, and social links; collapsing leaves a 64px icon rail with
  hover tooltips. On desktop the main column is its own scroll
  region between the fixed header and footer, so the scrollbar never
  runs past either. Sections (About / Websites / Projects / Blog /
  Videos / Services / Contact) switch without a reload and deep-link
  via `#about`, `#websites`, `#projects`, `#cv`, `#blog`, `#videos`,
  `#services`, `#contact`. The View CV button opens the CV tab, which
  has no nav button of its own.
- **Services** — Six freelance services, each demonstrated by work already
  on the site, with an "Ask about this" button that opens the contact form in a
  modal and pre-fills the message. Drone shows and event production sit
  in their own Also section and link out to whenwhere.biz — a separate
  venture, not a service.
- **Save contact (vCard)** — The sidebar's Save contact button opens a
  dialog explaining what a vCard is, with toggles for the six fields
  (job title, email, website, GitHub, LinkedIn, location — all on by
  default, name always in), a live preview of the `.vcf` text, and the
  download inside, plus a static QR code encoding the full card for
  scanning with a phone (it does not follow the toggles; the caption
  says so, and a guard test hashes the card text against the payload
  the image was generated from). The download builds the selected file
  in the browser; the `/justin-lyons.vcf` route serves the full card
  as a direct link and a no-JavaScript fallback. No phone number by
  design:
  it stays unpublished, and a downloadable file publishes it just as
  much as the page would.
- **GitHub-driven Projects** — The Projects tab leads with a curated
  "Start here" strip of six flagship projects, then the full repo
  inventory with a search box, sort control (flagships first, recently
  updated, name), GitHub-style language filter chips (color dot +
  count) derived from the loaded repos, and a curated topic-chip row
  (Flask, CLI tools, Android, and similar). The first 10 projects
  show, with a Show-all expand control. Cards carry a Live badge and
  last-updated month. Clicking a card opens a preview modal that leads
  with the card thumbnail and an Open-live-site action, then the README
  rendered in the browser (fetched on open, cached for the session),
  repo metadata, and labeled GitHub / Live site buttons. Mermaid fences in READMEs render as diagrams, the way
  GitHub shows them: the library is vendored (`static/vendor/`) and
  lazy-loaded only when a modal README actually contains one, in the
  site's current theme, with the diagram source as the fallback. Most repos carry thumbnail images, real screenshots
  from their READMEs or Pages landing pages, never placeholders. The
  Websites tab's cards use dual-shot composites: a desktop capture
  beside a mobile one, so the thumbnail shows both layouts at once.

![Projects tab — search, sort, language chips, and thumbnail cards](screenshots/projects.png)

![Preview modal — README rendered in the browser](screenshots/modal.png)

- **Websites tab** — The project list filtered to repos with a live website (a homepage URL or a GitHub Pages site), flagships first by default, capped at 12 cards with a Show-all expand control, and the same search, language, and topic filters as Projects. Clicking a card opens the same preview modal.

![Websites tab — live sites, flagships first, each card leading with its preview](screenshots/websites.png)

- **Crawlable project pages** - Every repo with a live site also gets a
  server-rendered page on this domain at `/projects/<repo-name>/`,
  plus an index at `/projects/` listing them all. The page set is
  derived from the repo snapshot at freeze time, so it grows and
  shrinks with the inventory instead of a hand-kept list. The homepage grids render in the browser inside
  tab panels, which search engines see late and weakly; these pages
  carry the description, screenshot, topics, and prominent links to
  the live site and its GitHub source in the initial HTML, with a
  canonical URL, social card tags, SoftwareApplication structured
  data, related-project links, and a sitemap entry dated by the
  repo's last push. The apps themselves stay hosted where they are
  (mostly GitHub Pages); only the pages about them live here. Cards
  in the Projects and Websites tabs carry a Details link to the
  matching page. Eligibility mirrors the grids exactly: no forks, no
  archived repos, and neither this site nor the profile repo.

- **Curriculum Vitae tab** — Headline, summary, experience, education,
  certifications, top skills, and languages, with a Print / Save as PDF
  button. The definition subtitle is clickable: it cycles through a
  short set of Latin quips, then returns to the definition.
- **Blog** — 36 Markdown posts with strict front matter (`title`,
  `slug`, `date`, `summary` required; `tags`, `pinned`, and `image`
  optional), tag pages, an RSS feed at `/feed.xml`, and search / sort /
  tag filters in the tab, pinned posts first in every sort. Cards are
  uniform height per row with tag pills pinned to the bottom, the
  whole card opens the post (tag pills still filter), and posts with
  an `image:` show a thumbnail on the homepage tab, the `/blog/` board,
  tag pages, and Related posts alike, plus a hero image and og:image
  on the post itself. Unfinished posts live in `content/drafts/`,
  which the loader never reads.

![Blog tab: uniform cards, thumbnails where a post has an image, tag filters](screenshots/blog.png)
- **Videos tab** — Hand-curated uploads from two YouTube channels
  (Justin Lyons and Enonymous1 Gaming), cards link out to YouTube
  rather than embedding, thumbnails stored locally and never hotlinked,
  plus a search box across both channels.
- **Retro Mode** — `/retro/` is a MySpace-style skin over the same
  About and repo data: a curated Top 8 showcase (filled from recent
  repos if a showcase repo is missing), its own light/dark toggle saved
  separately from the clean site's theme, no autoplay music, no fake
  friends, no flashing. It freezes like any other route.

![Retro mode — the same portfolio data in a MySpace-style skin](screenshots/retro.png)

- **Light/Dark/Auto themes** — A three-option picker (sun / moon /
  half-circle, checkmark on the active mode). Auto follows the OS
  preference, live, and is the default; the stored preference is the
  mode, applied before first paint so the theme never flashes. The
  clean site and retro mode remember their themes independently.
  Screenshots in this README are in dark mode, desktop shots at
  1280px wide, mobile shots at a 390px phone viewport.
- **Responsive** — On narrow screens the sidebar stacks above the main
  card, the tab bar wraps, and the modals fill the viewport. The
  desktop homepage above and the phone views below are the same page.

| Mobile homepage — top-nav header, contact content first | Mobile vCard modal — toggles, preview, QR code, and download |
| --- | --- |
| ![Mobile homepage — top-nav header, contact content first](screenshots/mobile-homepage.png) | ![Mobile vCard modal — field toggles, live preview, contact QR code, and Download vCard](screenshots/mobile-vcard.png) |
- **Glossary and role definitions** — Every Tools & Tech pill and every
  role pill under the name opens a modal with a short definition
  (brand icon where one exists, official source linked where there is
  one) and a "See it in use" list: counts per section plus project
  pills that link the live site when one exists and fall back to
  GitHub, with the repo description as the hover tooltip. Jira, Agile,
  and Project Management have no matching repos, so their modals link
  a worked-example blog post instead, next to the official source.

![Skill modal: Python definition, icon, and project pills linking live sites](screenshots/skill-modal.png)
- **Contact** — A Fredericksburg map plus a form that composes a mailto
  message in the visitor's own email app (a static site has no server
  to receive a form post, and the form does not pretend otherwise).
  Nothing is stored.
- **Location modal** — The sidebar's Fredericksburg, VA entry opens a
  modal with the same map plus a carousel of 11 local facts (arrow keys
  navigate, no autoplay, reopening resets to fact 1).
- **Pokémon GO button** — The sidebar's social row ends with a Poké Ball
  icon; it opens a small modal with the trainer name and friend code,
  plus a Copy button (the code copies digits-only, which is what the
  game accepts). The About section no longer lists it; retro keeps it
  as a plain line in its Contacting Justin list.
- **Analytics** — Pageviews are counted twice, by two independent
  collectors: GoatCounter (`jpl-dev.goatcounter.com`) and sheetcounter,
  a Google Apps Script + Sheets collector built for this site. The
  site loads one vendored `count.js` that beacons to the Sheet first,
  then to GoatCounter. Brave Shields blocks GoatCounter by default;
  the Sheet collector exists to measure what it misses.

### Details worth noticing


## Architecture

Flask + Frozen-Flask: dynamic development ergonomics, static deployment.
The build crawls the Flask app at build time and produces flat files;
the browser then does everything else (tabs, theme, project grid,
modal, search) with no live Python runtime.

```mermaid
flowchart LR
    push["Push to main"] --> test["CI: ruff + pytest\n(Python 3.11, 3.12)"]
    test --> fetch["scripts/fetch_repos.py\nGitHub API → static/data/repos.json"]
    fetch --> freeze["scripts/freeze.py\nFlask-Frozen → docs/"]
    freeze --> cname["Inject CNAME"]
    cname --> pages["GitHub Pages artifact"]
    subgraph runtime["At runtime (static, no server)"]
        snap["repos.json snapshot"] --> grid["Projects grid"]
        grid -.->|"fallback if snapshot missing"| api["Live GitHub API"]
    end
    pages --> runtime
```

## Deployment

The site deploys to GitHub Pages when changes are pushed to `main` via
GitHub Actions. The workflow:

1. Runs lint (`ruff check`, `ruff format --check`) and tests (`pytest`
   plus the node module tests) on Python 3.11 and 3.12 — deploys only
   if they pass
2. Refreshes GitHub repo metadata with `scripts/fetch_repos.py`
3. Runs Flask-Frozen to compile routes into flat static files in
   `docs/`, plus `404.html`, `robots.txt`, and `sitemap.xml`
4. Injects the `CNAME` for `justinlyons.dev` and deploys the artifact
   to GitHub Pages

Pull requests run the same lint/test/build steps without deploying, and
the workflow can also be re-run manually (`workflow_dispatch`). It also
runs on a daily schedule (12:00 UTC), which regenerates the repo
snapshot into the deploy artifact. A second workflow
(`.github/workflows/refresh-repos.yml`) runs daily at 13:00 UTC and
commits the refreshed `repos.json` snapshot back to `main`, so the
snapshot tracked in the repo stays current even without a push.

GitHub Pages must be configured to deploy from **GitHub Actions** (not
from a branch folder), because `docs/` is build output and is not
tracked in git. [WORKFLOWS.md](WORKFLOWS.md) documents every workflow
in full: triggers, jobs, permissions, and every action they use.

## Project Structure

```
├── app.py                 # Flask app (create_app factory) + routes + RSS feed
├── scripts/
│   ├── freeze.py          # Static site compiler + 404/robots/sitemap generation
│   ├── fetch_repos.py     # GitHub repo metadata cache (static/data/repos.json)
│   ├── sync_thumbs.py     # Card thumbnails from repos' own screenshots
│   ├── project_attention.py # External-data quality report for project pages
│   ├── attention_issue.py # Syncs one section of the attention issue
│   ├── site_health.py     # Weekly live-link + snapshot-staleness checks
│   ├── indexnow.py        # Post-deploy IndexNow sitemap ping
│   └── new_post.py        # Blog post scaffolder
├── config/                # Profile, glossary, role, resume, project-page data
├── content/posts/         # Published blog posts (Markdown + front matter)
│                          # (unfinished posts go in content/drafts/,
│                          # created when needed; the loader never reads it)
├── templates/             # Jinja2 templates (vCard homepage, project pages,
│                          # retro skin, 404)
├── screenshots/                # README screenshots (not shipped to Pages)
├── static/
│   ├── css/               # Hand-written styles + committed utilities.css
│   ├── js/                # Projects grid, preview modal, tabs, contact,
│   │                      # retro grid/theme (classic scripts, no bundler)
│   ├── *.js               # Theme, modals, Latin easter egg
│   ├── data/repos.json    # Repo snapshot (refreshed in CI)
│   ├── images/            # Profile photo + project thumbnails
│   └── vendor/            # Vendored mermaid, Bootstrap Icons, Poppins (see its README)
├── tests/                 # pytest smoke + unit tests
├── tests/js/              # node --test cases for the JS modules' pure helpers
├── pyproject.toml         # ruff + pytest configuration (no installable package)
├── requirements.txt       # Runtime dependencies (pinned)
├── requirements-dev.txt   # Dev dependencies (pytest, ruff, Pillow)
├── .python-version        # 3.12 (CI also tests 3.11)
├── CNAME                  # Custom domain, injected into docs/ at deploy time
├── WORKFLOWS.md           # What the GitHub Actions workflows do, and why
└── .github/workflows/     # CI + Pages deploy pipeline
```

`docs/` is generated by `scripts/freeze.py` and intentionally not tracked — do
not commit it.

## License

The code in this repository is licensed under the MIT License — see [LICENSE](LICENSE).

The blog posts in `content/posts/` and the site's written content are © Justin P. Lyons, all rights reserved. They are not covered by the MIT License.
