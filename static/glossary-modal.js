// Glossary and role definition modal, shared by the homepage and the
// blog post pages: both render the sidebar include, whose role pills
// and (on the homepage) Tools & Tech pills open this modal. Page data
// travels in window.GLOSSARY_DATA = {terms, roles, services}, set by
// an inline script before this file loads; the frozen site has no
// live Python runtime. Same interaction contract as the project
// preview: backdrop and close-button clicks and Escape close it, and
// focus returns to the pill that opened it. Entries without a URL
// (Team Building, Mentorship, and all three roles) show the definition
// with no link row. An entry may also carry a worked example on this
// site (exampleUrl/exampleLabel): it renders next to Official site as
// a same-tab link, on blog pages as well as the homepage, because it
// points at a post rather than at a homepage tab.
//
// On the homepage, a skill modal also gets a "See it in use" row:
// buttons to the Projects/Websites/Videos/Services tabs, each shown
// only when related content actually exists, with counts computed
// from the same data the tabs render. Matching is exact (language or
// topic), never substring search alone, so Java does not match
// JavaScript and Git does not match every github-* topic. Blog pages
// have no tabs to point at, so the row never renders there.

// Destination label for modal link-outs, shown in the custom
// tooltip bubble (data-destination, styled in vcard.css): the
// hostname it opens, and that it opens in a new tab. Falls back to
// a plain new-tab note when the URL does not parse.
function glossaryDestination(url) {
    try {
        return `Opens ${new URL(url).hostname} in a new tab`;
    } catch {
        return 'Opens in a new tab';
    }
}

