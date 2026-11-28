// Share buttons on blog post pages: a native share button (only when
// the Web Share API exists), a copy-link button, and plain share-intent
// links (X, Facebook, LinkedIn, Reddit, email) rendered server-side.
// No third-party scripts: the links are ordinary anchors, so nothing
// here phones home. Copy follows the Pokémon modal's pattern: the
// clipboard API with a temporary-textarea fallback, label flips to
// "Copied!" for 2 seconds.

(function () {
    if (typeof document === 'undefined') return;

    const nativeBtn = document.getElementById('share-native');
    if (nativeBtn && typeof navigator !== 'undefined' && navigator.share) {
        nativeBtn.hidden = false;
        nativeBtn.addEventListener('click', () => {
            navigator.share({
                title: nativeBtn.dataset.shareTitle || document.title,
                url: nativeBtn.dataset.shareUrl || window.location.href,
            }).catch(() => {});
        });
    }

    const copyBtn = document.getElementById('share-copy');
    if (copyBtn) {
        const status = document.getElementById('share-copy-status');
        const label = copyBtn.querySelector('span');
        const originalLabel = label ? label.textContent : 'Copy link';
        let resetTimer = null;
        copyBtn.addEventListener('click', async () => {
            const url = copyBtn.dataset.copyUrl || window.location.href;
            let copied = false;
            try {
                await navigator.clipboard.writeText(url);
                copied = true;
            } catch (e) {
                const fallback = document.createElement('textarea');
                fallback.value = url;
                document.body.appendChild(fallback);
                fallback.select();
                try { copied = document.execCommand('copy'); } catch (err) { copied = false; }
                document.body.removeChild(fallback);
            }
            if (!copied) return;
            if (label) label.textContent = 'Copied!';
            if (status) status.textContent = 'Link copied to clipboard.';
            if (resetTimer) clearTimeout(resetTimer);
            resetTimer = setTimeout(() => {
                if (label) label.textContent = originalLabel;
                if (status) status.textContent = '';
            }, 2000);
        });
    }
})();
