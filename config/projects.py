#!/usr/bin/env python3
"""
About-me metadata for the portfolio.

Project data no longer lives here: the GSA MAS Checklist and Schedule Maker
were removed from this repo (they may become standalone projects later),
the /projects page was removed with them, and project listings now come
from GitHub — the homepage Projects tab loads repos.json (refreshed by
scripts/fetch_repos.py in CI) with a live GitHub API fallback, and retro's Top 8
uses the same source. This module holds only the profile data both the
clean homepage and retro render.
"""

from config.models import AboutMe, GlossaryEntry, ToolGroup

# ========================================================================
# ABOUT ME
# ========================================================================
ABOUT_ME = AboutMe(
    name='Justin P. Lyons',
    bio=(
        'IT Manager with AS (Salutatorian) & BS in Computer Science, with weight in Mobile '
        'Application Development. Recent work spans '
        'GSA schedule pricing and vendor data, message and photo archives, '
        'video and market-data pipelines — and the dashboards and infrastructure '
        'that run them. Mobile development is where I started; automation and '
        'full-stack tools are where most of my recent work lives.'
    ),
    # Local copy of the GitHub profile photo (avatars.githubusercontent.com,
    # enonymous1), downloaded 2026-10-26 and committed so the frozen site
    # does not hotlink an external avatar. If the GitHub avatar changes,
    # replace this file to match.
    profile_image='images/profile.jpg',
    badges=['IT Manager', 'Automation Engineer', 'Full-Stack Developer'],
    highlights=[
        'Builds automation for real operations: store, contracting, and personal archives',
        'Ships tested, documented tools with CI — not just demos',
        'Runs a homelab stack (Unraid, Docker) for media, backups, and automation',
        'Background in mobile development (Android, iOS) and full-stack web',
        'Builds client-side-only tools where "your data never leaves your '
        'browser" is enforced by policy, not promised',
    ],
    tool_groups=[
        ToolGroup(
            'Languages',
            'bi-file-code',
            ['Python', 'TypeScript', 'JavaScript', 'Kotlin', 'Swift', 'Java', 'PowerShell'],
        ),
        ToolGroup(
            'AI & Data',
            'bi-cpu',
            ['MCP', 'PyTorch', 'LightGBM', 'Polars', 'Pandas', 'DuckDB', 'Parquet', 'SQLite'],
        ),
        ToolGroup(
            'Web & Automation',
            'bi-gear',
            ['React', 'Flask', 'GitHub Actions', 'Playwright', 'Google Apps Script'],
        ),
        ToolGroup('Mobile', 'bi-phone', ['Flutter', 'Compose', 'SwiftUI']),
        ToolGroup(
            'Infrastructure',
            'bi-hdd-stack',
            ['Docker', 'AWS', 'Firebase', 'Unraid'],
        ),
        ToolGroup(
            'Operating Systems',
            'bi-display',
            ['Windows', 'Linux', 'macOS', 'Android', 'iOS'],
        ),
        ToolGroup(
            'Leadership',
            'bi-people',
            ['Project Management', 'Agile', 'Team Building', 'Mentorship'],
        ),
        ToolGroup('Tools', 'bi-tools', ['Git', 'GitHub', 'Jira']),
    ],
)

# ========================================================================
# FLAGSHIP PROJECTS ("Start here" strip, Projects tab)
# ========================================================================
# Curated shortlist in display order, each with a one-line why. This
# is opinion, labeled as curation on the page; no metrics are claimed.
# The six are the higher-pay audit's recommended set. A name that
# leaves the snapshot simply does not render (the strip is built from
# the loaded repos), so a rename degrades to five cards, not an error.
FLAGSHIP_PROJECTS = [
    {
        'name': 'gmail-forensic-toolkit',
        'why': 'Local-first email archive and forensic viewer, built for real mailbox scale.',
    },
    {
        'name': 'exif-scrub',
        'why': 'Client-side photo metadata editor: privacy enforced by architecture, not policy.',
    },
    {
        'name': 'carrier-bill-dashboard',
        'why': 'Parses years of carrier bill PDFs entirely in the browser.',
    },
    {
        'name': 'kalshi-recorder',
        'why': 'Market-data recorder writing validated order-book snapshots to Parquet.',
    },
    {
        'name': 'planisphere',
        'why': 'React and TypeScript globe that unrolls into a population-density choropleth.',
    },
    {
        'name': 'sms-toolkit',
        'why': 'Deduplicates a decade-plus SMS archive into SQLite, with a messaging-style viewer.',
    },
]

