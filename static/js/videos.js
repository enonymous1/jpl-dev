// ── Videos tab search ────────────────────────────────────────────────────
// One search box filters every video card across all channel sections: a
// card matches when the query appears in its title, its shown
// description, or its channel name. A section with no visible cards
// hides, and a no-match message shows when nothing matches anywhere.
// No sort control: the list is newest-first by construction, per channel.
function videoMatches(title, description, channel, query) {
    const q = (query || '').trim().toLowerCase();
    if (!q) return true;
    return [title, description, channel].some(
        (text) => (text || '').toLowerCase().includes(q)
    );
}

// ── Videos tab: show-more cap ────────────────────────────────────────────
// Sections with more than VIDEOS_INITIAL_COUNT videos start capped at
// that many cards, with an expand button below the grid (the same pill
// button as the Projects grid). The cap applies to search matches too:
// a search shows the first VIDEOS_INITIAL_COUNT matches until
// expanded. Expanded state lives on the button's aria-expanded, so the
// search pass and the toggle both read the same source of truth.
const VIDEOS_INITIAL_COUNT = 12;

// Pure helper, unit-tested under Node: is the match at this position
// (0-based among matches) visible under the cap?
function videoVisibleAfterCap(match, matchIndex, expanded) {
    if (!match) return false;
    return expanded || matchIndex < VIDEOS_INITIAL_COUNT;
}

function sectionExpanded(section) {
    const btn = section.querySelector('[data-video-expand]');
    return btn ? btn.getAttribute('aria-expanded') === 'true' : true;
}

function updateVideoExpandButton(section, matchCount) {
    const btn = section.querySelector('[data-video-expand]');
    if (!btn) return;
    const expanded = btn.getAttribute('aria-expanded') === 'true';
    if (matchCount > VIDEOS_INITIAL_COUNT) {
        btn.hidden = false;
        btn.innerHTML = expanded
            ? 'Show fewer <i class="bi bi-chevron-up"></i>'
            : `Show all ${matchCount} videos <i class="bi bi-chevron-down"></i>`;
    } else {
        btn.hidden = true;
    }
}

function applyVideoSearch() {
    const input = document.getElementById('videos-search');
    const emptyEl = document.getElementById('videos-no-results');
    if (!input) return;
    const query = input.value;
    let visible = 0;
    document.querySelectorAll('#vcard-videos .video-section').forEach((section) => {
        let sectionVisible = 0;
        let matchCount = 0;
        const expanded = sectionExpanded(section);
        section.querySelectorAll('.video-card').forEach((card) => {
            const match = videoMatches(
                card.getAttribute('data-video-title'),
                card.getAttribute('data-video-description'),
                card.getAttribute('data-video-channel'),
                query
            );
            const shown = videoVisibleAfterCap(match, matchCount, expanded);
            if (match) matchCount++;
            card.hidden = !shown;
            if (shown) sectionVisible++;
        });
        section.hidden = sectionVisible === 0;
        visible += sectionVisible;
        updateVideoExpandButton(section, matchCount);
    });
    if (emptyEl) {
        emptyEl.hidden = visible !== 0;
        emptyEl.textContent = visible === 0 && query.trim()
            ? `No videos match "${query.trim()}". Try a different search.`
            : '';
    }
}

// Wiring: only on pages that carry the list (the homepage). The
// document guard keeps this file requireable under Node for tests.
if (typeof document !== 'undefined') {
    document.getElementById('videos-search')?.addEventListener('input', applyVideoSearch);
    document.querySelectorAll('[data-video-expand]').forEach((btn) => {
        btn.addEventListener('click', () => {
            btn.setAttribute('aria-expanded', String(btn.getAttribute('aria-expanded') !== 'true'));
            applyVideoSearch();
        });
    });
    // Apply the cap on load: nothing runs the search pass otherwise.
    applyVideoSearch();
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { videoMatches, videoVisibleAfterCap, VIDEOS_INITIAL_COUNT };
}
