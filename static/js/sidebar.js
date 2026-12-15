// ── Collapsible contact sidebar ────────────────────────────────────────────
// The sidebar starts expanded on every load (no persistence): a first-time
// visitor always sees the contact card. Collapse lasts for the session;
// the Contact and CV tabs force it back open (see tabs.js).
//
// Auto-collapse: on desktop, scrolling down past COLLAPSE_SCROLL_Y
// collapses the card so long grids get the full width; scrolling back
// near the top re-opens it. The two thresholds differ (hysteresis) so
// it cannot flicker at one boundary. The user's own clicks win: a
// manual re-open while scrolled pins it open until the top, and a
// manual collapse is never undone by scrolling. The Contact and CV
// tabs are exempt — they force the card open, so auto-collapse never
// fires there. Mobile is exempt too: the card stacks above the
// content and scrolls away on its own.
const SIDEBAR_COLLAPSED_CLASS = 'sidebar-collapsed';
const COLLAPSE_SCROLL_Y = 600;
const EXPAND_SCROLL_Y = 150;
const DESKTOP_QUERY = '(min-width: 801px)';

let autoCollapsed = false;
let pinnedOpen = false;

function setSidebarCollapsed(collapsed, byAuto = false) {
    const layout = document.querySelector('.vcard-layout');
    if (!layout) return false;
    layout.classList.toggle(SIDEBAR_COLLAPSED_CLASS, collapsed);
    document.getElementById('sidebar-collapse')?.setAttribute('aria-expanded', String(!collapsed));
    document.getElementById('sidebar-expand')?.setAttribute('aria-expanded', String(!collapsed));
    autoCollapsed = collapsed && byAuto;
    if (!collapsed && !byAuto) {
        // A manual re-open while scrolled pins the card open until the
        // top; a manual re-open at the top needs no pin.
        pinnedOpen = typeof window !== 'undefined' && window.scrollY > COLLAPSE_SCROLL_Y;
    }
    if (collapsed && !byAuto) pinnedOpen = false;
    return true;
}

function expandSidebar() {
    return setSidebarCollapsed(false);
}

// The Contact and CV tabs are about reaching him, so selecting one
// re-opens a collapsed sidebar instead of leaving the contact card
// hidden — a recruiter reading the CV should always see how to
// reach him.
function shouldForceExpandOnTab(name) {
    return false; // user decides (2026-12-13)
}

function isDesktop() {
    return typeof window !== 'undefined'
        && typeof window.matchMedia === 'function'
        && window.matchMedia(DESKTOP_QUERY).matches;
}

// Tabs where the contact card must stay visible: Contact and CV.
// Read from the visible section, not the nav button — CV has no nav
// button, so aria-selected can never report it as active.
const PINNED_TABS = ['contact', 'cv'];

function pinnedTabActive() {
    return PINNED_TABS.some((name) => {
        const section = document.querySelector('[data-vcard-section="' + name + '"]');
        return section !== null && !section.hidden;
    });
}

// One scroll step, exported for tests: the listener throttles it
// through requestAnimationFrame. Not run on load — a deep link that
// lands scrolled should not shift the layout before the user moves.
function handleAutoCollapse() {
    // Removed 2026-12-13: the user decides; no scroll auto-collapse.
}

// Wiring: only on pages that carry the layout (homepage, blog post,
// tag). The document guard keeps this file requireable under Node.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
    document.getElementById('sidebar-collapse')?.addEventListener('click', () => setSidebarCollapsed(true));
    document.getElementById('sidebar-expand')?.addEventListener('click', () => setSidebarCollapsed(false));
    // Collapsed rail: clicking the avatar expands the sidebar.
    document.querySelector('.vcard-avatar')?.addEventListener('click', () => {
        const layout = document.querySelector('.vcard-layout');
        if (layout?.classList.contains(SIDEBAR_COLLAPSED_CLASS)) {
            setSidebarCollapsed(false);
        } else {
            document.getElementById('photo-modal')?.removeAttribute('hidden');
        }
    });
    document.querySelectorAll('[data-photo-close]').forEach((el) => {
        el.addEventListener('click', () => {
            document.getElementById('photo-modal')?.setAttribute('hidden', '');
        });
    });
    // Skills start collapsed on mobile, and on desktop when expanding
    // them would make the sidebar scroll.
    const skills = document.querySelector('.vcard-skills');
    if (skills) {
        const sidebar = document.querySelector('.vcard-sidebar');
        if (!isDesktop() || (sidebar && sidebar.scrollHeight > sidebar.clientHeight)) {
            skills.removeAttribute('open');
        }
    }
    // Mobile: choosing a section closes the nav menu.
    document.querySelectorAll('[data-vcard-tab]').forEach((tab) => {
        tab.addEventListener('click', () => {
            document.querySelector('.vcard-layout')?.classList.remove('mobile-nav-open');
        });
    });
    // AdminLTE hamburger: toggles the sidebar rail from the header.
    document.getElementById('sidebar-hamburger')?.addEventListener('click', () => {
        const layout = document.querySelector('.vcard-layout');
        if (!isDesktop()) {
            layout?.classList.toggle('mobile-nav-open');
            return;
        }
        const collapsed = layout?.classList.contains(SIDEBAR_COLLAPSED_CLASS);
        setSidebarCollapsed(!collapsed);
        document.getElementById('sidebar-hamburger')?.setAttribute('aria-expanded', String(collapsed));
    });
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        setSidebarCollapsed,
        expandSidebar,
        shouldForceExpandOnTab,
        handleAutoCollapse,
        COLLAPSE_SCROLL_Y,
        EXPAND_SCROLL_Y,
    };
}