# ========================================================================
# PROJECT THUMBNAILS
# ========================================================================
# Card thumbnails, by repo name. Only mapped repos show a thumbnail;
# every other card renders exactly as before, with no placeholder box.
# Repos with the standard screenshots/desktop-dark.png +
# mobile-dark.png pair are kept current by scripts/sync_thumbs.py
# (run it, review the changed images, commit); the rest are manual
# captures described below. Injected thumbnail URLs carry a content
# hash (app.py _hashed_thumbnail), so replacements bust the cache.
# The first four files are real screenshots from each repo's own README
# on main (verified 2026-10-30), copied into static/ so the card never
# hotlinks a README asset that could move. A fifth candidate,
# gas-auditor's docs/demo.gif, was dropped: the README references it,
# but the file is not on main (raw.githubusercontent returns 404), so
# it is not a verified image. The eight Pages entries are viewport
# screenshots of each repo's live Pages landing page, shot 2026-10-30
# with headless Chrome (intranet-dashboard in demo mode, godaddy with
# its sample data loaded, json-insight with a pasted sample analysed);
# re-shoot them if a landing page changes materially, since a
# screenshot freezes the page at shoot time. Add a repo here only
# with a verified screenshot. floorplan-studio's demo.svg re-copied
# 2026-11-08: the shipped copy was the Oct 28 portrait render, the
# repo's current file is the Nov 1 landscape (1100x850pt) render of
# the rebuilt sample plan. Note: the floorplan-studio README also
# references docs/assets/editor-hero.png and draw-export-render.gif,
# but both 404 on main as of 2026-11-08 — a floorplan-studio repo
# issue, not fixed here.
#
# Second batch, 2026-11-07 (19 more, 31 total): four more README shots,
# all verified 200 on raw.githubusercontent that day
# (achievement-trackers docs/screenshots/tracker-dark.png,
# profileforge assets/screenshots/portfolio-site.png,
# workspace-monitor docs/assets/home-dashboard.png,
# product-lookup-poc docs/assets/web-frontend.png — that last one is
# the top 1280x720 of a 1280x3400 full-page capture, cropped so the
# card shows the hero instead of a sliver); plus fifteen Pages shots,
# 1280x520 headless Chrome of each live landing page
# (face-stretch-playground, web-mtg-draft, web-conway-game-of-life,
# gas-auditor, dirt-bike-ghost-racer, number-chomper, snoodle-pop,
# fuzzle, android-automations, web-privacy-export-viewer, pdf-toolkit,
# tech6-cv-generator, video-optimizer-suite, walgreens-photo-prints,
# windows-sandbox-toolkit). Plus six more Pages shots, 1280x520, for
# the Websites tab (gmail-filter-builder, voice-generator, web-backtalk,
# web-typing-trainer, whenwhere-biz-main-site, whenwhere-drone-light-shows)
# — every repo with a live site now has a thumbnail. web-mtg-draft's shot shows the set list
# still loading from Scryfall — the sandbox capture caught the first
# paint; the list loads on a real browser. Still no thumbnail for the
# CLI/library repos (kalshi-recorder, repo-sync, gsa-vendor-toolkit,
# ...): nothing visual to show, and no image is faked.
PROJECT_THUMBNAILS = {
    'voxel-portfolio': 'images/project-thumbs/voxel-portfolio.png',
    'photo-stitcher': 'images/project-thumbs/photo-stitcher.gif',
    'sms-toolkit': 'images/project-thumbs/sms-toolkit.png',
    'floorplan-studio': 'images/project-thumbs/floorplan-studio.png',
    'intranet-dashboard': 'images/project-thumbs/intranet-dashboard.png',
    'godaddy-billing-analyzer': 'images/project-thumbs/godaddy-billing-analyzer.png',
    'landscape-manager': 'images/project-thumbs/landscape-manager.png',
    'apps-script-samples': 'images/project-thumbs/apps-script-samples.png',
    'json-insight': 'images/project-thumbs/json-insight.png',
    'ngo-eval-webapp': 'images/project-thumbs/ngo-eval-webapp.png',
    'gsa-mas-offer-checklist': 'images/project-thumbs/gsa-mas-offer-checklist.png',
    'ss-space_marine_master_crafted': 'images/project-thumbs/ss-space_marine_master_crafted.png',
    'achievement-trackers': 'images/project-thumbs/achievement-trackers.png',
    'profileforge': 'images/project-thumbs/profileforge.png',
    'workspace-monitor': 'images/project-thumbs/workspace-monitor.png',
    'product-lookup-poc': 'images/project-thumbs/product-lookup-poc.png',
    'face-stretch-playground': 'images/project-thumbs/face-stretch-playground.png',
    'web-mtg-draft': 'images/project-thumbs/web-mtg-draft.png',
    'web-conway-game-of-life': 'images/project-thumbs/web-conway-game-of-life.png',
    'gas-auditor': 'images/project-thumbs/gas-auditor.png',
    'dirt-bike-ghost-racer': 'images/project-thumbs/dirt-bike-ghost-racer.png',
    'number-chomper': 'images/project-thumbs/number-chomper.png',
    'snoodle-pop': 'images/project-thumbs/snoodle-pop.png',
    'fuzzle': 'images/project-thumbs/fuzzle.png',
    'android-automations': 'images/project-thumbs/android-automations.png',
    'web-privacy-export-viewer': 'images/project-thumbs/web-privacy-export-viewer.png',
    'pdf-toolkit': 'images/project-thumbs/pdf-toolkit.png',
    'tech6-cv-generator': 'images/project-thumbs/tech6-cv-generator.png',
    'video-optimizer-suite': 'images/project-thumbs/video-optimizer-suite.png',
    'walgreens-photo-prints': 'images/project-thumbs/walgreens-photo-prints.png',
    'windows-sandbox-toolkit': 'images/project-thumbs/windows-sandbox-toolkit.png',
    'gmail-filter-builder': 'images/project-thumbs/gmail-filter-builder.png',
    'voice-generator': 'images/project-thumbs/voice-generator.png',
    'web-backtalk': 'images/project-thumbs/web-backtalk.png',
    'web-typing-trainer': 'images/project-thumbs/web-typing-trainer.png',
    'whenwhere-biz-main-site': 'images/project-thumbs/whenwhere-biz-main-site.png',
    'whenwhere-drone-light-shows': 'images/project-thumbs/whenwhere-drone-light-shows.png',
    'whenwhere-biz-coming-soon': 'images/project-thumbs/whenwhere-biz-coming-soon.png',
    'vcard-workbench': 'images/project-thumbs/vcard-workbench.png',
    'gh-actions': 'images/project-thumbs/gh-actions.png',
    # CLI repo, no site: cropped from the repo's own README hero
    # screenshot (screenshots/interactive-histogram.png there).
    'cs-word-histogram': 'images/project-thumbs/cs-word-histogram.png',
    # Same: padded to 16:9 from screenshots/deck-display.png there.
    'console-blackjack': 'images/project-thumbs/console-blackjack.png',
    # Same: padded to 16:9 from docs/screenshots/main-window.png there.
    'windows-game-of-life': 'images/project-thumbs/windows-game-of-life.png',
    # Same: padded to 16:9 from screenshots/session.png in each repo.
    'Peeps-OOP-Demo': 'images/project-thumbs/Peeps-OOP-Demo.png',
    'BitOps': 'images/project-thumbs/BitOps.png',
    # Dual-shot composite of the live Pages catalog, like the other
    # Websites-tab cards; added when the site went live and the
    # every-website-has-a-thumbnail guard caught the gap.
    'openscad-toolkit': 'images/project-thumbs/openscad-toolkit.png',
    # Same: dual-shot composites of the live Pages demos.
    'hhihc-redesign': 'images/project-thumbs/hhihc-redesign.png',
    'hhihc-staff': 'images/project-thumbs/hhihc-staff.png',
    'virginia-sales-tax-map': 'images/project-thumbs/virginia-sales-tax-map.png',
    'hhihc-hiring-parser': 'images/project-thumbs/hhihc-hiring-parser.png',
    # Same: added 2026-12-12 when the four sites entered the snapshot
    # and the every-website-has-a-thumbnail guard caught the gap.
    'flask-dashboard-template': 'images/project-thumbs/flask-dashboard-template.png',
    'static-pages-template': 'images/project-thumbs/static-pages-template.png',
    'virginia-make-it-map': 'images/project-thumbs/virginia-make-it-map.png',
    'virginia-opportunities-map': 'images/project-thumbs/virginia-opportunities-map.png',
    'planisphere': 'images/project-thumbs/planisphere.png',
    'carrier-bill-dashboard': 'images/project-thumbs/carrier-bill-dashboard.png',
    'exif-scrub': 'images/project-thumbs/exif-scrub.png',
    'dry-ice-break-even-calculator': 'images/project-thumbs/dry-ice-break-even-calculator.png',
    'flutter-barcode-wizard': 'images/project-thumbs/flutter-barcode-wizard.png',
    'gmail-forensic-toolkit': 'images/project-thumbs/gmail-forensic-toolkit.png',
    'gmail-mock-inbox': 'images/project-thumbs/gmail-mock-inbox.png',
    'thatcrazybeeguy': 'images/project-thumbs/thatcrazybeeguy.png',
    # Pre-added 2026-12-17: demo went live before the snapshot bot
    # picked the repo up, so the guard passes when it does.
    'seo-site-auditor': 'images/project-thumbs/seo-site-auditor.png',
    # Pre-added 2026-12-19, same reason: qr-workbench is live on
    # Pages but not in the repo snapshot yet. The composite (dark
    # desktop + mobile from the repo's screenshots/) doubles as the
    # blog draft hero image.
    'qr-workbench': 'images/project-thumbs/qr-workbench.png',
    'local-first-ebook-reader': 'images/project-thumbs/local-first-ebook-reader.png',
}

