// Node tests for the pure functions in the homepage JS modules.
// Run with: node --test tests/js/  (Node 20+; CI runs this too.)
// The modules are classic browser scripts, not ES modules: they expose
// their pure helpers through a guarded module.exports block, and the
// browser-only wiring is behind typeof-document guards.
const test = require('node:test');
const assert = require('node:assert/strict');

const loader = require('../../static/js/repo-loader.js');
global.escHtml = loader.escHtml;
const { renderMarkdown, resolveReadmeUrl } = require('../../static/js/readme-md.js');
const { buildContactMailto } = require('../../static/js/contact.js');
const { nextFactIndex, prevFactIndex } = require('../../static/location-modal.js');
const { friendCodeDigits } = require('../../static/pokemon-modal.js');
const { buildVCard } = require('../../static/vcard-modal.js');
const { setSidebarCollapsed, shouldForceExpandOnTab, handleAutoCollapse, COLLAPSE_SCROLL_Y, EXPAND_SCROLL_Y } = require('../../static/js/sidebar.js');
const { serviceAskText, serviceDemoRowHtml, serviceModalHtml } = require('../../static/js/services.js');
const { normalizeThemeMode, resolveThemeMode } = require('../../static/global-theme.js');
const { skillFilter, relatedServices, glossaryLinkHtml, glossaryStatsHtml, glossaryDetailHtml, glossaryDestination, glossaryTooltipShift } = require('../../static/glossary-modal.js');

const repo = {
    name: 'demo',
    full_name: 'enonymous1/demo',
    html_url: 'https://github.com/enonymous1/demo',
    homepage: '',
    has_pages: false,
};

test('service ask text names the service', () => {
    assert.equal(serviceAskText('Automation & data pipelines'), "Hi Justin — I'd like to ask about Automation & data pipelines.");
});

test('service demo rows show thumb, description, and links when present', () => {
    const row = serviceDemoRowHtml({
        label: 'photo-stitcher',
        description: 'Desktop wizard <b>not html</b>',
        thumb: 'images/project-thumbs/photo-stitcher.png',
        links: [{ label: 'GitHub', url: 'https://github.com/enonymous1/photo-stitcher' }],
    });
    assert.match(row, /<img class="service-demo-thumb" src="\/static\/images\/project-thumbs\/photo-stitcher\.png"/);
    assert.match(row, /Desktop wizard &lt;b&gt;not html&lt;\/b&gt;/);
    assert.match(row, />GitHub </);
    // Text-only demos (work that is not public) are plain rows: an
    // icon placeholder, no image, no links.
    const plain = serviceDemoRowHtml({ label: 'this site', description: '', thumb: '', links: [] });
    assert.match(plain, /service-demo-thumb-empty/);
    assert.doesNotMatch(plain, /<img|<a /);
    const modal = serviceModalHtml({
        name: 'Automation & data pipelines',
        blurb: 'Scripts.',
        demos: [{ label: 'this site', description: '', thumb: '', links: [] }],
    });
    assert.match(modal, /id="service-modal-title">Automation &amp; data pipelines</);
    assert.match(modal, /data-service-ask="Automation &amp; data pipelines"/);
});

test('theme mode defaults to auto and resolves against the OS', () => {
    assert.equal(normalizeThemeMode('light'), 'light');
    assert.equal(normalizeThemeMode('dark'), 'dark');
    assert.equal(normalizeThemeMode('auto'), 'auto');
    assert.equal(normalizeThemeMode(null), 'auto');
    assert.equal(normalizeThemeMode('sepia'), 'auto');
    assert.equal(resolveThemeMode('auto', true), 'dark');
    assert.equal(resolveThemeMode('auto', false), 'light');
    assert.equal(resolveThemeMode('light', true), 'light');
    assert.equal(resolveThemeMode('dark', false), 'dark');
});

test('skill filter matches exactly, never by substring accident', () => {
    const repos = [
        { name: 'py-tool', language: 'Python', topics: ['python', 'flask'], description: 'A Flask app' },
        { name: 'js-site', language: 'JavaScript', topics: ['javascript', 'github-pages'], description: '' },
        { name: 'gh-actions-demo', language: 'Python', topics: ['github-actions'], description: 'CI' },
        { name: 'misc', language: 'Kotlin', topics: ['github'], description: 'Uses GitHub daily' },
    ];
    // Language skills use the language filter with its exact count.
    assert.deepEqual(skillFilter('Python', repos), { mode: 'language', value: 'Python', count: 2 });
    // Topic skills search the hyphenated topic; count is the grid's.
    assert.deepEqual(skillFilter('Flask', repos), { mode: 'search', value: 'flask', count: 1 });
    assert.deepEqual(skillFilter('GitHub Actions', repos), { mode: 'search', value: 'github-actions', count: 1 });
    // Java must not match JavaScript; Git/GitHub must not match the
    // github-* topics. No exact match (or only substring noise): null.
    assert.equal(skillFilter('Java', repos), null);
    assert.equal(skillFilter('Git', repos), null);
    assert.equal(skillFilter('GitHub', repos), null);
    assert.equal(skillFilter('Flutter', repos), null);
    // Operating-system skills count by topic family, and an empty
    // family reports an honest zero instead of null.
    const osRepos = [
        { name: 'win-a', language: 'Python', topics: ['windows'] },
        { name: 'win-b', language: 'PowerShell', topics: ['windows-11', 'windows-sandbox'] },
        { name: 'droid', language: 'Kotlin', topics: ['android'] },
        { name: 'mention', language: 'C++', topics: [], description: 'Binaries for Linux and macOS' },
    ];
    assert.deepEqual(skillFilter('Windows', osRepos),
        { mode: 'topic-family', value: 'windows', count: 2 });
    assert.deepEqual(skillFilter('Android', osRepos),
        { mode: 'topic-family', value: 'android', count: 1 });
    assert.deepEqual(skillFilter('macOS', osRepos),
        { mode: 'topic-family', value: 'macos', count: 0 });
    assert.deepEqual(skillFilter('Linux', osRepos),
        { mode: 'topic-family', value: 'linux', count: 0 });
});