function glossaryEscHtml(s) {
    return String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

// The link row under the definition: Official site (external, new
// tab) and, when the entry carries one, a worked example on this
// site (internal, same tab). The example URL must be site-absolute;
// anything else is dropped rather than rendered, so an external URL
// can never slip in as a same-tab link. Returns '' when the entry
// has neither link.
function glossaryLinkHtml(entry) {
    const links = [];
    if (entry.exampleUrl && entry.exampleUrl.startsWith('/')) {
        const label = entry.exampleLabel || 'Worked example';
        links.push(`<a class="repo-modal-action repo-modal-action--primary" href="${glossaryEscHtml(entry.exampleUrl)}">${glossaryEscHtml(label)}</a>`);
    }
    if (entry.url) {
        // Official site keeps the primary styling unless a worked
        // example is present, in which case the example leads.
        const primary = links.length ? '' : ' repo-modal-action--primary';
        links.push(`<a class="repo-modal-action${primary}" href="${glossaryEscHtml(entry.url)}" target="_blank" rel="noopener noreferrer" data-destination="${glossaryEscHtml(glossaryDestination(entry.url))}">Official site <i class="bi bi-box-arrow-up-right"></i></a>`);
    }
    return links.length ? `<div class="repo-modal-actions">${links.join('')}</div>` : '';
}

// Optional dated evidence line under the definition (GitHub
// profile stats). Plain text only, escaped like the definition.
function glossaryStatsHtml(entry) {
    return entry.stats ? `<p class="glossary-stats">${glossaryEscHtml(entry.stats)}</p>` : '';
}

// Optional long-form detail (Agile: the 12 Principles) in its own
// scrolling region, so a long list never pushes the modal card past
// the viewport: the region scrolls, the card and its close button
// stay put. Plain text only, escaped like the definition. The
// source link is external and opens in a new tab.
function glossaryDetailHtml(entry) {
    const items = Array.isArray(entry.detailItems) ? entry.detailItems : [];
    if (!entry.detailTitle || items.length === 0) return '';
    const list = items.map((item) => `<li>${glossaryEscHtml(item)}</li>`).join('');
    const attribution = entry.detailAttribution
        ? `<p class="glossary-detail-attribution">${glossaryEscHtml(entry.detailAttribution)}</p>` : '';
    const source = entry.detailUrl
        ? `<p class="glossary-detail-source"><a href="${glossaryEscHtml(entry.detailUrl)}" target="_blank" rel="noopener noreferrer" data-destination="${glossaryEscHtml(glossaryDestination(entry.detailUrl))}">${glossaryEscHtml(entry.detailUrlLabel || entry.detailUrl)} <i class="bi bi-box-arrow-up-right"></i></a></p>` : '';
    return `<div class="glossary-detail"><h4 class="glossary-detail-title">${glossaryEscHtml(entry.detailTitle)}</h4>`
        + `<div class="glossary-detail-scroll" tabindex="0"><ol class="glossary-detail-list">${list}</ol></div>`
        + `${attribution}${source}</div>`;
}

function skillTopic(term) {
    return term.toLowerCase().replace(/\s+/g, '-');
}

// Left shift (px, never positive) that keeps a related-project
// pill's 230px description tooltip inside the pill list: a pill
// near the card's right edge would otherwise push the tooltip past
// the card, and because the card scrolls vertically its computed
// overflow-x is auto, so the hidden tooltip gave the whole modal a
// horizontal scrollbar (Android, 2026-12-22). Pure so Node tests
// can pin the arithmetic.
function glossaryTooltipShift(wrapLeft, tooltipWidth, listWidth) {
    return Math.min(0, listWidth - wrapLeft - tooltipWidth);
}

// Exact-topic aliases where repos use a fuller topic name than the
// skill pill (Compose repos are tagged jetpack-compose), and topic
// families where variants split the count (windows*).
const SKILL_TOPIC_ALIASES = { Compose: ['jetpack-compose'] };
// Operating-system skills match by topic family (windows, windows-11,
// windows-sandbox all count as Windows work), so their counts are the
// family counts and the Projects tab filters by the same family:
// the number on the button is the number that lands. A family with
// no tagged repos (macOS, Linux today) reports count 0 and the modal
// says so instead of offering a button that lands on nothing.
const SKILL_TOPIC_FAMILIES = {
    Windows: 'windows', macOS: 'macos', Linux: 'linux',
    Android: 'android', iOS: 'ios',
};

function skillTopics(term) {
    return SKILL_TOPIC_ALIASES[term] || [skillTopic(term)];
}

function repoMatchesSkillTopics(repo, term) {
    const topics = repo.topics || [];
    const family = SKILL_TOPIC_FAMILIES[term];
    if (family) return topics.some((x) => x === family || x.startsWith(family + '-'));
    return skillTopics(term).some((x) => topics.includes(x));
}

function repoSearchMatches(repo, query) {
    const haystack = [repo.name, repo.description, ...(repo.topics || [])]
        .filter(Boolean).join(' ').toLowerCase();
    return haystack.includes(query);
}

// Decide how a skill filters a repo pool, or null when nothing
// precisely matches. Language skills use the language filter; topic
// skills use the search box (the same mechanism as the card topic
// pills), gated on an exact topic match. The count is what the grid
// will show under that filter.
function skillFilter(term, repos) {
    const langCount = repos.filter((r) => r.language === term).length;
    if (langCount > 0) return { mode: 'language', value: term, count: langCount };
    const topic = skillTopics(term)[0];
    const topicCount = repos.filter((r) => repoMatchesSkillTopics(r, term)).length;
    if (SKILL_TOPIC_FAMILIES[term]) {
        return { mode: 'topic-family', value: SKILL_TOPIC_FAMILIES[term], count: topicCount };
    }
    if (topicCount === 0) return null;
    if (SKILL_TOPIC_ALIASES[term]) {
        return { mode: 'search', value: topic, count: topicCount };
    }
    const searchCount = repos.filter((r) => repoSearchMatches(r, topic)).length;
    // Precision guard: when most search hits are substring accidents
    // (GitHub: 1 exact topic, 38 substring hits), the link would
    // promise related content the grid does not show. No link.
    if (topicCount * 2 < searchCount) return null;
    return { mode: 'search', value: topic, count: searchCount };
}

// Services whose demo repos use the skill (demo labels are repo
// names; non-repo labels like 'this site' simply never match).
function relatedServices(term, services, repos) {
    const topic = skillTopic(term);
    const byName = new Map(repos.map((r) => [r.name, r]));
    return services.filter((service) => (service.demos || []).some((label) => {
        const repo = byName.get(label);
        return repo && (repo.language === term || repoMatchesSkillTopics(repo, term));
    })).map((service) => service.name);
}

if (typeof document !== 'undefined') {
    let glossaryModalReturnFocus = null;
    let glossaryCurrentTerm = null;

    function relatedButton(tab, label, mode, value) {
        const attrs = mode
            ? ` data-skill-mode="${mode}" data-skill-value="${value}"`
            : '';
        return `<button type="button" class="repo-modal-action" data-skill-tab="${tab}"${attrs}>${label}</button>`;
    }

    async function renderRelated(term) {
        const holder = document.getElementById('glossary-related');
        // Homepage only: the tabs and grids this row points at do not
        // exist on blog pages.
        if (!holder || !document.getElementById('projects-grid')) return;
        let repos = window.JPL && window.JPL.repos;
        if (!repos && typeof loadRepos === 'function' && window.JPL_CONFIG) {
            const loaded = await loadRepos(window.JPL_CONFIG.githubUser);
            if (loaded) repos = filterActiveRepos(loaded, window.JPL_CONFIG.githubUser);
        }
        if (!repos) return;
        // The modal may have closed, or another pill opened it, while
        // the snapshot loaded.
        const modal = document.getElementById('glossary-modal');
        if (!modal || modal.hidden || glossaryCurrentTerm !== term) return;

        const buttons = [];
        const projects = skillFilter(term, repos);
        if (projects && projects.count > 0) {
            buttons.push(relatedButton('projects', `Projects (${projects.count})`, projects.mode, projects.value));
        }
        const sites = repos.filter((r) => hasWebsite(r, window.JPL_CONFIG.githubUser));
        const websites = skillFilter(term, sites);
        if (websites && websites.count > 0) {
            buttons.push(relatedButton('websites', `Websites (${websites.count})`, websites.mode, websites.value));
        }
        if (typeof videoMatches === 'function') {
            const videoCount = [...document.querySelectorAll('.video-card')].filter((card) =>
                videoMatches(
                    card.getAttribute('data-video-title'),
                    card.getAttribute('data-video-description'),
                    card.getAttribute('data-video-channel'),
                    term
                )).length;
            if (videoCount > 0) {
                buttons.push(relatedButton('videos', `Videos (${videoCount})`));
            }
        }
        const services = relatedServices(term, (window.GLOSSARY_DATA || {}).services || [], repos);
        if (services.length > 0) {
            buttons.push(relatedButton('services', `Services (${services.length})`));
        }
        if (buttons.length === 0) {
            // Honest zero: an operating-system skill with no tagged
            // projects says so, rather than showing nothing at all.
            if (projects && projects.mode === 'topic-family' && projects.count === 0) {
                holder.innerHTML = `<p class="glossary-related-label">See it in use</p>`
                    + `<p class="glossary-related-none">No projects tagged ${glossaryEscHtml(term)} yet.</p>`;
            }
            return;
        }
        // Individual matched projects, linked, capped so a language
        // with dozens of repos does not flood the modal.
        let matched = [];
        if (projects) {
            matched = projects.mode === 'language'
                ? repos.filter((r) => r.language === term)
                : (SKILL_TOPIC_ALIASES[term] || SKILL_TOPIC_FAMILIES[term]) ? repos.filter((r) => repoMatchesSkillTopics(r, term)) : repos.filter((r) => repoSearchMatches(r, projects.value));
        }
        const shown = matched.slice(0, 12);
        const list = shown.length
            ? `<ul class="glossary-related-list">${shown.map((r) =>
                `<li><span class="vcard-tooltip-wrap"><a href="${glossaryEscHtml((typeof repoSiteUrl === 'function' && repoSiteUrl(r, window.JPL_CONFIG.githubUser)) || r.html_url || `https://github.com/${window.JPL_CONFIG.githubUser}/${r.name}`)}" target="_blank" rel="noopener noreferrer">${glossaryEscHtml(r.name)}</a><span class="vcard-tooltip vcard-tooltip--above" role="tooltip">${glossaryEscHtml(r.description || r.name)} ${glossaryEscHtml(glossaryDestination((typeof repoSiteUrl === 'function' && repoSiteUrl(r, window.JPL_CONFIG.githubUser)) || r.html_url || `https://github.com/${window.JPL_CONFIG.githubUser}/${r.name}`))}.</span></span></li>`).join('')}`
                + (matched.length > shown.length ? `<li class="glossary-related-more">and ${matched.length - shown.length} more</li>` : '')
                + '</ul>'
            : '';
        holder.innerHTML = `<p class="glossary-related-label">See it in use</p>`
            + `<div class="repo-modal-actions">${buttons.join('')}</div>${list}`;
        clampGlossaryTooltips(holder);
    }

    // Shift each pill tooltip left just enough to stay inside the
    // list (see glossaryTooltipShift). Layout offsets, not client
    // rects, so the card's entrance scale cannot skew the measure.
    // Runs at render, when the hidden tooltips would otherwise
    // widen the card's scroll area, and again on hover/focus so a
    // resize that rewraps the pills re-clamps before the bubble
    // shows.
    function clampGlossaryTooltips(root) {
        const listEl = root.querySelector('.glossary-related-list');
        if (!listEl) return;
        listEl.querySelectorAll('.vcard-tooltip-wrap').forEach((wrap) => {
            const tip = wrap.querySelector('.vcard-tooltip');
            if (!tip) return;
            const shift = glossaryTooltipShift(
                wrap.offsetLeft - listEl.offsetLeft, tip.offsetWidth, listEl.clientWidth);
            tip.style.left = shift < 0 ? `${shift}px` : '';
        });
    }

    function openGlossaryModal(term) {
        const data = window.GLOSSARY_DATA || {};
        const roles = data.roles || {};
        const terms = data.terms || {};
        const entry = roles[term] || terms[term];
        if (!entry) return;
        const modal = document.getElementById('glossary-modal');
        const content = document.getElementById('glossary-modal-content');
        if (!modal || !content) return;
        const kicker = roles[term] ? 'Role' : 'Tools &amp; Tech';
        const link = glossaryLinkHtml(entry);
        const icon = entry.icon
            ? `<img class="glossary-modal-icon" src="${glossaryEscHtml(entry.icon)}" alt="" aria-hidden="true" width="24" height="24">`
            : '';
        content.innerHTML = `<p class="repo-modal-kicker">${kicker}</p><h3 id="glossary-modal-title" class="repo-modal-title">${icon}${glossaryEscHtml(term)}</h3><p class="repo-modal-desc">${glossaryEscHtml(entry.definition)}</p>${glossaryStatsHtml(entry)}${glossaryDetailHtml(entry)}${link}<div id="glossary-related"></div>`;
        glossaryCurrentTerm = term;
        glossaryModalReturnFocus = document.activeElement;
        modal.hidden = false;
        document.body.classList.add('repo-modal-open');
        document.getElementById('glossary-modal-close').focus();
        // Roles get no related row: they are not skills with repos.
        if (terms[term]) renderRelated(term);
    }

    function closeGlossaryModal() {
        const modal = document.getElementById('glossary-modal');
        if (!modal || modal.hidden) return;
        modal.hidden = true;
        glossaryCurrentTerm = null;
        document.body.classList.remove('repo-modal-open');
        if (glossaryModalReturnFocus && document.contains(glossaryModalReturnFocus)) glossaryModalReturnFocus.focus();
    }

    document.addEventListener('click', (e) => {
        if (e.target.closest('[data-glossary-close]')) { closeGlossaryModal(); return; }
        const skillBtn = e.target.closest('[data-skill-tab]');
        if (skillBtn) {
            const tab = skillBtn.getAttribute('data-skill-tab');
            const term = glossaryCurrentTerm;
            closeGlossaryModal();
            if (typeof activateVcardTab === 'function') activateVcardTab(tab);
            if ((tab === 'projects' || tab === 'websites') && typeof applySkillFilter === 'function') {
                applySkillFilter(tab, skillBtn.getAttribute('data-skill-mode'), skillBtn.getAttribute('data-skill-value'));
            } else if (tab === 'videos') {
                const input = document.getElementById('videos-search');
                if (input) {
                    input.value = term;
                    input.dispatchEvent(new Event('input', { bubbles: true }));
                }
            }
            // Land keyboard focus in the tab's search box (or its nav
            // button for Services, which has no filter to set).
            const focusTarget = document.getElementById(`${tab}-search`)
                || document.querySelector(`[data-vcard-tab="${tab}"]`);
            if (focusTarget) focusTarget.focus();
            return;
        }
        const pill = e.target.closest('[data-glossary-term]');
        if (pill) openGlossaryModal(pill.getAttribute('data-glossary-term'));
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') closeGlossaryModal();
    });

    // Re-clamp pill tooltips before they show: a viewport resize
    // while the modal is open rewraps the pills and stales the
    // render-time shift.
    const reclamp = (e) => {
        const wrap = e.target.closest('.glossary-related-list .vcard-tooltip-wrap');
        if (wrap) clampGlossaryTooltips(document.getElementById('glossary-related'));
    };
    document.addEventListener('mouseover', reclamp);
    document.addEventListener('focusin', reclamp);
}

// Node-test exports (guarded: browsers never define module).
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { skillFilter, relatedServices, glossaryLinkHtml, glossaryStatsHtml, glossaryDetailHtml, glossaryDestination, glossaryTooltipShift };
}
