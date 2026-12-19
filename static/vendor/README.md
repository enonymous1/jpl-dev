# Vendored third-party code

## mermaid.min.js

- **What:** Mermaid diagram renderer (flowcharts, sequence diagrams, …),
  used to render ` ```mermaid ` fences in repo READMEs inside the
  project preview modal, the way GitHub does.
- **Version:** 11.12.0
- **Source:** https://cdn.jsdelivr.net/npm/mermaid@11.12.0/dist/mermaid.min.js
- **SHA-256:** 07e37dfa97b337ccc85365d57eddf99b9706f09db3b59b260d0333b23b343c4b
- **License:** MIT (https://github.com/mermaid-js/mermaid/blob/develop/LICENSE)
- **Why vendored:** the site loads no third-party JavaScript at runtime.
  The bundle is lazy-loaded by `static/js/repo-modal.js` only when a
  modal README actually contains a diagram, so other pages never pay
  for its 2.75 MB.
- **Updating:** download the new `dist/mermaid.min.js` from jsdelivr
  (or the npm package), replace this file, update the version and
  SHA-256 above, and re-check a diagram modal in both themes.

## bootstrap-icons/

- **What:** Bootstrap Icons font + CSS (the `bi-*` glyphs site-wide).
- **Version:** 1.11.2
- **Source:** https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.2/font/
- **SHA-256:** css `bd6146337f91518bdf30381cd35ab6db9ea4056572bfb7d8c7d6a3bd642c7fba`,
  woff2 `5b2dd4d4f81cd1f52a50b0833ea12c8f63f2c4ae4d2c5a799fcc741feb2ea40f`
- **License:** MIT (https://github.com/twbs/icons/blob/main/LICENSE)
- **Why vendored:** icons must render offline and in screenshots; the
  CDN copy left blank glyphs whenever jsDelivr was unreachable.
- **Updating:** download `font/bootstrap-icons.css` and
  `font/fonts/bootstrap-icons.woff{,2}` from the new version, replace,
  update hashes above.

## poppins/

- **What:** Poppins latin subsets, weights 400/500/600/700 (woff2).
- **Source:** Google Fonts css2 API, downloaded 2026-12-13.
- **License:** OFL 1.1 (https://github.com/itfoundry/Poppins)
- **Why vendored:** no Google Fonts CDN — renders offline/in
  screenshots, no visitor IP leak to Google.

## simple-icons/

- **What:** Brand icons (28 SVGs, brand-colored) shown beside the
  title in skill/glossary modals, e.g. the Git mark next to "Git".
- **Version:** 16.41.0 (downloaded 2026-12-15; MCP, DuckDB, PyTorch, Polars, and Google Apps Script added 2026-12-19)
- **Source:** https://cdn.simpleicons.org/<slug> per icon
- **License:** CC0 1.0 (https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md);
  brand marks remain their owners' trademarks, used nominatively.
- **Why vendored:** zero third-party requests; only the 28 icons the
  glossary references are kept. Terms Simple Icons carries no mark
  for (Java, SwiftUI, Windows, Playwright, AWS, LightGBM, PowerShell, and the
  leadership terms) show text-only modals.
- **Updating:** re-download the referenced slugs, keep filenames,
  update version/date above.
