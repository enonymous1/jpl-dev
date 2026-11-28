// vCard modal, shared by the homepage, blog post pages, and tag
// pages: all three render the sidebar include, whose Save contact
// button opens this dialog. Content is rendered server-side in the
// partial. Same interaction contract as the location and Pokémon
// modals: backdrop and close-button clicks and Escape close it, and
// focus returns to the button that opened it. The field checkboxes
// pick which lines the download includes; the preview re-renders from
// them as they change. The download builds the selected file in the
// browser (a Blob), because the frozen site has no live Python
// runtime to customize it per click — if that fails, the link falls
// back to the full card from /justin-lyons.vcf.

// Pure helper, exported for Node tests (guarded: browsers never
// define module). Mirrors app.py's _vcard_lines: same line order,
// same CRLF joins, same name split.
function buildVCard(name, selectedLines) {
    const parts = name.trim().split(/\s+/);
    const given = parts[0] || '';
    const family = parts.length > 1 ? parts[parts.length - 1] : '';
    const middle = parts.slice(1, -1).join(' ');
    const lines = [
        'BEGIN:VCARD',
        'VERSION:3.0',
        `FN:${name}`,
        `N:${family};${given};${middle};;`,
        ...selectedLines,
        'END:VCARD',
    ];
    return lines.join('\r\n') + '\r\n';
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { buildVCard };
}

(function () {
    if (typeof document === 'undefined') return;
    let vcardModalReturnFocus = null;

    function vcardModal() {
        return document.getElementById('vcard-modal');
    }

    function selectedVCardLines() {
        const modal = vcardModal();
        if (!modal) return [];
        return [...modal.querySelectorAll('[data-vcard-line]:checked')].map((box) =>
            box.getAttribute('data-vcard-line'),
        );
    }

    function updateVCardPreview() {
        const modal = vcardModal();
        const preview = document.getElementById('vcard-preview');
        if (!modal || !preview) return;
        preview.textContent = buildVCard(
            modal.getAttribute('data-vcard-name') || '',
            selectedVCardLines(),
        );
    }

    function openVCardModal() {
        const modal = vcardModal();
        if (!modal) return;
        vcardModalReturnFocus = document.activeElement;
        updateVCardPreview();
        modal.hidden = false;
        document.body.classList.add('repo-modal-open');
        document.getElementById('vcard-modal-close').focus();
    }

    function closeVCardModal() {
        const modal = vcardModal();
        if (!modal || modal.hidden) return;
        modal.hidden = true;
        document.body.classList.remove('repo-modal-open');
        if (vcardModalReturnFocus && document.contains(vcardModalReturnFocus)) vcardModalReturnFocus.focus();
    }

    document.addEventListener('click', (e) => {
        if (e.target.closest('[data-vcard-close]')) { closeVCardModal(); return; }
        if (e.target.closest('#vcard-modal-open')) openVCardModal();
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') closeVCardModal();
    });

    const modal = vcardModal();
    if (modal) {
        modal.addEventListener('change', (e) => {
            if (e.target.matches('[data-vcard-line]')) updateVCardPreview();
        });
    }

    const download = document.getElementById('vcard-download');
    if (download) {
        download.addEventListener('click', (e) => {
            let url = null;
            try {
                const blob = new Blob([document.getElementById('vcard-preview').textContent], {
                    type: 'text/vcard',
                });
                url = URL.createObjectURL(blob);
                const temp = document.createElement('a');
                temp.href = url;
                temp.download = 'justin-lyons.vcf';
                document.body.appendChild(temp);
                temp.click();
                temp.remove();
                setTimeout(() => URL.revokeObjectURL(url), 1000);
                e.preventDefault();
            } catch (err) {
                if (url) URL.revokeObjectURL(url);
                // Fall through to the link's href: the full card.
            }
        });
    }
})();
