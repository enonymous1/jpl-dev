// ── Homepage Projects grid ─────────────────────────────────────────────────
// Loads the repo inventory (via repo-loader.js), renders the curated
// "Start here" flagship strip, the Projects grid, and the Websites tab
// from the same list. Default order is curated: flagships first (in
// config order), then most recently pushed. Filter, search, topic, and
// sort combine, and any change collapses each grid back to its initial
// count. Card thumbnails come from the server-injected
// window.JPL_CONFIG.projectThumbnails map; only mapped repos get a
// thumbnail, never a placeholder box.
let selectedLanguage = 'All';
let selectedTopic = '';
let selectedTopicFamily = '';
let projectSearchQuery = '';
let projectSortKey = 'curated';
let projectsExpanded = false;
// How many cards show before the expand control appears. The threshold
// is a count, not a view: it applies to the full list and to any
// filtered list alike.
const PROJECTS_INITIAL_COUNT = 10;
const WEBSITES_INITIAL_COUNT = 12;
let allRepos = [];
let selectedWebsiteLanguage = 'All';
let selectedWebsiteTopic = '';
let selectedWebsiteTopicFamily = '';
let websiteSearchQuery = '';
let websiteSortKey = 'curated';
let websitesExpanded = false;

// Topic-axis filter chips: a curated set mirroring how screeners
// actually filter ("show me the Flask work"). Counts are computed from
// the loaded repos like the language chips, so they stay truthful; a
// topic with no repos in the tab gets no chip.
const CURATED_TOPICS = [
    { topic: 'flask', label: 'Flask' },
    { topic: 'cli', label: 'CLI tools' },
    { topic: 'android', label: 'Android' },
    { topic: 'github-actions', label: 'GitHub Actions' },
    { topic: 'sqlite', label: 'SQLite' },
    { topic: 'privacy', label: 'Privacy' },
];

function flagshipList() {
    return (window.JPL_CONFIG && window.JPL_CONFIG.flagships) || [];
}

// Curated order: flagships first in config order, everything else by
// last push, name as the stable tiebreak.
function sortCuratedRepos(repos) {
    const order = new Map(flagshipList().map((f, i) => [f.name, i]));
    return [...repos].sort((a, b) => {
        const ai = order.has(a.name) ? order.get(a.name) : Number.MAX_SAFE_INTEGER;
        const bi = order.has(b.name) ? order.get(b.name) : Number.MAX_SAFE_INTEGER;
        if (ai !== bi) return ai - bi;
        return (b.pushed_at || '').localeCompare(a.pushed_at || '')
            || a.name.toLowerCase().localeCompare(b.name.toLowerCase());
    });
}

function formatUpdated(iso) {
    if (!iso) return '';
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return '';
    return date.toLocaleDateString('en-US', { month: 'short', year: 'numeric', timeZone: 'UTC' });
}

// One matcher for both tabs: language, curated topic, and a search
// haystack of name, description, language, and topics.
function repoMatches(repo, language, query, topic, topicFamily = '') {
    if (language !== 'All' && (repo.language || 'Other') !== language) return false;
    if (topic && !(repo.topics || []).includes(topic)) return false;
    // Topic family (operating-system skills from the glossary modal):
    // windows matches windows, windows-11, windows-sandbox, and so on.
    if (topicFamily && !(repo.topics || []).some(
        (t) => t === topicFamily || t.startsWith(topicFamily + '-'))) return false;
    const q = query.trim().toLowerCase();
    if (!q) return true;
    const haystack = [repo.name, repo.description, repo.language, ...(repo.topics || [])]
        .filter(Boolean).join(' ').toLowerCase();
    return haystack.includes(q);
}

