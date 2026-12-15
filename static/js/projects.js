// ── Homepage Projects grid ─────────────────────────────────────────────────
// Loads the repo inventory (via repo-loader.js), renders the grid with
// language filter chips, search, sort, and the expand control, and
// renders the Websites tab from the same list filtered to repos with
// a live site. The grid shows one list in API order (sorted by last
// key is therefore a no-op by design, not a missing feature. Filter,
// search, and sort combine, and any change collapses the grid back to
// the first PROJECTS_INITIAL_COUNT. Card thumbnails come from the
// server-injected window.JPL_CONFIG.projectThumbnails map; only mapped
// repos get a thumbnail, never a placeholder box.
let selectedLanguage = 'All';
let projectSearchQuery = '';
let projectSortKey = 'updated';
let projectsExpanded = false;
// How many projects show before the expand control appears. The
// threshold is a count, not a view: it applies to the full list and
// to any language-filtered list alike.
const PROJECTS_INITIAL_COUNT = 10;
let allRepos = [];
let selectedWebsiteLanguage = 'All';
let websiteSearchQuery = '';
let websiteSortKey = 'web';

function renderRepoCard(repo, activeQuery = '', activeLanguage = 'All') {
    const githubUser = window.JPL_CONFIG.githubUser;
    const name       = escHtml(repo.name);
    const desc       = escHtml(repo.description || 'No description provided.');
    const lang       = escHtml(repo.language || '');
    const stars      = repo.stargazers_count || 0;
    const forks      = repo.forks_count || 0;
    const topics     = (repo.topics || []).slice(0, 6).map(escHtml);
    const githubUrl  = escHtml(repo.html_url);

    const isFeatured  = (repo.topics || []).includes('featured');
    const statusBadge = isFeatured
        ? `<span class="badge-theme" style="background:#f59e0b;color:#000;border-color:#f59e0b;flex-shrink:0">&#9733; Featured</span>`
        : (lang ? `<span class="badge-theme" style="flex-shrink:0">${lang}</span>` : '');

    // The pills are buttons, not labels: clicking one filters the grid
    // the card sits in (see the card-pills section below) — a topic
    // pill sets the tab's search box, the language pill sets its
    // language filter. The pill matching the active filter carries
    // the same .active state as the top chips.
    const langActive = lang !== '' && lang === activeLanguage;
    const langTag = lang
        ? `<button type="button" class="badge-theme repo-tag-btn${langActive ? ' active' : ''}" data-repo-language="${lang}" aria-pressed="${langActive}"><span class="lang-dot" style="background:${langColor(repo.language)}" aria-hidden="true"></span>${lang}</button>`
        : '';
    const techTags  = [langTag, ...topics.map(t => {
        const topicActive = activeQuery.trim().toLowerCase() === t.toLowerCase();
        return `<button type="button" class="badge-theme repo-tag-btn${topicActive ? ' active' : ''}" data-repo-topic="${t}" aria-pressed="${topicActive}">${t}</button>`;
    })].filter(Boolean).slice(0, 7).join('');
    const statsHtml = (stars + forks) > 0
        ? `<small style="color:var(--text-secondary);font-size:0.7rem;margin-left:0.25rem;">${stars > 0 ? `<i class="bi bi-star"></i>&nbsp;${stars}` : ''}${forks > 0 ? `&nbsp;<i class="bi bi-diagram-2"></i>&nbsp;${forks}` : ''}</small>`
        : '';
    const btnGithub   = `<a href="${githubUrl}" class="repo-btn" target="_blank" rel="noopener noreferrer" aria-label="Open ${name} on GitHub"><i class="bi bi-github"></i>GitHub</a>`;
    const siteUrl = repoSiteUrl(repo, githubUser);
    const btnSite = siteUrl
        ? `<a href="${escHtml(siteUrl)}" class="repo-btn" target="_blank" rel="noopener noreferrer" aria-label="Open Pages site for ${name}"><i class="bi bi-globe"></i>Pages site</a>`
        : '';
    const thumbnails = window.JPL_CONFIG.projectThumbnails || {};
    const wideThumbnails = window.JPL_CONFIG.wideThumbnails || [];
    const thumbClass = wideThumbnails.includes(repo.name)
        ? 'repo-card-thumb repo-card-thumb-wide'
        : 'repo-card-thumb';
    const thumb = thumbnails[repo.name]
        ? `<img class="${thumbClass}" src="/static/${escHtml(thumbnails[repo.name])}" alt="" loading="lazy">`
        : '';

    return `<div class="repo-card" data-repo-name="${name}" tabindex="0" role="button" aria-label="Preview ${name} repository" style="border-top-color:var(--primary-color)">${thumb}<div class="repo-card-body"><div class="repo-card-title"><span class="font-semibold text-sm">${name}${statsHtml}</span>${statusBadge}</div><p class="repo-card-desc">${desc}</p><div class="repo-card-footer"><div class="repo-card-tags flex flex-wrap gap-1">${techTags}</div><div class="repo-card-actions flex gap-1">${btnGithub}${btnSite}</div></div></div></div>`;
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
    // needs a pill that says so. Clicking it clears any language
    // filter; the toggle logic already makes that a no-op when All is
    // already selected.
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

function renderProjects() {
    const gridEl = document.getElementById('projects-grid');
    const expandBtn = document.getElementById('projects-expand-btn');
    if (!gridEl || !expandBtn) return;
    const noRepos = (msg) => `<p class="col-span-full text-center py-4 text-sm" style="color:var(--text-secondary)">${msg}</p>`;
    let filtered = selectedLanguage === 'All'
        ? [...allRepos]
        : allRepos.filter(r => (r.language || 'Other') === selectedLanguage);
    const query = projectSearchQuery.trim().toLowerCase();
    if (query) {
        filtered = filtered.filter(r => {
            const haystack = [r.name, r.description, ...(r.topics || [])].filter(Boolean).join(' ').toLowerCase();
            return haystack.includes(query);
        });
    }
    if (projectSortKey === 'name') {
        filtered.sort((a, b) => a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
    } else if (projectSortKey === 'stars') {
        // Ties (most repos have 0 stars) fall back to name order so the
        // result is stable instead of looking shuffled.
        filtered.sort((a, b) => (b.stargazers_count || 0) - (a.stargazers_count || 0) || a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
    }
    const shown = projectsExpanded ? filtered : filtered.slice(0, PROJECTS_INITIAL_COUNT);
    const empty = query
        ? `No projects match &ldquo;${escHtml(projectSearchQuery.trim())}&rdquo;. Try a different search or language.`
        : selectedLanguage === 'All'
            ? 'No repositories found.'
            : `No ${escHtml(selectedLanguage)} repositories. Try a different language.`;
    gridEl.innerHTML = shown.length ? shown.map(r => renderRepoCard(r, projectSearchQuery, selectedLanguage)).join('') : noRepos(empty);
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
    // One list, in API order (sorted by last push). The 'featured'
    // topic still earns a card its star badge in renderRepoCard.
    allRepos = filterActiveRepos(repos, window.JPL_CONFIG.githubUser);
    window.JPL.repos = allRepos;
    renderLanguageFilters(allRepos);
    renderWebsiteLanguageFilters(allRepos.filter(r => hasWebsite(r, window.JPL_CONFIG.githubUser)));
    renderProjects();
    renderWebsites();
}

// ── Websites tab: search, sort, and language pills ──────────────────────
// A website-grid repo matches when its language is the selected one
// ('All' matches everything) and the query appears in its name,
// description, or topics. A repo with no language counts as 'Other'.
function websiteRepoMatches(repo, language, query) {
    if (language !== 'All' && (repo.language || 'Other') !== language) return false;
    const q = query.trim().toLowerCase();
    if (!q) return true;
    const haystack = [repo.name, repo.description, ...(repo.topics || [])].filter(Boolean).join(' ').toLowerCase();
    return haystack.includes(q);
}

// Sort the Websites tab: 'web' keeps the web-first order (HTML,
// JavaScript, TypeScript first, API order inside each group);
// 'recent' is last-push first; 'name' is A-Z. Ties fall back to name
// so the result is stable instead of looking shuffled.
function sortWebsiteRepos(repos, sortKey) {
    if (sortKey === 'recent') {
        return [...repos].sort((a, b) => (b.pushed_at || '').localeCompare(a.pushed_at || '') || a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
    }
    if (sortKey === 'name') {
        return [...repos].sort((a, b) => a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
    }
    return sortWebsites(repos);
}

function renderWebsiteLanguageFilters(sites) {
    const container = document.getElementById('website-language-filters');
    if (!container) return;
    // Chips are derived from the loaded site repos, never hardcoded:
    // a new language in a future site gets a chip automatically, and
    // a language with no sites gets none.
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
            syncWebsiteLanguageChips();
            renderWebsites();
        });
    });
}

// The Websites tab: the same cards, filtered to repos with a live
// site (homepage field or GitHub Pages) and shown in full — no expand
// control. Search, sort, and the language pills combine, mirroring
// the Projects tab. Renders from the same allRepos list the Projects
// tab uses, so it stays in sync with it for free.
function renderWebsites() {
    const gridEl = document.getElementById('websites-grid');
    if (!gridEl) return;
    const sites = sortWebsiteRepos(
        allRepos.filter(r => hasWebsite(r, window.JPL_CONFIG.githubUser))
            .filter(r => websiteRepoMatches(r, selectedWebsiteLanguage, websiteSearchQuery)),
        websiteSortKey,
    );
    const noSites = (msg) => `<p class="col-span-full text-center py-4 text-sm" style="color:var(--text-secondary)">${msg}</p>`;
    const query = websiteSearchQuery.trim();
    const empty = query
        ? `No websites match &ldquo;${escHtml(query)}&rdquo;. Try a different search or language.`
        : selectedWebsiteLanguage === 'All'
            ? 'No live websites found.'
            : `No ${escHtml(selectedWebsiteLanguage)} websites. Try a different language.`;
    gridEl.innerHTML = sites.length ? sites.map(r => renderRepoCard(r, websiteSearchQuery, selectedWebsiteLanguage)).join('') : noSites(empty);
    const countEl = document.getElementById('websites-count');
    if (countEl) {
        const total = allRepos.filter(r => hasWebsite(r, window.JPL_CONFIG.githubUser)).length;
        countEl.textContent = sites.length === total ? `${total} live websites` : `${sites.length} of ${total} live websites`;
    }
}

// ── Card pills as filters ────────────────────────────────────────────────
// A topic pill sets the tab's search box (search already matches
// topics, so no new matching logic is needed) and a language pill
// sets the tab's language filter. Clicking the same pill again
// clears it, like the top chips. The wiring is one delegated
// listener: the cards are re-rendered on every filter change, so
// per-card listeners would be lost on the next render.
function toggleSearchQuery(currentQuery, topic) {
    return currentQuery.trim().toLowerCase() === topic.toLowerCase() ? '' : topic;
}

function toggleLanguageFilter(current, lang) {
    return lang === current ? 'All' : lang;
}

// Apply a filter chosen outside the grids (the glossary modal's
// "See it in use" buttons). Same state the card pills set, but set
// outright instead of toggled, and the other filter cleared: the
// modal's count assumes exactly this filter is active, so the grid
// must show exactly that many.
function applySkillFilter(tab, mode, value) {
    if (tab === 'websites') {
        selectedWebsiteLanguage = mode === 'language' ? value : 'All';
        websiteSearchQuery = mode === 'search' ? value : '';
        syncWebsiteLanguageChips();
        const input = document.getElementById('websites-search');
        if (input) input.value = websiteSearchQuery;
        renderWebsites();
    } else {
        selectedLanguage = mode === 'language' ? value : 'All';
        projectSearchQuery = mode === 'search' ? value : '';
        syncLanguageChips();
        const input = document.getElementById('projects-search');
        if (input) input.value = projectSearchQuery;
        projectsExpanded = false;
        renderProjects();
    }
}

// Refresh the top language chips' active state from the current
// selection, without re-rendering them. Shared by the chip click
// handlers and the card-pill handler below.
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
    document.getElementById('projects-search')?.addEventListener('input', (e) => {
        projectSearchQuery = e.target.value;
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
        renderWebsites();
    });
    document.getElementById('websites-sort')?.addEventListener('change', (e) => {
        websiteSortKey = e.target.value;
        renderWebsites();
    });
    // Card pills filter the grid they sit in: a topic pill sets the
    // tab's search box (and the box's value, so the filter is visible
    // and clearable), a language pill sets the tab's language filter.
    // The modal's own delegated click ignores clicks on buttons, so
    // a pill click never opens the preview.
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
                syncWebsiteLanguageChips();
                renderWebsites();
            } else {
                selectedLanguage = toggleLanguageFilter(selectedLanguage, lang);
                syncLanguageChips();
                projectsExpanded = false;
                renderProjects();
            }
        }
    });
    document.addEventListener('DOMContentLoaded', loadHomepageProjects);
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { websiteRepoMatches, sortWebsiteRepos, toggleSearchQuery, toggleLanguageFilter, renderRepoCard };
}