# Wide thumbnails: repos whose card image is a desktop + mobile
# side-by-side composite (see below), rendered in the wider 9/4 thumb
# box instead of the standard 16:9 one. A repo lands here only with
# its composite file above and a mapping entry in PROJECT_THUMBNAILS.
# Captures are shot with prefers-color-scheme: dark, so a site with a
# dark variant shows dark and a light-only site renders its normal
# look — that is the convention, not a per-site choice. (Dark is the
# right default here: the site itself is dark-first and most of these
# pages have a dark variant; a light shot of a dark-capable page
# reads as the wrong theme.) Re-shoot a composite if its landing page
# changes materially, since a screenshot freezes the page at shoot time.
# 2026-11-25 pilot: whenwhere-biz-coming-soon — desktop 1920x1080 and
# mobile 390x844 viewport shots of the live page, composited at equal
# height with a 24px transparent gap (2443x1080 source, half-scaled
# to 1221x540 for the shipped file, ~2.26:1, no cropping). The page
# fits exactly one viewport at both sizes, so the shots are the whole
# page, not just the hero. First shot in light, corrected the same
# day to the dark variant (the page's Night & Gold theme has a real
# dark mode — verified by pixel-diff, mean delta ~219/255 — and the
# light shot showed the cream version). Rollout the same day: all 36
# Websites-tab cards are wide composites now, shot the same way (dark
# captures, same composite, half-scaled; ~10 MB total for the 36).
# 2026-11-29: vcard-workbench was the one site the rollout missed —
# its composite was shot and mapped then, so all 36 cards are wide now.
# floorplan-studio's mapping switched svg -> png with the rollout:
# the svg was the repo's own demo render, the png is the live editor.
# Still no thumbnail for
# enonymous1 and jpl-dev (both point at justinlyons.dev) — the
# "every repo with a live site has a thumbnail" line above is stale.
WIDE_THUMBNAILS = frozenset(
    {
        'local-first-ebook-reader',
        'achievement-trackers',
        'android-automations',
        'apps-script-samples',
        'dirt-bike-ghost-racer',
        'face-stretch-playground',
        'flask-dashboard-template',
        'floorplan-studio',
        'fuzzle',
        'gas-auditor',
        'gh-actions',
        'gmail-filter-builder',
        'godaddy-billing-analyzer',
        'gsa-mas-offer-checklist',
        'hhihc-redesign',
        'hhihc-staff',
        'virginia-sales-tax-map',
        'virginia-make-it-map',
        'virginia-opportunities-map',
        'planisphere',
        'carrier-bill-dashboard',
        'exif-scrub',
        'dry-ice-break-even-calculator',
        'flutter-barcode-wizard',
        'gmail-forensic-toolkit',
        'gmail-mock-inbox',
        'thatcrazybeeguy',
        'seo-site-auditor',
        'hhihc-hiring-parser',
        'intranet-dashboard',
        'json-insight',
        'landscape-manager',
        'ngo-eval-webapp',
        'number-chomper',
        'openscad-toolkit',
        'pdf-toolkit',
        'product-lookup-poc',
        'profileforge',
        'sms-toolkit',
        'snoodle-pop',
        'static-pages-template',
        'ss-space_marine_master_crafted',
        'tech6-cv-generator',
        'vcard-workbench',
        'qr-workbench',
        'video-optimizer-suite',
        'voice-generator',
        'walgreens-photo-prints',
        'web-backtalk',
        'web-conway-game-of-life',
        'web-mtg-draft',
        'web-privacy-export-viewer',
        'web-typing-trainer',
        'whenwhere-biz-coming-soon',
        'whenwhere-biz-main-site',
        'whenwhere-drone-light-shows',
        'windows-sandbox-toolkit',
        'workspace-monitor',
    }
)

