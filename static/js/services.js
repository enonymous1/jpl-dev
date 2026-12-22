// ── Services tab: ask about a service, and demo modal ─────────────────────
// Each service card has an "Ask about this" button. It opens the
// contact form in a modal and pre-fills the message with the service
// name, so the
// visitor only has to add their details. The prefill never overwrites
// a message the visitor already typed. serviceAskText is kept separate
// so the prefill is testable without a browser.
//
// Clicking a card itself (not its links or Ask button) opens a modal
// with the work behind the claim: one row per demo with its card
// thumbnail where one exists, the repo snapshot description, and
// GitHub/live links. Data travels in window.SERVICES_DATA, enriched
// server-side from the same snapshot the grids render; text-only
// demos (work that is not public) show as plain rows. The WhenWhere
// card is a link-out and is not selectable. Same interaction contract
// as the other modals: backdrop, close button, and Escape close it,
// and focus returns to the card that opened it.
function serviceAskText(name) {
    return `Hi Justin — I'd like to ask about ${name}.`;
}

function serviceEscHtml(text) {
    return String(text)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}

function serviceDestination(url) {
    try {
        return `Opens ${new URL(url).hostname} in a new tab`;
    } catch {
        return 'Opens in a new tab';
    }
}

function serviceDemoRowHtml(demo) {
    const thumb = demo.thumb
        ? `<img class="service-demo-thumb" src="/static/${serviceEscHtml(demo.thumb)}" alt="" loading="lazy">`
        : '<div class="service-demo-thumb service-demo-thumb-empty" aria-hidden="true"><i class="bi bi-code-slash"></i></div>';
    const description = demo.description
        ? `<p class="service-demo-desc">${serviceEscHtml(demo.description)}</p>`
        : '';
    const links = (demo.links || []).map((link) =>
        `<a class="repo-modal-action" href="${serviceEscHtml(link.url)}" target="_blank" rel="noopener noreferrer" data-destination="${serviceEscHtml(serviceDestination(link.url))}">${serviceEscHtml(link.label)} <i class="bi bi-box-arrow-up-right"></i></a>`
    ).join('');
    const actions = links ? `<div class="repo-modal-actions">${links}</div>` : '';
    return `<div class="service-demo">${thumb}<div class="service-demo-body">`
        + `<h4 class="service-demo-name">${serviceEscHtml(demo.label)}</h4>`
        + `${description}${actions}</div></div>`;
}

function serviceModalHtml(service) {
    const demos = (service.demos || []).map(serviceDemoRowHtml).join('');
    return `<p class="service-modal-kicker">Service</p>`
        + `<h3 class="repo-modal-title" id="service-modal-title">${serviceEscHtml(service.name)}</h3>`
        + `<p class="service-modal-blurb">${serviceEscHtml(service.blurb)}</p>`
        + `<h4 class="service-modal-demos-heading">Demonstrated by</h4>`
        + `<div class="service-demos">${demos}</div>`
        + `<div class="repo-modal-actions service-modal-actions">`
        + `<button type="button" class="repo-modal-action repo-modal-action--primary" data-service-ask="${serviceEscHtml(service.name)}">Ask about this</button>`
        + `</div>`;
}

let contactOpener = null;

function askAboutService(name) {
    contactOpener = document.activeElement;
    // Open the contact form in a modal instead of jumping tabs. The
    // real form node moves into the modal (typed text and wiring
    // preserved) and returns to the Contact tab on close.
    const form = document.getElementById('contact-form');
    const slot = document.getElementById('contact-modal-slot');
    const modal = document.getElementById('contact-modal');
    if (!form || !slot || !modal) return;
    slot.appendChild(form);
    const message = document.getElementById('contact-message');
    if (message && !message.value.trim()) message.value = serviceAskText(name);
    modal.removeAttribute('hidden');
    document.getElementById('contact-name')?.focus();
}

function closeContactModal() {
    const form = document.getElementById('contact-form');
    const home = document.querySelector('.contact-form-heading');
    if (form && home) home.after(form);
    document.getElementById('contact-modal')?.setAttribute('hidden', '');
    contactOpener?.focus?.();
}

// Wiring: only on pages that carry the service cards (the homepage).
// The document guard keeps this file requireable under Node for tests.
if (typeof document !== 'undefined') {
    document.querySelectorAll('[data-contact-close]').forEach((el) => {
        el.addEventListener('click', closeContactModal);
    });
    document.querySelectorAll('[data-service]').forEach((b) => {
        b.addEventListener('click', () => askAboutService(b.getAttribute('data-service')));
    });

    const modal = document.getElementById('service-modal');
    const content = document.getElementById('service-modal-content');
    let lastCard = null;

    function closeServiceModal() {
        if (!modal || modal.hidden) return;
        modal.hidden = true;
        lastCard?.focus();
    }

    function openServiceModal(card) {
        const service = (window.SERVICES_DATA || [])
            .find((s) => s.name === card.getAttribute('data-service-card'));
        if (!service || !modal || !content) return;
        lastCard = card;
        content.innerHTML = serviceModalHtml(service);
        content.querySelector('[data-service-ask]')?.addEventListener('click', (event) => {
            const name = event.currentTarget.getAttribute('data-service-ask');
            modal.hidden = true;
            askAboutService(name);
        });
        modal.hidden = false;
        document.getElementById('service-modal-close')?.focus();
    }

    document.querySelectorAll('[data-service-card]').forEach((card) => {
        card.addEventListener('click', (event) => {
            // Links and the Ask button keep their own behavior.
            if (event.target.closest('a, button')) return;
            openServiceModal(card);
        });
        card.addEventListener('keydown', (event) => {
            if (event.key !== 'Enter' && event.key !== ' ') return;
            if (event.target.closest('a, button')) return;
            event.preventDefault();
            openServiceModal(card);
        });
    });

    modal?.querySelectorAll('[data-service-close]').forEach((el) => {
        el.addEventListener('click', closeServiceModal);
    });
    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') { closeServiceModal(); closeContactModal(); }
    });
}

// Node-test exports (guarded: browsers never define module).
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { serviceAskText, serviceDemoRowHtml, serviceModalHtml };
}
