// ── vCard section tabs ─────────────────────────────────────────────────────
// About / Websites / Projects / Blog / Videos / Services / Contact,
// no reload. CV is still a tab section (and #cv still deep-links),
// but it has no nav button: it opens from the sidebar's View CV link.
// Deep-linkable via #about, #projects, #websites, #cv, #blog, #videos,
// #services, #contact so a link can open a specific section on the
// frozen static site. One list drives both the history update and the
// hash handler, so they can't drift apart.
const VCARD_TABS = ['about', 'websites', 'projects', 'cv', 'blog', 'videos', 'services', 'contact'];

function activateVcardTab(name) {
    // Unknown names (e.g. #blog with no posts yet, so no Blog section
    // exists) leave the current tab alone instead of hiding everything.
    if (!document.querySelector('[data-vcard-section="' + name + '"]')) return;
    const sections = document.querySelectorAll('[data-vcard-section]');
    const tabs = document.querySelectorAll('[data-vcard-tab]');
    sections.forEach(s => {
        const show = s.getAttribute('data-vcard-section') === name;
        s.hidden = !show;
        if (show) {
            s.classList.remove('vcard-section-enter');
            void s.offsetWidth;
            s.classList.add('vcard-section-enter');
        }
    });
    tabs.forEach(b => { b.setAttribute('aria-selected', String(b.getAttribute('data-vcard-tab') === name)); });
    // The nav has no CV button to carry the selected state, so the
    // sidebar's View CV link carries it instead.
    document.getElementById('sidebar-cv')?.setAttribute('aria-current', String(name === 'cv'));
    if (VCARD_TABS.includes(name)) {
        history.replaceState(null, '', '#' + name);
    }
    // The Contact tab is about reaching him, so it re-opens a collapsed
    // sidebar (sidebar.js owns the state; the typeof guards keep this
    // file working on pages that never load it).
    if (typeof shouldForceExpandOnTab === 'function' && shouldForceExpandOnTab(name)
        && typeof expandSidebar === 'function') expandSidebar();
}

// Wiring: only on pages that carry the tab bar (the homepage). The
// document guard keeps this file requireable under Node for tests.
if (typeof document !== 'undefined') {
    document.querySelectorAll('[data-vcard-tab]').forEach(b => {
        b.addEventListener('click', () => activateVcardTab(b.getAttribute('data-vcard-tab')));
    });
    // The CV tab has no nav button (it lives on the sidebar as View CV);
    // intercept the sidebar link so it switches tabs in place instead
    // of navigating. On pages without tabs.js (blog post/tag) the link
    // falls back to plain navigation to /#cv, which the hash handler
    // picks up on load.
    document.getElementById('sidebar-cv')?.addEventListener('click', (e) => {
        e.preventDefault();
        activateVcardTab('cv');
    });
    // CV print button lives with the section code: it prints the whole
    // page, and the print stylesheet hides everything but the CV.
    document.getElementById('resume-print-btn')?.addEventListener('click', () => window.print());
    (function () {
        const hash = (window.location.hash || '').replace('#', '');
        if (VCARD_TABS.includes(hash)) activateVcardTab(hash);
    })();
    // Back/forward and manual hash edits switch tabs too.
    window.addEventListener('hashchange', () => {
        const hash = (window.location.hash || '').replace('#', '');
        if (VCARD_TABS.includes(hash)) activateVcardTab(hash);
    });
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { VCARD_TABS };
}