# ========================================================================
# RETRO TOP 8 SHOWCASE
# ========================================================================
# Curated showcase for retro's Top 8 grid, not "most recently updated":
# recency churned with every push and surfaced modernized old repos
# instead of the work the portfolio is meant to lead with. Retro fills
# from recent repos only if a showcase repo is missing, so the grid
# still reaches 8. Curation lives here (not inline in retro.html) so
# both the list and the rule for filling it change in one place.
RETRO_SHOWCASE = [
    'repo-sync',
    'gas-auditor',
    'photo-stitcher',
    'voxel-portfolio',
    'sms-toolkit',
    'gsa-vendor-toolkit',
    'kalshi-recorder',
    'gsa-fcp-toolkit',
]

# Pokémon GO trainer card: the sidebar's Poké Ball icon opens a modal
# with the trainer name and friend code (the About highlights used to
# carry this line; it moved to the icon on 2026-11-21). The code is
# shown spaced for reading; the modal's Copy button copies digits only,
# which is what the game accepts.
POKEMON_GO = {'trainer': 'enonymous1', 'friend_code': '8456 7104 2978'}


# ========================================================================
# GLOSSARY
# ========================================================================
# One definition per Tools & Tech pill, exactly as drafted and approved
# 2026-10-28. Every pill in ABOUT_ME.tool_groups must have an entry here
# (a test enforces it), and every URL was verified to return 200 on
# 2026-10-28. Team Building and Mentorship have no official source, so
# their entries carry no URL and their modals show the definition only.
# Definitions describe the term itself; they make no claim about how
# the term is used in any project. Three terms (Jira, Agile, Project
# Management) also carry a worked-example link to the same blog post:
# they have no matching repos for the modal's "See it in use" row, so
# the post is their evidence. A test pins the slug to a real post and
# the term set to exactly those three.
_JIRA_EXAMPLE_URL = '/blog/configuring-jira-one-project-four-views/'
_JIRA_EXAMPLE_LABEL = 'Worked example: one project, four views'
GLOSSARY: dict[str, GlossaryEntry] = {
    'Python': GlossaryEntry(
        'A high-level, readable programming language; as a skill, '
        'designing, testing, and maintaining automation, data pipelines, '
        'and backend services — the glue language across systems, web, '
        'and data work.',
        'https://www.python.org/',
        icon='python',
    ),
    'JavaScript': GlossaryEntry(
        'The programming language of the web browser, used to make web '
        'pages interactive and, with Node.js, to write server-side code.',
        'https://tc39.es/ecma262/',
        icon='javascript',
    ),
    'TypeScript': GlossaryEntry(
        'A statically typed superset of JavaScript that catches bugs at '
        'compile time and compiles down to plain JavaScript.',
        'https://www.typescriptlang.org/',
        icon='typescript',
    ),
    'Java': GlossaryEntry(
        'A general-purpose, object-oriented language designed to run on many '
        'platforms via the Java Virtual Machine; long used for enterprise '
        'and Android development.',
        'https://dev.java/',
    ),
    'Kotlin': GlossaryEntry(
        'A concise, null-safe language for the Java Virtual Machine, '
        "and Google's preferred language for Android development.",
        'https://kotlinlang.org/',
        icon='kotlin',
    ),
    'Swift': GlossaryEntry(
        "Apple's programming language for iOS, macOS, and other Apple "
        'platforms, designed as a safer, faster successor to Objective-C.',
        'https://www.swift.org/',
        icon='swift',
    ),
    'Compose': GlossaryEntry(
        "Jetpack Compose, Google's declarative UI toolkit for building "
        'native Android interfaces in Kotlin.',
        'https://developer.android.com/compose',
        icon='jetpackcompose',
    ),
    'SwiftUI': GlossaryEntry(
        "Apple's declarative UI framework for building interfaces across "
        'iOS, macOS, and other Apple platforms in Swift.',
        'https://developer.apple.com/xcode/swiftui/',
    ),
    'Windows': GlossaryEntry(
        "Microsoft's desktop operating system, the standard environment "
        'for office IT, Active Directory administration, and PowerShell '
        'automation.',
        'https://www.microsoft.com/windows',
    ),
    'macOS': GlossaryEntry(
        "Apple's desktop operating system, Unix-based underneath, common "
        'in development and creative work.',
        'https://www.apple.com/macos/',
        icon='macos',
    ),
    'Linux': GlossaryEntry(
        'The open-source Unix-like operating system kernel and family of '
        'distributions that runs most servers, containers, and homelabs.',
        'https://www.linux.org/',
        icon='linux',
    ),
    'Flask': GlossaryEntry(
        'A lightweight Python web framework for building web applications '
        'and APIs, providing the core tools and leaving the rest to '
        'extensions.',
        'https://flask.palletsprojects.com/',
        icon='flask',
    ),
    'GitHub Actions': GlossaryEntry(
        "GitHub's built-in automation service for running tests, builds, "
        'and deployments in response to events like pushes and pull '
        'requests.',
        'https://github.com/features/actions',
        icon='githubactions',
    ),
    'Playwright': GlossaryEntry(
        'A cross-browser automation library for end-to-end testing, '
        'driving Chromium, Firefox, and WebKit with reliable auto-waiting.',
        'https://playwright.dev/',
    ),
    'Pandas': GlossaryEntry(
        'A Python library for working with tabular data: loading, cleaning, '
        'analyzing, and reshaping datasets.',
        'https://pandas.pydata.org/',
        icon='pandas',
    ),
    'SQLite': GlossaryEntry(
        'A self-contained, serverless, zero-configuration SQL database '
        'engine that stores an entire database in a single cross-platform file.',
        'https://www.sqlite.org/',
        icon='sqlite',
    ),
    'Parquet': GlossaryEntry(
        'An open-source, column-oriented binary file format for analytical '
        'datasets; as a skill, designing pipelines that use column pruning, '
        'predicate pushdown, and compression to cut storage and accelerate '
        'queries.',
        'https://parquet.apache.org/',
        icon='apacheparquet',
    ),
    'Android': GlossaryEntry(
        "Google's Linux-based operating system for phones and tablets; "
        'as a skill, designing, building, and deploying native apps in '
        'Kotlin and Jetpack Compose with Android Studio through Google Play.',
        'https://developer.android.com/',
        icon='android',
    ),
    'iOS': GlossaryEntry(
        "Apple's operating system for iPhone and iPad; as a skill, "
        'designing, building, and deploying native apps in Swift and '
        'SwiftUI with Xcode through the App Store lifecycle.',
        'https://developer.apple.com/ios/',
        icon='ios',
    ),
    'Flutter': GlossaryEntry(
        "Google's UI toolkit for building apps for mobile, web, and desktop "
        'from a single Dart codebase.',
        'https://flutter.dev/',
        icon='flutter',
    ),
    'Docker': GlossaryEntry(
        'A platform for packaging software and its dependencies into '
        'isolated containers that run consistently across machines.',
        'https://www.docker.com/',
        icon='docker',
    ),
    'Unraid': GlossaryEntry(
        'An operating system for home servers and network-attached storage, '
        'built around flexible drive pooling, Docker, and virtual machines.',
        'https://unraid.net/',
        icon='unraid',
    ),
    'AWS': GlossaryEntry(
        "Amazon's cloud platform, providing on-demand computing, storage, "
        'databases, and other infrastructure services over the internet.',
        'https://aws.amazon.com/',
    ),
    'Firebase': GlossaryEntry(
        "Google's platform for building web and mobile apps, providing "
        'hosting, databases, authentication, and other backend services.',
        'https://firebase.google.com/',
        icon='firebase',
    ),
    'Team Building': GlossaryEntry(
        'Developing psychological safety, shared operational habits, and '
        'cross-functional trust across technical specialists, so they '
        'collaborate effectively under routine delivery and high-pressure '
        'incident response.',
    ),
    'Agile': GlossaryEntry(
        'An iterative approach to software work prioritizing short feedback '
        'loops and continuous adaptation over rigid upfront plans, as set '
        'out in the Agile Manifesto.',
        'https://agilemanifesto.org/',
        example_url=_JIRA_EXAMPLE_URL,
        example_label=_JIRA_EXAMPLE_LABEL,
        detail_title='The 12 Principles behind the Agile Manifesto',
        detail_items=(
            (
                'Our highest priority is to satisfy the customer through early and continuous '
                'delivery of valuable software.'
            ),
            (
                'Welcome changing requirements, even late in development. Agile processes '
                "harness change for the customer's competitive advantage."
            ),
            (
                'Deliver working software frequently, from a couple of weeks to a couple of '
                'months, with a preference to the shorter timescale.'
            ),
            'Business people and developers must work together daily throughout the project.',
            (
                'Build projects around motivated individuals. Give them the environment and '
                'support they need, and trust them to get the job done.'
            ),
            (
                'The most efficient and effective method of conveying information to and within '
                'a development team is face-to-face conversation.'
            ),
            'Working software is the primary measure of progress.',
            (
                'Agile processes promote sustainable development. The sponsors, developers, and '
                'users should be able to maintain a constant pace indefinitely.'
            ),
            'Continuous attention to technical excellence and good design enhances agility.',
            'Simplicity, the art of maximizing the amount of work not done, is essential.',
            'The best architectures, requirements, and designs emerge from self-organizing teams.',
            (
                'At regular intervals, the team reflects on how to become more effective, then '
                'tunes and adjusts its behavior accordingly.'
            ),
        ),
        detail_attribution=(
            'Principles behind the Agile Manifesto, by the Agile Manifesto authors (2001).'
        ),
        detail_url='https://agilemanifesto.org/principles.html',
        detail_url_label='Read the principles at agilemanifesto.org',
    ),
    'Project Management': GlossaryEntry(
        'Planning, executing, and closing technology initiatives within '
        'defined scope, time, budget, and risk — delivering a finite '
        'technical outcome without disrupting production services.',
        'https://www.pmi.org/',
        example_url=_JIRA_EXAMPLE_URL,
        example_label=_JIRA_EXAMPLE_LABEL,
    ),
    'Mentorship': GlossaryEntry(
        'Guiding a less experienced technologist to accelerate technical '
        'mastery and production judgment — bridging knowing how a tool '
        'works and knowing how to apply it safely in a live environment.',
    ),
    'Git': GlossaryEntry(
        'The version-control system itself: free, open-source software '
        'that runs locally on your machine and tracks every change to '
        'a project, with full history available offline. Git needs no '
        'account and no server. GitHub is one optional place to host '
        'Git repositories online; GitLab and Bitbucket are alternatives.',
        'https://git-scm.com/',
        icon='git',
    ),
    'GitHub': GlossaryEntry(
        'A cloud hosting and collaboration platform built around Git '
        'repositories, adding pull requests, issues, code review, and '
        'Actions automation. GitHub is not Git: Git is the local '
        'version-control tool that works offline, and GitHub is '
        'Microsoft-owned remote storage and teamwork on top of it. '
        'GitLab and Bitbucket do the same job.',
        'https://github.com/',
        icon='github',
        # Verified 2026-12-20: public_repos and created_at from the
        # GitHub API, live sites and language counts from the repo
        # snapshot the grids render. Followers omitted: the count is
        # 1 and says nothing about the work.
        stats=(
            'enonymous1: 125 public repos, 57 live sites, on GitHub '
            'since 2013. Top languages by repo: Python 54, '
            'JavaScript 19, Kotlin 13, TypeScript 10 (Dec 2026).'
        ),
    ),
    'Jira': GlossaryEntry(
        "Atlassian's issue- and project-tracking tool, commonly used to "
        'plan sprints, track work, and manage software delivery.',
        'https://www.atlassian.com/software/jira',
        icon='jira',
        example_url=_JIRA_EXAMPLE_URL,
        example_label=_JIRA_EXAMPLE_LABEL,
    ),
    'React': GlossaryEntry(
        'A JavaScript library for building user interfaces from '
        'components; as a skill, structuring interactive front ends with '
        'typed props, state, and reusable views.',
        'https://react.dev/',
        icon='react',
    ),
    'MCP': GlossaryEntry(
        'Model Context Protocol, an open protocol that lets AI assistants '
        'call tools and read data from local or remote servers through a '
        'standard interface; as a skill, exposing a tool safely with a '
        'narrow, read-only surface.',
        'https://modelcontextprotocol.io/',
        icon='modelcontextprotocol',
    ),
    'DuckDB': GlossaryEntry(
        'An in-process analytical SQL database that queries Parquet and '
        'CSV files directly; as a skill, building local analytics over '
        'recorded datasets without running a database server.',
        'https://duckdb.org/',
        icon='duckdb',
    ),
    'PyTorch': GlossaryEntry(
        'An open-source deep learning framework; as a skill, training '
        'and evaluating models inside a disciplined backtesting pipeline '
        'with no-lookahead rules.',
        'https://pytorch.org/',
        icon='pytorch',
    ),
    'Polars': GlossaryEntry(
        'A fast DataFrame library written in Rust with lazy query '
        'execution; as a skill, reshaping and aggregating datasets too '
        'large or too slow for row-by-row Python.',
        'https://pola.rs/',
        icon='polars',
    ),
    'LightGBM': GlossaryEntry(
        'A gradient boosting framework for tabular data; as a skill, '
        'training fast tree models and judging them on out-of-sample '
        'results rather than training fit.',
        'https://lightgbm.readthedocs.io/',
    ),
    'Google Apps Script': GlossaryEntry(
        "Google's JavaScript platform for automating Sheets, Drive, and "
        'Gmail; as a skill, building form backends, watchlists, and '
        "scheduled jobs inside a client's existing Google Workspace.",
        'https://developers.google.com/apps-script',
        icon='googleappsscript',
    ),
    'PowerShell': GlossaryEntry(
        "Microsoft's shell and scripting language for Windows "
        'administration; as a skill, automating account, mailbox, and '
        'machine setup tasks that would otherwise be manual clicks.',
        'https://learn.microsoft.com/powershell/',
    ),
}


