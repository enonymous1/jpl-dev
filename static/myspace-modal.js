// Retro-mode modal, shared by the homepage, blog post pages, and tag
// pages: all three render the sidebar include, whose MySpace button
// opens this dialog. Content is rendered server-side in the partial.
// Same interaction contract as the location, Pokémon, and vCard
// modals: backdrop and close-button clicks and Escape close it, and
// focus returns to the button that opened it.

(function () {
    if (typeof document === 'undefined') return;
    let myspaceModalReturnFocus = null;

    function openMyspaceModal() {
        const modal = document.getElementById('myspace-modal');
        if (!modal) return;
        myspaceModalReturnFocus = document.activeElement;
        modal.hidden = false;
        document.body.classList.add('repo-modal-open');
        document.getElementById('myspace-modal-close').focus();
    }

    function closeMyspaceModal() {
        const modal = document.getElementById('myspace-modal');
        if (!modal || modal.hidden) return;
        modal.hidden = true;
        document.body.classList.remove('repo-modal-open');
        if (myspaceModalReturnFocus && document.contains(myspaceModalReturnFocus)) myspaceModalReturnFocus.focus();
    }

    document.addEventListener('click', (e) => {
        if (e.target.closest('[data-myspace-close]')) { closeMyspaceModal(); return; }
        if (e.target.closest('#myspace-modal-open')) openMyspaceModal();
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') closeMyspaceModal();
    });
})();
