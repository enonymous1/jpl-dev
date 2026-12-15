"""Services offered for freelance project work.

Each entry is one card on the Services tab: a name, an icon, a
one-line blurb, and the existing work that demonstrates it. A demo is
either a link (label + url) or a plain string, rendered as text with
no link, for work that is not public. The WhenWhere card is a
link-out, not a service: drone shows and event production are a
separate venture.
"""

SERVICES = [
    {
        'name': 'Automation & data pipelines',
        'icon': 'bi-gear',
        'blurb': (
            'Scripts that replace repetitive manual work: GSA pricing, '
            'vendor data, message and photo archives.'
        ),
        'demos': [
            {
                'label': 'gsa-vendor-toolkit',
                'url': 'https://github.com/enonymous1/gsa-vendor-toolkit',
            },
            {
                'label': 'procurement-crawler',
                'url': 'https://github.com/enonymous1/procurement-crawler',
            },
            {
                'label': 'photo-stitcher',
                'url': 'https://github.com/enonymous1/photo-stitcher',
            },
        ],
    },
    {
        'name': 'Dashboards & internal tools',
        'icon': 'bi-bar-chart',
        'blurb': (
            'Staff, inventory, and operations dashboards for small '
            'businesses — plus private, in-browser analyzers for '
            'sensitive documents.'
        ),
        'demos': [
            {
                'label': 'workspace-monitor',
                'url': 'https://github.com/enonymous1/workspace-monitor',
            },
            {'label': '208 Variety Store dashboard'},
            {
                'label': 'carrier-bill-dashboard',
                'url': 'https://enonymous1.github.io/carrier-bill-dashboard/',
            },
        ],
    },
    {
        'name': 'Video library optimization',
        'icon': 'bi-film',
        'blurb': (
            'HEVC batch conversion for Plex/Jellyfin, reclaiming disk without visible quality loss.'
        ),
        'demos': [
            {
                'label': 'video-optimizer-suite',
                'url': 'https://github.com/enonymous1/video-optimizer-suite',
            },
        ],
    },
    {
        'name': 'Google Sheets & Apps Script tools',
        'icon': 'bi-table',
        'blurb': 'Sheets-backed collectors and auditors.',
        'demos': [
            {
                'label': 'sheetcounter',
                'url': 'https://github.com/enonymous1/sheetcounter',
            },
        ],
    },
    {
        'name': 'Custom websites & web apps',
        'icon': 'bi-code-slash',
        'blurb': (
            'Flask and static sites, including client-side-only tools '
            'where your data never leaves the browser.'
        ),
        'demos': [
            {
                'label': 'vcard-workbench',
                'url': 'https://enonymous1.github.io/vcard-workbench/',
            },
            {'label': 'exif-scrub', 'url': 'https://enonymous1.github.io/exif-scrub/'},
            {'label': 'planisphere', 'url': 'https://enonymous1.github.io/planisphere/'},
            {'label': 'this site'},
        ],
    },
    {
        'name': 'Private, client-side tools',
        'icon': 'bi-shield-lock',
        'blurb': (
            'Tools that run entirely in the browser, with a '
            'content-security policy that makes "nothing is uploaded" '
            'verifiable, not just claimed.'
        ),
        'demos': [
            {
                'label': 'carrier-bill-dashboard',
                'url': 'https://enonymous1.github.io/carrier-bill-dashboard/',
            },
            {'label': 'exif-scrub', 'url': 'https://enonymous1.github.io/exif-scrub/'},
            {'label': 'planisphere', 'url': 'https://enonymous1.github.io/planisphere/'},
        ],
    },
]

WHENWHERE_CARD = {
    'name': 'Drone light shows & event production',
    'icon': 'bi-stars',
    'blurb': (
        'Weddings & events — drone shows, DJ & MC, sound & lighting. '
        'A separate venture, When&Where.'
    ),
    'url': 'https://whenwhere.biz/',
}