# ========================================================================
# ROLE DEFINITIONS
# ========================================================================
# Definitions for the three role pills under the name in the sidebar,
# exactly as drafted and approved 2026-10-29. Like Team Building and
# Mentorship, job titles have no official source, so these entries
# carry no URL and their modals show the definition only. Each entry
# states what the role is, then what it means in this portfolio's work.
ROLE_DEFINITIONS: dict[str, GlossaryEntry] = {
    'IT Manager': GlossaryEntry(
        "Directs an organization's IT infrastructure and technology "
        'solutions: support, onboarding, access, and the systems teams '
        'rely on day to day. At Millennium Partners, that means IT '
        'support for the headquarters and overseas field offices, '
        'onboarding and SharePoint access, and technical input on '
        'international projects and proposals.'
    ),
    'Automation Engineer': GlossaryEntry(
        'Builds software that replaces repetitive manual work: scripts '
        'and pipelines that collect, transform, and move data without '
        'someone doing it by hand. His tools automate GSA pricing and '
        'vendor data, message and photo archives, and video and '
        'market-data pipelines.'
    ),
    'Full-Stack Developer': GlossaryEntry(
        'Works across the whole of a web application: the user-facing '
        'interface, the server logic behind it, and the data it stores. '
        'His stack here is Flask and Jinja2 on the server with hand-written CSS and JavaScript '
        'on the front end, plus Android and iOS apps in Kotlin, Java, '
        'and Swift.'
    ),
}