function renderRepoCard(repo, activeQuery = '', activeLanguage = 'All', why = '') {
    const githubUser = window.JPL_CONFIG.githubUser;
    const name       = escHtml(repo.name);
    const desc       = escHtml(repo.description || 'No description provided.');
    const lang       = escHtml(repo.language || '');
    const stars      = repo.stargazers_count || 0;
    const forks      = repo.forks_count || 0;
    // Pills capped at four total (language plus top three topics) so
    // the description keeps the card's attention.
    const topics     = (repo.topics || []).slice(0, lang ? 3 : 4).map(escHtml);
    const githubUrl  = escHtml(repo.html_url);

    const isFeatured  = (repo.topics || []).includes('featured');
    const statusBadge = isFeatured
        ? `<span class="badge-theme" style="background:#f59e0b;color:#000;border-color:#f59e0b;flex-shrink:0">&#9733; Featured</span>`
        : (lang ? `<span class="badge-theme" style="flex-shrink:0">${lang}</span>` : '');

    // The pills are buttons, not labels: clicking one filters the grid
    // the card sits in (see the card-pills section below). The pill
    // matching the active filter carries the same .active state as the
    // top chips.
    const langActive = lang !== '' && lang === activeLanguage;
    const langTag = lang
        ? `<button type="button" class="badge-theme repo-tag-btn${langActive ? ' active' : ''}" data-repo-language="${lang}" aria-pressed="${langActive}"><span class="lang-dot" style="background:${langColor(repo.language)}" aria-hidden="true"></span>${lang}</button>`
        : '';
    const techTags  = [langTag, ...topics.map(t => {
        const topicActive = activeQuery.trim().toLowerCase() === t.toLowerCase();
        return `<button type="button" class="badge-theme repo-tag-btn${topicActive ? ' active' : ''}" data-repo-topic="${t}" aria-pressed="${topicActive}">${t}</button>`;
    })].filter(Boolean).slice(0, 4).join('');
    const statsHtml = (stars + forks) > 0
        ? `<small style="color:var(--text-secondary);font-size:0.7rem;margin-left:0.25rem;">${stars > 0 ? `<i class="bi bi-star"></i>&nbsp;${stars}` : ''}${forks > 0 ? `&nbsp;<i class="bi bi-diagram-2"></i>&nbsp;${forks}` : ''}</small>`
        : '';
    const btnGithub   = `<a href="${githubUrl}" class="repo-btn" target="_blank" rel="noopener noreferrer" aria-label="Open ${name} on GitHub"><i class="bi bi-github"></i>GitHub</a>`;
    const siteUrl = repoSiteUrl(repo, githubUser);
    const btnSite = siteUrl
        ? `<a href="${escHtml(siteUrl)}" class="repo-btn" target="_blank" rel="noopener noreferrer" aria-label="Open live site for ${name}"><i class="bi bi-globe"></i>Live site</a>`
        : '';
    // The crawlable project page on this domain, for exactly the repos
    // that get one: a live site, not a fork or archived, and neither
    // this site nor the profile repo (mirrors config/project_pages.py).
    // Same tab: it is an internal link, and the card click handler
    // already lets real links navigate instead of opening the modal.
    const hasProjectPage = siteUrl && !repo.fork && !repo.archived
        && repo.name !== 'jpl-dev' && repo.name !== githubUser;
    const btnDetails = hasProjectPage
        ? `<a href="/projects/${encodeURIComponent(repo.name)}/" class="repo-btn" aria-label="Open ${name} project details"><i class="bi bi-file-text"></i>Details</a>`
        : '';
    // The two facts a screener checks first, on every card: is it
    // live, is it maintained.
    const updated = formatUpdated(repo.pushed_at);
    const metaHtml = `<p class="repo-card-meta">${siteUrl ? '<span class="live-badge"><span class="live-dot" aria-hidden="true"></span>Live</span>' : ''}${updated ? `<span>Updated ${updated}</span>` : ''}</p>`;
    const whyHtml = why ? `<p class="repo-card-why">${escHtml(why)}</p>` : '';
    const thumbnails = window.JPL_CONFIG.projectThumbnails || {};
    const wideThumbnails = window.JPL_CONFIG.wideThumbnails || [];
    const thumbClass = wideThumbnails.includes(repo.name)
        ? 'repo-card-thumb repo-card-thumb-wide'
        : 'repo-card-thumb';
    const thumb = thumbnails[repo.name]
        ? `<img class="${thumbClass}" src="/static/${escHtml(thumbnails[repo.name])}" alt="" loading="lazy">`
        : '';

    return `<div class="repo-card" data-repo-name="${name}" tabindex="0" role="button" aria-label="Preview ${name} repository" style="border-top-color:var(--primary-color)">${thumb}<div class="repo-card-body"><div class="repo-card-title"><span class="font-semibold text-sm">${name}${statsHtml}</span>${statusBadge}</div>${whyHtml}<p class="repo-card-desc">${desc}</p>${metaHtml}<div class="repo-card-footer"><div class="repo-card-tags flex flex-wrap gap-1">${techTags}</div><div class="repo-card-actions flex gap-1">${btnDetails}${btnGithub}${btnSite}</div></div></div></div>`;
}

