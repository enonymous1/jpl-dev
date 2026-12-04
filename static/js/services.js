// ── Services tab: ask about a service ──────────────────────────────────────
// Each service card has an "Ask about this" button. It switches to the
// Contact tab and pre-fills the message with the service name, so the
// visitor only has to add their details. The prefill never overwrites
// a message the visitor already typed. serviceAskText is kept separate
// so the prefill is testable without a browser.
function serviceAskText(name) {
    return `Hi Justin — I'd like to ask about ${name}.`;
}

function askAboutService(event) {
    const name = event.currentTarget.getAttribute('data-service');
    if (typeof activateVcardTab === 'function') activateVcardTab('contact');
    const message = document.getElementById('contact-message');
    if (message && !message.value.trim()) message.value = serviceAskText(name);
    document.getElementById('contact-name')?.focus();
}

// Wiring: only on pages that carry the service cards (the homepage).
// The document guard keeps this file requireable under Node for tests.
if (typeof document !== 'undefined') {
    document.querySelectorAll('[data-service]').forEach((b) => {
        b.addEventListener('click', askAboutService);
    });
}

// Node-test exports (guarded: browsers never define module).
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { serviceAskText };
}