# ========================================================================
# LOCATION FACTS
# ========================================================================
# Facts about Fredericksburg, VA for the sidebar location modal, drafted
# 2026-10-31 and checked against public sources before shipping. Three
# of the supplied drafts were corrected in that check, and the
# corrections are the shipped wording, so do not "fix" them back:
# - The tunnels' purpose is unconfirmed (city tourism copy calls it
#   speculation), so the entry frames the goods-moving claim as local
#   lore instead of stating it as fact.
# - The Embrey Dam marker gives 1,070 feet overall with a 770-foot
#   spillway, so the entry carries no length at all rather than the
#   supplied 770-foot total.
# - Planet Novak Rewind opened in July 2026 (no longer "launching"),
#   with 25 cabinets per the opening coverage, not 24, and the cabinets
#   run the original games on modern hardware, not native hardware.
LOCATION_FACTS = [
    {
        'title': 'The birth of the power chord',
        'body': (
            'At a sock hop at the Fredericksburg Armory, Link Wray '
            "improvised 'Rumble', the power chords and distortion that "
            'became modern rock guitar.'
        ),
    },
    {
        'title': 'The blueprint for the First Amendment',
        'body': (
            'In January 1777, Thomas Jefferson met with his advisory '
            'committee here to draft the Bill for Establishing Religious '
            'Freedom, later the Virginia Statute for Religious Freedom '
            'and the model for the First Amendment.'
        ),
    },
    {
        'title': 'The first Civil Rights stop',
        'body': (
            'Fredericksburg was the first stop of the Freedom Rides on '
            'May 4, 1961, as the riders traveled south from Washington, '
            'D.C. to challenge segregated bus terminals.'
        ),
    },
    {
        'title': 'A massive crossing to freedom',
        'body': (
            'In 1862, an estimated 10,000 enslaved people freed '
            'themselves by crossing the Rappahannock River to Union lines.'
        ),
    },
    {
        'title': 'Royal street names',
        'body': (
            'Named in 1728 for Frederick, Prince of Wales, the town '
            'named its streets after members of the royal family.'
        ),
    },
    {
        'title': 'The true Washington home',
        'body': (
            'George Washington moved to Ferry Farm, across the '
            'Rappahannock from Fredericksburg, in 1738 at age six, and '
            'spent most of his boyhood there.'
        ),
    },
    {
        'title': '19th-century big data',
        'body': (
            'Matthew Fontaine Maury, born in Spotsylvania County just '
            "outside Fredericksburg, aggregated thousands of ships' logs "
            'to chart ocean currents and winds around the world, an early '
            "form of crowdsourced data. He was known as the 'Pathfinder "
            "of the Seas'."
        ),
    },
    {
        'title': 'The hydroelectric shift',
        'body': (
            'In 1909-10, the Fredericksburg Water Power Company built '
            'the Ambursen-type Embrey Dam across the Rappahannock to '
            'generate hydroelectric power. It powered the region into '
            'the 1960s and was removed in 2004.'
        ),
    },
    {
        'title': 'The mystery tunnels',
        'body': (
            'Brick-lined passages run beneath downtown near the old '
            'river docks, with torch smudges still visible on their '
            'walls. Their purpose is unconfirmed; local lore says they '
            'moved goods from the docks to shops out of sight.'
        ),
    },
    {
        'title': 'The local maker hub',
        'body': (
            "The Central Rappahannock Regional Library's IdeaSpace, on "
            'Princess Anne Street, is a community fabrication lab with '
            '3D printers, a laser cutter, and an AV booth for prototyping '
            'and digital design.'
        ),
    },
    {
        'title': 'The 2026 arcade expansion',
        'body': (
            'Planet Novak Rewind opened at Spotsylvania Towne Centre in '
            'summer 2026, with 25 retro cabinets, Pac-Man, Donkey Kong, '
            'Mortal Kombat, and more, running the original games on '
            'modern hardware.'
        ),
    },
]
