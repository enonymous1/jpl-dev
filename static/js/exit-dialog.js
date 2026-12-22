// Exit dialog for the social-row GitHub/LinkedIn icons: a short
// confirm-with-a-message before leaving the site. Contact rows and
// repo/demo links stay direct. Continue opens the real URL.
(function () {
    var modal = document.getElementById('exit-modal');
    if (!modal) return;
    var title = document.getElementById('exit-modal-title');
    var message = document.getElementById('exit-modal-message');
    var cont = document.getElementById('exit-modal-continue');
    var lastFocus = null;

    function close() {
        modal.hidden = true;
        if (lastFocus) lastFocus.focus();
    }

    document.querySelectorAll('[data-exit-dialog]').forEach(function (link) {
        link.addEventListener('click', function (event) {
            event.preventDefault();
            lastFocus = link;
            title.textContent = 'Leaving for ' + link.dataset.exitName;
            message.textContent = link.dataset.exitMessage;
            cont.href = link.href;
            cont.dataset.destination = 'Opens ' + new URL(link.href).hostname + ' in a new tab';
            cont.textContent = 'Continue to ' + link.dataset.exitName;
            modal.hidden = false;
            cont.focus();
        });
    });

    modal.querySelectorAll('[data-exit-close]').forEach(function (el) {
        el.addEventListener('click', close);
    });
    cont.addEventListener('click', close);
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape' && !modal.hidden) close();
    });
})();
