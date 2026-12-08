// Mermaid diagrams in blog posts: config/blog.py turns ```mermaid
// fences into .blog-mermaid placeholders holding the source in a
// <pre>. The library is vendored (static/vendor/, shared with the
// repo modal) and loaded lazily, only when the post actually
// contains a diagram, so other posts never pay for it. Until it
// renders — or if loading/rendering fails — the placeholder's <pre>
// shows the source as a code block. Diagrams re-render when the
// theme picker flips data-theme, so a dark-mode reader never gets
// a light diagram (or the reverse).
(function () {
    const holders = document.querySelectorAll('.blog-mermaid');
    if (!holders.length) return;

    // Keep the sources: after the first render the <pre> is gone,
    // and a theme flip needs the source again.
    const sources = Array.from(holders, (holder) =>
        (holder.querySelector('pre')?.textContent || '').replace(/\\n/g, '<br/>')
    );
    let loadPromise = null;
    let renderSeq = 0;
    let renderedTheme = null;

    function loadMermaid() {
        if (window.mermaid) return Promise.resolve(window.mermaid);
        if (!loadPromise) {
            loadPromise = new Promise((resolve, reject) => {
                const script = document.createElement('script');
                script.src = '/static/vendor/mermaid.min.js';
                script.onload = () => resolve(window.mermaid);
                script.onerror = reject;
                document.head.appendChild(script);
            });
        }
        return loadPromise;
    }

    async function render() {
        const dark = document.documentElement.dataset.theme === 'dark';
        const theme = dark ? 'dark' : 'default';
        if (theme === renderedTheme) return;
        let mermaid;
        try {
            mermaid = await loadMermaid();
        } catch { return; }
        mermaid.initialize({
            startOnLoad: false,
            securityLevel: 'strict',
            theme,
        });
        for (let i = 0; i < holders.length; i++) {
            if (!sources[i].trim()) continue;
            try {
                const { svg } = await mermaid.render(
                    `blog-mermaid-${++renderSeq}`, sources[i]
                );
                holders[i].innerHTML = svg;
            } catch { /* invalid diagram: the source block stays */ }
        }
        renderedTheme = theme;
    }

    render();
    new MutationObserver(render).observe(document.documentElement, {
        attributes: true,
        attributeFilter: ['data-theme'],
    });
})();