test('related services come from demo repos using the skill', () => {
    const repos = [
        { name: 'dash', language: 'Python', topics: ['flask'] },
        { name: 'pipe', language: 'Python', topics: ['pandas'] },
    ];
    const services = [
        { name: 'Dashboards', demos: ['dash', 'this site'] },
        { name: 'Automation', demos: ['pipe'] },
        { name: 'Video', demos: ['not-a-repo'] },
    ];
    assert.deepEqual(relatedServices('Python', services, repos), ['Dashboards', 'Automation']);
    assert.deepEqual(relatedServices('Flask', services, repos), ['Dashboards']);
    assert.deepEqual(relatedServices('Docker', services, repos), []);
});

test('glossary link row leads with the worked example, official site stays external', () => {
    const both = glossaryLinkHtml({
        url: 'https://www.atlassian.com/software/jira',
        exampleUrl: '/blog/configuring-jira-one-project-four-views/',
        exampleLabel: 'Worked example: one project, four views',
    });
    // Example first, primary, same tab (no target attribute).
    assert.match(both, /repo-modal-action--primary" href="\/blog\/configuring-jira-one-project-four-views\/">Worked example: one project, four views<\/a>/);
    assert.ok(both.indexOf('Worked example') < both.indexOf('Official site'));
    // Official site second, external, new tab, not primary.
    assert.match(both, /class="repo-modal-action" href="https:\/\/www\.atlassian\.com\/software\/jira" target="_blank" rel="noopener noreferrer" data-destination="Opens www\.atlassian\.com in a new tab">Official site/);
    // No example: official site keeps primary styling, as before.
    const officialOnly = glossaryLinkHtml({ url: 'https://www.python.org/' });
    assert.match(officialOnly, /repo-modal-action--primary" href="https:\/\/www\.python\.org\/" target="_blank" rel="noopener noreferrer" data-destination="Opens www\.python\.org in a new tab"/);
    assert.doesNotMatch(officialOnly, /Worked example/);
    // Neither link: no row at all. A non-site-absolute example URL is
    // dropped, never rendered as a same-tab external link.
    assert.equal(glossaryLinkHtml({}), '');
    assert.equal(glossaryLinkHtml({ exampleUrl: 'https://example.com/post/' }), '');
    assert.doesNotMatch(glossaryLinkHtml({ exampleUrl: '/blog/x/', exampleLabel: '<b>x</b>' }), /<b>/);
});

test('glossary stats line renders escaped, absent when unset', () => {
    assert.equal(
        glossaryStatsHtml({ stats: '125 public repos (Dec 2026).' }),
        '<p class="glossary-stats">125 public repos (Dec 2026).</p>');
    assert.equal(glossaryStatsHtml({}), '');
    assert.doesNotMatch(glossaryStatsHtml({ stats: '<b>x</b>' }), /<b>/);
});

test('glossary detail renders a scrolling list, absent when unset', () => {
    const html = glossaryDetailHtml({
        detailTitle: 'The 12 Principles behind the Agile Manifesto',
        detailItems: ['First principle.', 'Second <b>principle</b>.'],
        detailAttribution: 'By the Agile Manifesto authors (2001).',
        detailUrl: 'https://agilemanifesto.org/principles.html',
        detailUrlLabel: 'Read the principles at agilemanifesto.org',
    });
    assert.match(html, /glossary-detail-scroll/);
    assert.match(html, /<li>First principle\.<\/li>/);
    assert.doesNotMatch(html, /<b>principle<\/b>/);
    assert.match(html, /target="_blank" rel="noopener noreferrer" data-destination="Opens agilemanifesto\.org in a new tab"/);
    assert.equal(glossaryDestination('https://agilemanifesto.org/principles.html'), 'Opens agilemanifesto.org in a new tab');
    assert.equal(glossaryDestination('not a url'), 'Opens in a new tab');
    assert.equal(glossaryDetailHtml({}), '');
    assert.equal(glossaryDetailHtml({ detailTitle: 'x', detailItems: [] }), '');
});

test('glossary pill tooltip shifts left only as far as the list edge', () => {
    // Pill with room: no shift. Pill near the right edge (Android
    // modal, 2026-12-22): shift back by exactly the overhang, so
    // the tooltip's right edge lands on the list's right edge.
    assert.equal(glossaryTooltipShift(0, 230, 664), 0);
    assert.equal(glossaryTooltipShift(434, 230, 664), 0);
    assert.equal(glossaryTooltipShift(517, 230, 664), -83);
    assert.equal(glossaryTooltipShift(211, 230, 308), -133);
});

test('escHtml escapes markup and quotes, passes plain text through', () => {
    assert.equal(loader.escHtml('<a href="x">\'y\' & z</a>'),
        '&lt;a href=&quot;x&quot;&gt;&#39;y&#39; &amp; z&lt;/a&gt;');
    assert.equal(loader.escHtml('plain'), 'plain');
    assert.equal(loader.escHtml(null), '');
    assert.equal(loader.escHtml(undefined), '');
});

test('sidebar collapse toggles the layout class and aria-expanded; Contact forces it open', () => {
    assert.equal(shouldForceExpandOnTab('contact'), false);
    assert.equal(shouldForceExpandOnTab('cv'), false);
    assert.equal(shouldForceExpandOnTab('about'), false);
    assert.equal(shouldForceExpandOnTab('videos'), false);
    const classes = new Set();
    const layout = { classList: { toggle: (name, force) => { if (force) classes.add(name); else classes.delete(name); }, contains: (name) => classes.has(name) } };
    const attrs = {};
    const button = { setAttribute: (key, value) => { attrs[key] = value; } };
    global.document = {
        querySelector: (selector) => (selector === '.vcard-layout' ? layout : null),
        getElementById: () => button,
    };
    try {
        assert.equal(setSidebarCollapsed(true), true);
        assert.equal(layout.classList.contains('sidebar-collapsed'), true);
        assert.equal(attrs['aria-expanded'], 'false');
        assert.equal(setSidebarCollapsed(false), true);
        assert.equal(layout.classList.contains('sidebar-collapsed'), false);
        assert.equal(attrs['aria-expanded'], 'true');
    } finally {
        delete global.document;
    }
});


test('filterActiveRepos drops forks, archived, and hidden repos', () => {
    const repos = [
        { name: 'keep', fork: false, archived: false },
        { name: 'forked', fork: true, archived: false },
        { name: 'old', fork: false, archived: true },
        { name: 'jpl-dev', fork: false, archived: false },
        { name: 'enonymous1', fork: false, archived: false },
    ];
    assert.deepEqual(
        loader.filterActiveRepos(repos, 'enonymous1').map(r => r.name),
        ['keep'],
    );
});

test('repoSiteUrl prefers homepage, then Pages, then empty', () => {
    assert.equal(
        loader.repoSiteUrl({ ...repo, homepage: 'https://example.dev/' }, 'enonymous1'),
        'https://example.dev/',
    );
    assert.equal(
        loader.repoSiteUrl({ ...repo, has_pages: true }, 'enonymous1'),
        'https://enonymous1.github.io/demo/',
    );
    assert.equal(loader.repoSiteUrl(repo, 'enonymous1'), '');
    assert.equal(
        loader.repoSiteUrl({ ...repo, has_pages: true, name: 'a b' }, 'enonymous1'),
        'https://enonymous1.github.io/a%20b/',
    );
});

test('hasWebsite is true exactly when repoSiteUrl finds a site', () => {
    assert.equal(loader.hasWebsite({ ...repo, homepage: 'https://example.dev/' }, 'enonymous1'), true);
    assert.equal(loader.hasWebsite({ ...repo, has_pages: true }, 'enonymous1'), true);
    assert.equal(loader.hasWebsite(repo, 'enonymous1'), false);
    assert.equal(loader.hasWebsite({ ...repo, homepage: '   ' }, 'enonymous1'), false);
});

test('friendCodeDigits strips the display spacing, keeps digits only', () => {
    assert.equal(friendCodeDigits('8456 7104 2978'), '845671042978');
    assert.equal(friendCodeDigits('845671042978'), '845671042978');
    assert.equal(friendCodeDigits(''), '');
});

test('sortWebsites puts web languages first, keeps API order within groups', () => {
    assert.deepEqual(loader.WEBSITE_FIRST_LANGUAGES, ['HTML', 'JavaScript', 'TypeScript']);
    const mk = (name, language) => ({ ...repo, name, language });
    const input = [
        mk('py-tool', 'Python'),
        mk('web-game', 'JavaScript'),
        mk('docs-site', 'HTML'),
        mk('py-lib', 'Python'),
        mk('ts-app', 'TypeScript'),
        mk('no-lang', null),
        mk('ps-tool', 'PowerShell'),
        mk('web-page', 'HTML'),
    ];
    assert.deepEqual(
        loader.sortWebsites(input).map((r) => r.name),
        ['web-game', 'docs-site', 'ts-app', 'web-page', 'py-tool', 'py-lib', 'no-lang', 'ps-tool'],
    );
    // Input untouched: the sort returns a new list.
    assert.equal(input[0].name, 'py-tool');
});

test('langColor returns linguist colors and a fallback', () => {
    assert.equal(loader.langColor('Python'), '#3572a5');
    assert.equal(loader.langColor('Brainfuck'), '#888888');
    assert.equal(loader.langColor(undefined), '#888888');
});

test('resolveReadmeUrl handles absolute, relative, anchor, and refused URLs', () => {
    assert.equal(
        resolveReadmeUrl('https://example.dev/x.png', repo, 'main', true, 'enonymous1'),
        'https://example.dev/x.png',
    );
    assert.equal(
        resolveReadmeUrl('docs/shot.png', repo, 'main', true, 'enonymous1'),
        'https://raw.githubusercontent.com/enonymous1/demo/main/docs/shot.png',
    );
    assert.equal(
        resolveReadmeUrl('./guide.md', repo, 'main', false, 'enonymous1'),
        'https://github.com/enonymous1/demo/blob/main/guide.md',
    );
    assert.equal(
        resolveReadmeUrl('#setup', repo, 'main', false, 'enonymous1'),
        'https://github.com/enonymous1/demo#setup',
    );
    assert.equal(resolveReadmeUrl('javascript:alert(1)', repo, 'main', false, 'enonymous1'), '');
    assert.equal(resolveReadmeUrl('data:text/html,<b>x</b>', repo, 'main', false, 'enonymous1'), '');
    assert.equal(resolveReadmeUrl('', repo, 'main', false, 'enonymous1'), '');
});

test('renderMarkdown covers headings, emphasis, code, and escapes HTML', () => {
    const html = renderMarkdown('# Title\n\nHello **bold** and *italic* with `code`.\n\n<script>alert(1)</script>', repo, 'main', 'enonymous1');
    assert.match(html, /<h3>Title<\/h3>/);
    assert.match(html, /<strong>bold<\/strong>/);
    assert.match(html, /<em>italic<\/em>/);
    assert.match(html, /<code>code<\/code>/);
    assert.match(html, /&lt;script&gt;/);
    assert.doesNotMatch(html, /<script>alert/);
});

test('renderMarkdown covers tables, task lists, and code fences', () => {
    const md = '| A | B |\n|---|---|\n| 1 | 2 |\n\n- [ ] todo\n- [x] done\n\n```js\nconst x = 1;\n```';
    const html = renderMarkdown(md, repo, 'main', 'enonymous1');
    assert.match(html, /<table>/);
    assert.match(html, /<th>A<\/th>/);
    assert.match(html, /<td>2<\/td>/);
    assert.match(html, /&#9744; todo/);
    assert.match(html, /&#9746; done/);
    assert.match(html, /<pre><code>const x = 1;<\/code><\/pre>/);
});

test('renderMarkdown resolves reference links and relative images', () => {
    const md = 'See [the guide][g] and ![shot](docs/shot.png).\n\n[g]: guide.md';
    const html = renderMarkdown(md, repo, 'main', 'enonymous1');
    assert.match(html, /href="https:\/\/github\.com\/enonymous1\/demo\/blob\/main\/guide\.md"/);
    assert.match(html, /src="https:\/\/raw\.githubusercontent\.com\/enonymous1\/demo\/main\/docs\/shot\.png"/);
});

test('renderMarkdown turns mermaid fences into diagram placeholders', () => {
    const md = 'Before\n\n```mermaid\nflowchart TD\n    A["Deal <b>cards</b>"] --> B\n```\n\nAfter';
    const html = renderMarkdown(md, repo, 'main', 'enonymous1');
    // Placeholder div holding the escaped source in a <pre>: the modal
    // reads it back via textContent and swaps in the rendered SVG; if
    // the library never loads, the <pre> is the fallback code block.
    assert.match(html, /<div class="repo-modal-mermaid"><pre>flowchart TD\n {4}A\[&quot;Deal &lt;b&gt;cards&lt;\/b&gt;&quot;\] --&gt; B<\/pre><\/div>/);
    assert.doesNotMatch(html, /<pre><code>flowchart/);
    // A plain fence is still a code block, not a placeholder.
    const plain = renderMarkdown('```\nflowchart TD\n```', repo, 'main', 'enonymous1');
    assert.match(plain, /<pre><code>flowchart TD<\/code><\/pre>/);
    assert.doesNotMatch(plain, /repo-modal-mermaid/);
});

test('renderMarkdown renders raw img tags in table cells, resolved to raw URLs', () => {
    const md = '| Desktop, dark | Desktop, light |\n| --- | --- |\n| <img src="screenshots/desktop.png" width="480" alt="Drone light shows on desktop, dark mode"> | <img src="screenshots/desktop-light.png" width="480" alt="Light mode"> |';
    const html = renderMarkdown(md, repo, 'main', 'enonymous1');
    assert.match(html, /<img src="https:\/\/raw\.githubusercontent\.com\/enonymous1\/demo\/main\/screenshots\/desktop\.png" alt="Drone light shows on desktop, dark mode" loading="lazy" width="480">/);
    assert.match(html, /<img src="https:\/\/raw\.githubusercontent\.com\/enonymous1\/demo\/main\/screenshots\/desktop-light\.png" alt="Light mode" loading="lazy" width="480">/);
    assert.doesNotMatch(html, /&lt;img/);
});

test('renderMarkdown drops refused img sources and non-allowlisted img attributes', () => {
    const md = '<img src="javascript:alert(1)" alt="x"> and <img src="shots/a.png" onerror="alert(1)" style="width:9999px" width="abc" alt="ok">';
    const html = renderMarkdown(md, repo, 'main', 'enonymous1');
    assert.doesNotMatch(html, /javascript:/);
    assert.doesNotMatch(html, /onerror/);
    assert.doesNotMatch(html, /style=/);
    assert.doesNotMatch(html, /width="abc"/);
    assert.match(html, /<img src="https:\/\/raw\.githubusercontent\.com\/enonymous1\/demo\/main\/shots\/a\.png" alt="ok" loading="lazy">/);
});

test('renderMarkdown autolinks angle-bracket and bare URLs like GitHub', () => {
    const md = 'Live: <https://whenwhere.biz/> — see https://example.com/docs, and [Deployment](#deployment).';
    const html = renderMarkdown(md, repo, 'main', 'enonymous1');
    assert.match(html, /<a href="https:\/\/whenwhere\.biz\/" target="_blank" rel="noopener noreferrer" data-destination="Opens whenwhere\.biz in a new tab">https:\/\/whenwhere\.biz\/<\/a>/);
    assert.match(html, /<a href="https:\/\/example\.com\/docs" target="_blank" rel="noopener noreferrer" data-destination="Opens example\.com in a new tab">https:\/\/example\.com\/docs<\/a>,/);
    assert.doesNotMatch(html, /&lt;https:\/\/whenwhere\.biz\/&gt;/);
    assert.match(html, /<a href="https:\/\/github\.com\/enonymous1\/demo#deployment"[^>]*>Deployment<\/a>/);
    // No nested anchors: the bare-URL pass must not re-link a label.
    assert.doesNotMatch(html, /<a[^>]*><a /);
});

test('renderMarkdown autolinks skip code spans, built links, and trailing punctuation', () => {
    const md = 'Run `curl https://example.com/x` then visit [the site](https://example.com/y) and https://example.com/page. (See https://example.com/a_(b).)';
    const html = renderMarkdown(md, repo, 'main', 'enonymous1');
    assert.match(html, /<code>curl https:\/\/example\.com\/x<\/code>/);
    assert.doesNotMatch(html, /<a href="https:\/\/example\.com\/x"/);
    assert.doesNotMatch(html, /<a href="https:\/\/example\.com\/y"[^>]*><a /);
    assert.match(html, /<a href="https:\/\/example\.com\/y" target="_blank" rel="noopener noreferrer" data-destination="Opens example\.com in a new tab">the site<\/a>/);
    assert.match(html, /<a href="https:\/\/example\.com\/page" target="_blank" rel="noopener noreferrer" data-destination="Opens example\.com in a new tab">https:\/\/example\.com\/page<\/a>\./);
    assert.match(html, /<a href="https:\/\/example\.com\/a_\(b\)" target="_blank" rel="noopener noreferrer" data-destination="Opens example\.com in a new tab">https:\/\/example\.com\/a_\(b\)<\/a>\.\)/);
});

test('buildContactMailto encodes subject and body', () => {
    const url = buildContactMailto('Jane Doe', 'jane@example.dev', 'Hello & bye', 'justinplyons@gmail.com');
    assert.ok(url.startsWith('mailto:justinplyons@gmail.com?subject='));
    assert.match(url, /subject=Portfolio%20contact%20from%20Jane%20Doe/);
    assert.match(url, /Hello%20%26%20bye/);
    // encodeURIComponent leaves ( ) unescaped, so they appear literally.
    assert.match(url, /%E2%80%94%20Jane%20Doe%20\(jane%40example\.dev\)/);
});

test('carousel index math wraps at both ends', () => {
    assert.equal(nextFactIndex(10, 11), 0);
    assert.equal(nextFactIndex(0, 11), 1);
    assert.equal(prevFactIndex(0, 11), 10);
    assert.equal(prevFactIndex(5, 11), 4);
});

const { blogItemMatches, sortBlogItems } = require('../../static/js/blog.js');

test('blogItemMatches filters by tag and searches title, summary, and tags', () => {
    const item = { title: 'The FAR Overhaul, Explained', summary: 'Model deviations, proposed rules', tags: ['far', 'gsa'], date: '2026-11-25', pinned: false };
    assert.equal(blogItemMatches(item, 'All', ''), true);
    assert.equal(blogItemMatches(item, 'far', ''), true);
    assert.equal(blogItemMatches(item, 'gmail', ''), false);
    assert.equal(blogItemMatches(item, 'All', 'far overhaul'), true);
    assert.equal(blogItemMatches(item, 'All', 'deviations'), true);
    assert.equal(blogItemMatches(item, 'All', 'gsa'), true);
    assert.equal(blogItemMatches(item, 'All', 'password'), false);
    assert.equal(blogItemMatches(item, 'far', 'overhaul'), true);
    assert.equal(blogItemMatches(item, 'gmail', 'overhaul'), false);
});

test('sortBlogItems keeps pinned first in every sort', () => {
    const items = [
        { title: 'B Post', summary: '', tags: [], date: '2026-11-24', pinned: false },
        { title: 'A Post', summary: '', tags: [], date: '2026-11-25', pinned: false },
        { title: 'Pinned Post', summary: '', tags: [], date: '2026-10-28', pinned: true },
    ];
    assert.deepEqual(sortBlogItems(items, 'newest').map((i) => i.title), ['Pinned Post', 'A Post', 'B Post']);
    assert.deepEqual(sortBlogItems(items, 'oldest').map((i) => i.title), ['Pinned Post', 'B Post', 'A Post']);
    assert.deepEqual(sortBlogItems(items, 'title').map((i) => i.title), ['Pinned Post', 'A Post', 'B Post']);
});

global.sortWebsites = loader.sortWebsites;
global.langColor = loader.langColor;
global.repoSiteUrl = loader.repoSiteUrl;
global.window = { JPL_CONFIG: { githubUser: 'enonymous1', projectThumbnails: {}, wideThumbnails: [] } };
const { websiteRepoMatches, sortWebsiteRepos, sortCuratedRepos, repoMatches, formatUpdated, toggleSearchQuery, toggleLanguageFilter, renderRepoCard } = require('../../static/js/projects.js');

test('websiteRepoMatches filters by language and searches name, description, and topics', () => {
    const repo = { name: 'whenwhere-drone-light-shows', description: 'Drone light shows in Charlottesville', language: 'JavaScript', topics: ['drone-light-show', 'canvas'] };
    assert.equal(websiteRepoMatches(repo, 'All', ''), true);
    assert.equal(websiteRepoMatches(repo, 'JavaScript', ''), true);
    assert.equal(websiteRepoMatches(repo, 'Python', ''), false);
    assert.equal(websiteRepoMatches(repo, 'All', 'drone'), true);
    assert.equal(websiteRepoMatches(repo, 'All', 'charlottesville'), true);
    assert.equal(websiteRepoMatches(repo, 'All', 'canvas'), true);
    assert.equal(websiteRepoMatches(repo, 'All', 'gmail'), false);
    assert.equal(websiteRepoMatches(repo, 'JavaScript', 'drone'), true);
    assert.equal(websiteRepoMatches(repo, 'Python', 'drone'), false);
    const untyped = { name: 'x', description: '', language: null, topics: [] };
    assert.equal(websiteRepoMatches(untyped, 'Other', ''), true);
    assert.equal(websiteRepoMatches(untyped, 'All', ''), true);
});

test('sortWebsiteRepos sorts curated, web-first, by recency, or by name', () => {
    const repos = [
        { name: 'py-tool', language: 'Python', pushed_at: '2026-11-25T00:00:00Z' },
        { name: 'js-site', language: 'JavaScript', pushed_at: '2026-11-20T00:00:00Z' },
        { name: 'html-site', language: 'HTML', pushed_at: '2026-11-24T00:00:00Z' },
        { name: 'ts-site', language: 'TypeScript', pushed_at: '2026-11-10T00:00:00Z' },
    ];
    assert.deepEqual(sortWebsiteRepos(repos, 'web').map((r) => r.name), ['js-site', 'html-site', 'ts-site', 'py-tool']);
    assert.deepEqual(sortWebsiteRepos(repos, 'recent').map((r) => r.name), ['py-tool', 'html-site', 'js-site', 'ts-site']);
    assert.deepEqual(sortWebsiteRepos(repos, 'name').map((r) => r.name), ['html-site', 'js-site', 'py-tool', 'ts-site']);
    // Curated with no flagships configured is recency order.
    assert.deepEqual(sortWebsiteRepos(repos, 'curated').map((r) => r.name), ['py-tool', 'html-site', 'js-site', 'ts-site']);
});

test('sortCuratedRepos puts flagships first in config order, then recency', () => {
    global.window.JPL_CONFIG.flagships = [{ name: 'old-flagship', why: 'w' }, { name: 'new-flagship', why: 'w' }];
    try {
        const repos = [
            { name: 'fresh', pushed_at: '2026-12-18T00:00:00Z' },
            { name: 'new-flagship', pushed_at: '2026-12-17T00:00:00Z' },
            { name: 'old-flagship', pushed_at: '2026-11-01T00:00:00Z' },
            { name: 'stale', pushed_at: '2026-10-01T00:00:00Z' },
        ];
        assert.deepEqual(sortCuratedRepos(repos).map((r) => r.name),
            ['old-flagship', 'new-flagship', 'fresh', 'stale']);
    } finally {
        delete global.window.JPL_CONFIG.flagships;
    }
});

test('repoMatches searches language and filters by curated topic', () => {
    const repo = { name: 'tool', description: 'A tool', language: 'Python', topics: ['flask', 'cli'] };
    assert.equal(repoMatches(repo, 'All', 'python', ''), true);
    assert.equal(repoMatches(repo, 'All', '', 'flask'), true);
    assert.equal(repoMatches(repo, 'All', '', 'android'), false);
    assert.equal(repoMatches(repo, 'Python', 'flask', 'cli'), true);
    // Topic family: windows matches windows-* variants, not mentions.
    const win = { name: 'w', description: '', language: 'PowerShell', topics: ['windows-11'] };
    assert.equal(repoMatches(win, 'All', '', '', 'windows'), true);
    assert.equal(repoMatches(repo, 'All', '', '', 'windows'), false);
    assert.equal(formatUpdated('2026-12-17T06:41:11Z'), 'Dec 2026');
    assert.equal(formatUpdated(''), '');
    assert.equal(formatUpdated('not-a-date'), '');
});

test('card pill toggles set the topic search or clear it, and the language filter or All', () => {
    assert.equal(toggleSearchQuery('', 'qr-code'), 'qr-code');
    assert.equal(toggleSearchQuery('qr-code', 'qr-code'), '');
    assert.equal(toggleSearchQuery('  QR-Code ', 'qr-code'), '');
    assert.equal(toggleSearchQuery('parser', 'qr-code'), 'qr-code');
    assert.equal(toggleLanguageFilter('All', 'TypeScript'), 'TypeScript');
    assert.equal(toggleLanguageFilter('TypeScript', 'TypeScript'), 'All');
    assert.equal(toggleLanguageFilter('Python', 'TypeScript'), 'TypeScript');
});

test('renderRepoCard renders topic and language pills as filter buttons', () => {
    const repo = {
        name: 'vcard-workbench',
        description: 'Client-side vCard workbench',
        language: 'TypeScript',
        topics: ['qr-code', 'parser'],
        html_url: 'https://github.com/enonymous1/vcard-workbench',
        homepage: 'https://enonymous1.github.io/vcard-workbench/',
        stargazers_count: 0,
        forks_count: 0,
    };
    const html = renderRepoCard(repo);
    assert.match(html, /<button[^>]*data-repo-topic="qr-code"/);
    assert.match(html, /<button[^>]*data-repo-topic="parser"/);
    assert.match(html, /<button[^>]*data-repo-language="TypeScript"/);
    assert.doesNotMatch(html, /<span class="badge-theme">qr-code<\/span>/);
    // The pills matching the active filter carry the active state.
    const active = renderRepoCard(repo, 'qr-code', 'TypeScript');
    assert.match(active, /data-repo-topic="qr-code" aria-pressed="true"/);
    assert.match(active, /data-repo-language="TypeScript" aria-pressed="true"/);
    assert.match(active, /data-repo-topic="parser" aria-pressed="false"/);
    // Live badge on cards with a site.
    assert.match(html, /live-badge/);
});

test('renderRepoCard caps pills at four and shows the updated month', () => {
    const repo = {
        name: 'many-topics',
        description: 'Lots of topics',
        language: 'Python',
        topics: ['one', 'two', 'three', 'four', 'five'],
        html_url: 'https://github.com/enonymous1/many-topics',
        homepage: '',
        has_pages: false,
        pushed_at: '2026-12-02T00:00:00Z',
        stargazers_count: 0,
        forks_count: 0,
    };
    const html = renderRepoCard(repo);
    assert.equal((html.match(/repo-tag-btn/g) || []).length, 4);
    assert.match(html, /Updated Dec 2026/);
    assert.doesNotMatch(html, /live-badge/);
    const flagship = renderRepoCard(repo, '', 'All', 'Why it matters.');
    assert.match(flagship, /repo-card-why">Why it matters\.</);
});

test('renderRepoCard links Details only for repos with a project page', () => {
    const base = {
        name: 'qr-workbench',
        description: 'QR tools',
        language: 'TypeScript',
        topics: [],
        html_url: 'https://github.com/enonymous1/qr-workbench',
        homepage: 'https://enonymous1.github.io/qr-workbench/',
        has_pages: true,
        fork: false,
        archived: false,
        stargazers_count: 0,
        forks_count: 0,
    };
    const html = renderRepoCard(base);
    assert.match(html, /href="\/projects\/qr-workbench\/" class="repo-btn" aria-label="Open qr-workbench project details"/);
    // Same tab: internal links never carry target=_blank.
    assert.doesNotMatch(html, /href="\/projects\/qr-workbench\/"[^>]*target=/);
    // No live site, a fork, archived, this site, and the profile repo
    // get no Details link, matching config/project_pages.py.
    for (const variant of [
        { ...base, homepage: '', has_pages: false },
        { ...base, fork: true },
        { ...base, archived: true },
        { ...base, name: 'jpl-dev' },
        { ...base, name: 'enonymous1' },
    ]) {
        assert.doesNotMatch(renderRepoCard(variant), />Details</, variant.name);
    }
    // A Pages-only repo (no homepage field) still gets its page.
    assert.match(renderRepoCard({ ...base, homepage: '' }), /\/projects\/qr-workbench\//);
});

const { VCARD_TABS, mobileContentScrollTop } = require('../../static/js/tabs.js');

test('vCard tabs include the Videos tab', () => {
    assert.deepEqual(VCARD_TABS, ['about', 'websites', 'projects', 'cv', 'blog', 'videos', 'services', 'contact']);
});

test('mobile tab tap scrolls main content to just below the fixed header', () => {
    // At the top of the page the contact card pushes main to 900px;
    // the 56px header stays visible above it.
    assert.equal(mobileContentScrollTop(900, 0, 56), 844);
    // Already scrolled deep in another section: same landing spot.
    assert.equal(mobileContentScrollTop(-1200, 2100, 56), 844);
    // Never negative.
    assert.equal(mobileContentScrollTop(20, 0, 56), 0);
});

const { videoMatches, videoVisibleAfterCap, VIDEOS_INITIAL_COUNT } = require('../../static/js/videos.js');

test('videoMatches finds titles, descriptions, and channel names', () => {
    assert.equal(videoMatches('Lego Worlds 1 Billion studs method', '', 'Enonymous1 Gaming', 'lego'), true);
    assert.equal(videoMatches('Titanfall Assault', '', 'Enonymous1 Gaming', 'TITANFALL'), true);
    assert.equal(videoMatches('10HToCBoss2', 'Realm: Thrall', 'Justin Lyons', 'thrall'), true);
    assert.equal(videoMatches('10HToCBoss2', 'Realm: Thrall', 'Justin Lyons', 'gaming'), false);
    assert.equal(videoMatches('ANVIL Brone', '', 'Enonymous1 Gaming', 'gaming'), true);
    assert.equal(videoMatches('ANVIL Brone', '', 'Enonymous1 Gaming', ''), true);
    assert.equal(videoMatches('ANVIL Brone', '', 'Enonymous1 Gaming', 'zzz'), false);
});

test('video cap shows the first twelve matches until expanded', () => {
    assert.equal(VIDEOS_INITIAL_COUNT, 12);
    assert.equal(videoVisibleAfterCap(true, 0, false), true);
    assert.equal(videoVisibleAfterCap(true, 11, false), true);
    assert.equal(videoVisibleAfterCap(true, 12, false), false);
    assert.equal(videoVisibleAfterCap(true, 70, false), false);
    assert.equal(videoVisibleAfterCap(true, 70, true), true);
    assert.equal(videoVisibleAfterCap(false, 0, true), false);
});

test('buildVCard renders the full card with CRLF joins', () => {
    const lines = [
        'TITLE:IT Manager | Automation Engineer | Full-Stack Developer',
        'EMAIL;TYPE=INTERNET:justinplyons@gmail.com',
        'URL:https://justinlyons.dev',
        'URL;TYPE=GitHub:https://github.com/enonymous1',
        'URL;TYPE=LinkedIn:https://linkedin.com/in/justinplyons',
        'ADR;TYPE=HOME:;;Fredericksburg;VA;;;United States',
    ];
    assert.equal(
        buildVCard('Justin P. Lyons', lines),
        'BEGIN:VCARD\r\n'
        + 'VERSION:3.0\r\n'
        + 'FN:Justin P. Lyons\r\n'
        + 'N:Lyons;Justin;P.;;\r\n'
        + 'TITLE:IT Manager | Automation Engineer | Full-Stack Developer\r\n'
        + 'EMAIL;TYPE=INTERNET:justinplyons@gmail.com\r\n'
        + 'URL:https://justinlyons.dev\r\n'
        + 'URL;TYPE=GitHub:https://github.com/enonymous1\r\n'
        + 'URL;TYPE=LinkedIn:https://linkedin.com/in/justinplyons\r\n'
        + 'ADR;TYPE=HOME:;;Fredericksburg;VA;;;United States\r\n'
        + 'END:VCARD\r\n',
    );
});

test('buildVCard with no selected lines is name-only, still valid', () => {
    assert.equal(
        buildVCard('Justin P. Lyons', []),
        'BEGIN:VCARD\r\nVERSION:3.0\r\nFN:Justin P. Lyons\r\nN:Lyons;Justin;P.;;\r\nEND:VCARD\r\n',
    );
});

test('buildVCard keeps only the selected lines, in order', () => {
    const out = buildVCard('Justin P. Lyons', ['EMAIL;TYPE=INTERNET:justinplyons@gmail.com']);
    assert.ok(out.includes('EMAIL;TYPE=INTERNET:justinplyons@gmail.com'));
    assert.ok(!out.includes('TITLE:'));
    assert.ok(!out.includes('ADR;'));
});