// The "Start here" strip: flagship cards in config order, each with
// its one-line why. Shown only in the tab's default state; once the
// visitor searches, filters, or re-sorts, the strip steps aside so
// the grid they asked for is the whole answer.
function renderFlagships() {
    const strip = document.getElementById('flagship-strip');
    const grid = document.getElementById('flagship-grid');
    if (!strip || !grid) return;
    const defaultState = selectedLanguage === 'All' && !selectedTopic && !selectedTopicFamily
        && !projectSearchQuery.trim() && projectSortKey === 'curated';
    const cards = flagshipList()
        .map(f => ({ repo: allRepos.find(r => r.name === f.name), why: f.why }))
        .filter(entry => entry.repo);
    if (!defaultState || !cards.length) {
        strip.hidden = true;
        return;
    }
    grid.innerHTML = cards.map(entry => renderRepoCard(entry.repo, '', 'All', entry.why)).join('');
    strip.hidden = false;
}

function renderLanguageFilters(repos) {
    const container = document.getElementById('language-filters');
    if (!container) return;
    // Chips are derived from the loaded repos, never hardcoded: a new
    // language in a future repo gets a chip automatically, and a language
    // with no repos gets none.
    const counts = new Map();
    repos.forEach(r => {
        const lang = r.language || 'Other';
        counts.set(lang, (counts.get(lang) || 0) + 1);
    });
    const langs = [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
    const chip = (lang, count, showDot) => {
        const active = lang === selectedLanguage;
        const dot = showDot ? `<span class="lang-dot" style="background:${langColor(lang)}" aria-hidden="true"></span>` : '';
        return `<button type="button" class="language-filter-btn${active ? ' active' : ''}" data-language-filter="${escHtml(lang)}" aria-pressed="${active}">${dot}${escHtml(lang)} <span class="lang-count">${count}</span></button>`;
    };
    // The All pill leads the row with the total count: the default load
    // shows every project in every language, so the default state
    // needs a pill that says so.
    container.innerHTML = chip('All', repos.length, false) + langs.map(([lang, count]) => chip(lang, count, true)).join('');
    container.querySelectorAll('[data-language-filter]').forEach(btn => {
        btn.addEventListener('click', () => {
            const lang = btn.getAttribute('data-language-filter');
            selectedLanguage = (lang === selectedLanguage) ? 'All' : lang;
            projectsExpanded = false;
            syncLanguageChips();
            renderProjects();
        });
    });
}

// Topic chips for one tab. Rebuilt on selection change so the active
// state and counts always agree; counts come from the tab's repo set.
function renderTopicFilters(containerId, repos, selected, attr, onPick) {
    const container = document.getElementById(containerId);
    if (!container) return;
    container.innerHTML = CURATED_TOPICS.map(({ topic, label }) => {
        const count = repos.filter(r => (r.topics || []).includes(topic)).length;
        if (!count) return '';
        const active = topic === selected;
        return `<button type="button" class="language-filter-btn${active ? ' active' : ''}" ${attr}="${topic}" aria-pressed="${active}">${label} <span class="lang-count">${count}</span></button>`;
    }).join('');
    container.querySelectorAll(`[${attr}]`).forEach(btn => {
        btn.addEventListener('click', () => onPick(btn.getAttribute(attr)));
    });
}

function renderProjectTopicFilters() {
    renderTopicFilters('project-topic-filters', allRepos, selectedTopic, 'data-project-topic', (topic) => {
        selectedTopic = selectedTopic === topic ? '' : topic;
        selectedTopicFamily = '';
        projectsExpanded = false;
        renderProjectTopicFilters();
        renderProjects();
    });
}

function renderWebsiteTopicFilters() {
    const sites = allRepos.filter(r => hasWebsite(r, window.JPL_CONFIG.githubUser));
    renderTopicFilters('website-topic-filters', sites, selectedWebsiteTopic, 'data-website-topic', (topic) => {
        selectedWebsiteTopic = selectedWebsiteTopic === topic ? '' : topic;
        selectedWebsiteTopicFamily = '';
        websitesExpanded = false;
        renderWebsiteTopicFilters();
        renderWebsites();
    });
}

function syncClearButtons() {
    const projectsClear = document.getElementById('projects-search-clear');
    if (projectsClear) projectsClear.hidden = !projectSearchQuery;
    const websitesClear = document.getElementById('websites-search-clear');
    if (websitesClear) websitesClear.hidden = !websiteSearchQuery;
}

function renderProjects() {
    const gridEl = document.getElementById('projects-grid');
    const expandBtn = document.getElementById('projects-expand-btn');
    if (!gridEl || !expandBtn) return;
    renderFlagships();
    syncClearButtons();
    let filtered = allRepos.filter(r => repoMatches(r, selectedLanguage, projectSearchQuery, selectedTopic, selectedTopicFamily));
    if (projectSortKey === 'name') {
        filtered.sort((a, b) => a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
    } else if (projectSortKey === 'updated') {
        filtered.sort((a, b) => (b.pushed_at || '').localeCompare(a.pushed_at || '')
            || a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
    } else {
        filtered = sortCuratedRepos(filtered);
    }
    const shown = projectsExpanded ? filtered : filtered.slice(0, PROJECTS_INITIAL_COUNT);
    const query = projectSearchQuery.trim();
    const empty = query
        ? `No projects match &ldquo;${escHtml(query)}&rdquo;. Try a different search or filter.`
        : 'No repositories match those filters. Try clearing one.';
    gridEl.innerHTML = shown.length ? shown.map(r => renderRepoCard(r, projectSearchQuery, selectedLanguage)).join('') : `<p class="col-span-full text-center py-4 text-sm" style="color:var(--text-secondary)">${empty}</p>`;
    const countEl = document.getElementById('projects-count');
    if (countEl) {
        countEl.textContent = filtered.length === allRepos.length
            ? `${allRepos.length} public repositories`
            : `${filtered.length} of ${allRepos.length} public repositories`;
    }
    if (filtered.length > PROJECTS_INITIAL_COUNT) {
        expandBtn.hidden = false;
        expandBtn.setAttribute('aria-expanded', String(projectsExpanded));
        expandBtn.innerHTML = projectsExpanded
            ? 'Show fewer <i class="bi bi-chevron-up"></i>'
            : `Show all ${filtered.length} projects <i class="bi bi-chevron-down"></i>`;
    } else {
        expandBtn.hidden = true;
    }
}

async function loadHomepageProjects() {
    const gridEl = document.getElementById('projects-grid');
    if (!gridEl) return;
    const repos = await loadRepos(window.JPL_CONFIG.githubUser);
    if (!repos) {
        gridEl.innerHTML = `<p class="col-span-full text-center py-4 text-sm" style="color:var(--text-secondary)"><i class="bi bi-exclamation-circle mr-1"></i>Could not load GitHub repositories.</p>`;
        const websitesEl = document.getElementById('websites-grid');
        if (websitesEl) websitesEl.innerHTML = gridEl.innerHTML;
        return;
    }
    allRepos = filterActiveRepos(repos, window.JPL_CONFIG.githubUser);
    window.JPL.repos = allRepos;
    renderLanguageFilters(allRepos);
    renderProjectTopicFilters();
    renderWebsiteLanguageFilters(allRepos.filter(r => hasWebsite(r, window.JPL_CONFIG.githubUser)));
    renderWebsiteTopicFilters();
    renderProjects();
    renderWebsites();
}

// ── Websites tab ─────────────────────────────────────────────────────────
// Same cards, filtered to repos with a live site, capped at
// WEBSITES_INITIAL_COUNT with an expand control, mirroring Projects.
function websiteRepoMatches(repo, language, query, topic = '', topicFamily = '') {
    return repoMatches(repo, language, query, topic, topicFamily);
}

// Sort the Websites tab: 'curated' is flagships first then recency
// (the default, so Python flagships are not buried under HTML
// one-offs); 'web' keeps the old web-first order as an option;
// 'recent' is last-push first; 'name' is A-Z.
function sortWebsiteRepos(repos, sortKey) {
    if (sortKey === 'recent') {
        return [...repos].sort((a, b) => (b.pushed_at || '').localeCompare(a.pushed_at || '') || a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
    }
    if (sortKey === 'name') {
        return [...repos].sort((a, b) => a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
    }
    if (sortKey === 'web') {
        return sortWebsites(repos);
    }
    return sortCuratedRepos(repos);
}

function renderWebsiteLanguageFilters(sites) {
    const container = document.getElementById('website-language-filters');
    if (!container) return;
    const counts = new Map();
    sites.forEach(r => {
        const lang = r.language || 'Other';
        counts.set(lang, (counts.get(lang) || 0) + 1);
    });
    const langs = [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
    const chip = (lang, count, showDot) => {
        const active = lang === selectedWebsiteLanguage;
        const dot = showDot ? `<span class="lang-dot" style="background:${langColor(lang)}" aria-hidden="true"></span>` : '';
        return `<button type="button" class="language-filter-btn${active ? ' active' : ''}" data-website-language="${escHtml(lang)}" aria-pressed="${active}">${dot}${escHtml(lang)} <span class="lang-count">${count}</span></button>`;
    };
    container.innerHTML = chip('All', sites.length, false) + langs.map(([lang, count]) => chip(lang, count, true)).join('');
    container.querySelectorAll('[data-website-language]').forEach(btn => {
        btn.addEventListener('click', () => {
            const lang = btn.getAttribute('data-website-language');
            selectedWebsiteLanguage = (lang === selectedWebsiteLanguage) ? 'All' : lang;
            websitesExpanded = false;
            syncWebsiteLanguageChips();
            renderWebsites();
        });
    });
}

function renderWebsites() {
    const gridEl = document.getElementById('websites-grid');
    const expandBtn = document.getElementById('websites-expand-btn');
    if (!gridEl) return;
    syncClearButtons();
    const allSites = allRepos.filter(r => hasWebsite(r, window.JPL_CONFIG.githubUser));
    const sites = sortWebsiteRepos(
        allSites.filter(r => websiteRepoMatches(r, selectedWebsiteLanguage, websiteSearchQuery, selectedWebsiteTopic, selectedWebsiteTopicFamily)),
        websiteSortKey,
    );
    const shown = websitesExpanded ? sites : sites.slice(0, WEBSITES_INITIAL_COUNT);
    const query = websiteSearchQuery.trim();
    const empty = query
        ? `No websites match &ldquo;${escHtml(query)}&rdquo;. Try a different search or filter.`
        : 'No live websites match those filters. Try clearing one.';
    gridEl.innerHTML = shown.length ? shown.map(r => renderRepoCard(r, websiteSearchQuery, selectedWebsiteLanguage)).join('') : `<p class="col-span-full text-center py-4 text-sm" style="color:var(--text-secondary)">${empty}</p>`;
    const countEl = document.getElementById('websites-count');
    if (countEl) {
        countEl.textContent = sites.length === allSites.length
            ? `${allSites.length} live websites`
            : `${sites.length} of ${allSites.length} live websites`;
    }
    if (expandBtn) {
        if (sites.length > WEBSITES_INITIAL_COUNT) {
            expandBtn.hidden = false;
            expandBtn.setAttribute('aria-expanded', String(websitesExpanded));
            expandBtn.innerHTML = websitesExpanded
                ? 'Show fewer <i class="bi bi-chevron-up"></i>'
                : `Show all ${sites.length} websites <i class="bi bi-chevron-down"></i>`;
        } else {
            expandBtn.hidden = true;
        }
    }
}

// ── Card pills as filters ────────────────────────────────────────────────
// A topic pill sets the tab's search box (search already matches
// topics) and a language pill sets the tab's language filter. Clicking
// the same pill again clears it, like the top chips. One delegated
// listener: cards re-render on every filter change.
function toggleSearchQuery(currentQuery, topic) {
    return currentQuery.trim().toLowerCase() === topic.toLowerCase() ? '' : topic;
}

function toggleLanguageFilter(current, lang) {
    return lang === current ? 'All' : lang;
}

// Apply a filter chosen outside the grids (the glossary modal's
// "See it in use" buttons). Same state the card pills set, but set
// outright instead of toggled, and the other filters cleared: the
// modal's count assumes exactly this filter is active.
function applySkillFilter(tab, mode, value) {
    if (tab === 'websites') {
        selectedWebsiteLanguage = mode === 'language' ? value : 'All';
        websiteSearchQuery = mode === 'search' ? value : '';
        selectedWebsiteTopic = '';
        selectedWebsiteTopicFamily = mode === 'topic-family' ? value : '';
        websitesExpanded = false;
        syncWebsiteLanguageChips();
        renderWebsiteTopicFilters();
        const input = document.getElementById('websites-search');
        if (input) input.value = websiteSearchQuery;
        renderWebsites();
    } else {
        selectedLanguage = mode === 'language' ? value : 'All';
        projectSearchQuery = mode === 'search' ? value : '';
        selectedTopic = '';
        selectedTopicFamily = mode === 'topic-family' ? value : '';
        syncLanguageChips();
        renderProjectTopicFilters();
        const input = document.getElementById('projects-search');
        if (input) input.value = projectSearchQuery;
        projectsExpanded = false;
        renderProjects();
    }
}

function syncLanguageChips() {
    const container = document.getElementById('language-filters');
    if (!container) return;
    container.querySelectorAll('[data-language-filter]').forEach(b => {
        const isActive = b.getAttribute('data-language-filter') === selectedLanguage;
        b.classList.toggle('active', isActive);
        b.setAttribute('aria-pressed', String(isActive));
    });
}

function syncWebsiteLanguageChips() {
    const container = document.getElementById('website-language-filters');
    if (!container) return;
    container.querySelectorAll('[data-website-language]').forEach(b => {
        const isActive = b.getAttribute('data-website-language') === selectedWebsiteLanguage;
        b.classList.toggle('active', isActive);
        b.setAttribute('aria-pressed', String(isActive));
    });
}

// Wiring: only on pages that carry the grid (the homepage). The
// document guard keeps this file requireable under Node for tests.
if (typeof document !== 'undefined') {
    document.getElementById('projects-expand-btn')?.addEventListener('click', () => {
        projectsExpanded = !projectsExpanded;
        renderProjects();
    });
    document.getElementById('websites-expand-btn')?.addEventListener('click', () => {
        websitesExpanded = !websitesExpanded;
        renderWebsites();
    });
    document.getElementById('projects-search')?.addEventListener('input', (e) => {
        projectSearchQuery = e.target.value;
        selectedTopicFamily = '';
        projectsExpanded = false;
        renderProjects();
    });
    document.getElementById('projects-search-clear')?.addEventListener('click', () => {
        projectSearchQuery = '';
        const input = document.getElementById('projects-search');
        if (input) { input.value = ''; input.focus(); }
        projectsExpanded = false;
        renderProjects();
    });
    document.getElementById('projects-sort')?.addEventListener('change', (e) => {
        projectSortKey = e.target.value;
        projectsExpanded = false;
        renderProjects();
    });
    document.getElementById('websites-search')?.addEventListener('input', (e) => {
        websiteSearchQuery = e.target.value;
        selectedWebsiteTopicFamily = '';
        websitesExpanded = false;
        renderWebsites();
    });
    document.getElementById('websites-search-clear')?.addEventListener('click', () => {
        websiteSearchQuery = '';
        const input = document.getElementById('websites-search');
        if (input) { input.value = ''; input.focus(); }
        websitesExpanded = false;
        renderWebsites();
    });
    document.getElementById('websites-sort')?.addEventListener('change', (e) => {
        websiteSortKey = e.target.value;
        websitesExpanded = false;
        renderWebsites();
    });
    // Mobile filter toggle: chip rows start collapsed behind it on
    // small screens (CSS scopes the hiding to mobile, so desktop
    // always shows the chips whatever the class says).
    document.querySelectorAll('[data-filter-toggle]').forEach(btn => {
        btn.addEventListener('click', () => {
            const wrap = document.getElementById(btn.getAttribute('data-filter-toggle'));
            if (!wrap) return;
            const collapsed = wrap.classList.toggle('filters-collapsed');
            btn.setAttribute('aria-expanded', String(!collapsed));
        });
    });
    document.addEventListener('click', (e) => {
        const topicBtn = e.target.closest('[data-repo-topic]');
        const langBtn = topicBtn ? null : e.target.closest('[data-repo-language]');
        const btn = topicBtn || langBtn;
        if (!btn) return;
        const inWebsites = !!btn.closest('#websites-grid');
        if (topicBtn) {
            const topic = topicBtn.getAttribute('data-repo-topic');
            if (inWebsites) {
                websiteSearchQuery = toggleSearchQuery(websiteSearchQuery, topic);
                const input = document.getElementById('websites-search');
                if (input) input.value = websiteSearchQuery;
                websitesExpanded = false;
                renderWebsites();
            } else {
                projectSearchQuery = toggleSearchQuery(projectSearchQuery, topic);
                const input = document.getElementById('projects-search');
                if (input) input.value = projectSearchQuery;
                projectsExpanded = false;
                renderProjects();
            }
        } else {
            const lang = langBtn.getAttribute('data-repo-language');
            if (inWebsites) {
                selectedWebsiteLanguage = toggleLanguageFilter(selectedWebsiteLanguage, lang);
                websitesExpanded = false;
                syncWebsiteLanguageChips();
                renderWebsites();
            } else {
                selectedLanguage = toggleLanguageFilter(selectedLanguage, lang);
                projectsExpanded = false;
                syncLanguageChips();
                renderProjects();
            }
        }
    });
    document.addEventListener('DOMContentLoaded', loadHomepageProjects);
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        websiteRepoMatches, sortWebsiteRepos, sortCuratedRepos, repoMatches,
        formatUpdated, toggleSearchQuery, toggleLanguageFilter, renderRepoCard,
        CURATED_TOPICS, WEBSITES_INITIAL_COUNT,
    };
}
