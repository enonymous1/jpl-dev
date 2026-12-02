// ── Collapsible contact sidebar ────────────────────────────────────────────
// The sidebar starts expanded on every load (no persistence): a first-time
// visitor always sees the contact card. Collapse lasts for the session;
// the Contact tab forces it back open (see tabs.js).
const SIDEBAR_COLLAPSED_CLASS = 'sidebar-collapsed';

function setSidebarCollapsed(collapsed) {
    const layout = document.querySelector('.vcard-layout');
    if (!layout) return false;
    layout.classList.toggle(SIDEBAR_COLLAPSED_CLASS, collapsed);
    document.getElementById('sidebar-collapse')?.setAttribute('aria-expanded', String(!collapsed));
    document.getElementById('sidebar-expand')?.setAttribute('aria-expanded', String(!collapsed));
    return true;
}

function expandSidebar() {
    return setSidebarCollapsed(false);
}

// The Contact tab is about reaching him, so selecting it re-opens a
// collapsed sidebar instead of leaving the contact card hidden.
function shouldForceExpandOnTab(name) {
    return name === 'contact';
}

// Wiring: only on pages that carry the layout (homepage, blog post,
// tag). The document guard keeps this file requireable under Node.
if (typeof document !== 'undefined') {
    document.getElementById('sidebar-collapse')?.addEventListener('click', () => setSidebarCollapsed(true));
    document.getElementById('sidebar-expand')?.addEventListener('click', () => setSidebarCollapsed(false));
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { setSidebarCollapsed, expandSidebar, shouldForceExpandOnTab };
}
