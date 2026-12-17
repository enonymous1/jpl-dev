---
title: "Your Phone Bill Is a Database: Parsing Years of Carrier PDFs Entirely in the Browser"
slug: carrier-bill-dashboard-parsing-pdfs-in-the-browser
date: 2026-12-14
summary: "I built a tool that imports years of T-Mobile bill PDFs, verifies every total against the bill's own arithmetic, and breaks down where the money went — with no server, because the bills never leave the browser."
tags: [javascript, pdf, data-visualization]
image: /static/images/project-thumbs/carrier-bill-dashboard.png
card: 13 bills · 2 layout eras · 0 failing checks · 0 uploads
pinned: false
---

A phone bill PDF is a strange artifact. It contains account numbers, every line on the plan, every device being financed, and — in the detailed version — a log of calls, texts, and data sessions. It is also, if you keep a few years of them, a genuinely useful dataset: what each line actually costs, when a device payment ends, whether the total crept up and why.

The problem is that the obvious way to analyze them — upload them somewhere — is exactly what you should not do with documents like these. So I built [carrier-bill-dashboard](https://enonymous1.github.io/carrier-bill-dashboard/): a static page that parses T-Mobile summary and detailed bill PDFs entirely in your browser. There is no backend. The page's content security policy sets `connect-src 'none'`, which means the browser itself blocks the page from making network requests — the privacy claim is enforced by the platform, not promised by me.

**TL;DR**

- Born-digital bill PDFs have a real text layer — no OCR needed, but the text arrives as positioned fragments, not rows.
- The same carrier changed its bill layout between 2022 and 2024; a parser has to treat layout eras as separate dialects.
- Bills carry their own checksums: categories sum to the current charges, lines sum to categories. A good importer verifies instead of trusting.
- Summary and detailed bills for the same month merge into one record; duplicates are detected by content hash.
- Client-side-only is a feature you can verify: view source, check the CSP, pull the network cable.

## The text layer is not a table

Modern carrier bills are generated PDFs with embedded text, so extraction is exact — no OCR errors. But PDF text extraction gives you glyphs with coordinates, not lines and columns. Reconstructing "this charge belongs to this line" means clustering fragments by position, recognizing section headers, and knowing that a dollar amount at a given x-offset is a total while the same amount elsewhere is a rate.

That sounds fragile, and it is — which is why the parser is built around verification rather than hope.

## Two layout eras, one carrier

My own bills split into two eras. The 2021–22 bills are organized around a bill *period*; the 2024–25 bills around an *issue date*, with wearables, advance regular charges, and equipment lines that can net negative when a promotion credits more than the installment. They are also, in my case, different account numbers, so the tool groups accounts separately instead of blending histories that should not blend.

Treating each era as its own dialect — separate section recognizers feeding one normalized model — was simpler and more honest than one mega-parser full of conditionals. When a future layout appears, it gets a third dialect; the model downstream does not change.

## Verify, don't trust

Every bill contains redundant arithmetic. Category totals sum to current charges. Per-line charges sum to their categories. The balance forward plus new charges minus payments equals the amount due. The importer checks all of it, per bill and across bills, and reports pass/warn/fail per check instead of silently importing numbers it could not reconcile.

Across the 13 of my own bills I tested with — both eras, summary and detailed — every check passes. The single warning is real: the older bills repeat an equipment agreement ID, which is the carrier's data quirk, not a parse error. That distinction is the point of verification. A tool that just extracts numbers would never have told me.

## Merging, dedupe, and the usage appendix

A summary and a detailed bill for the same month are the same bill at two resolutions, so they merge: charges from either, usage detail from the detailed appendix. Re-importing a file you already have is detected by SHA-256 content hash and skipped, so "select all and drop" is safe.

The detailed appendix is where it gets interesting: call/text/data usage per line, which turns "this line costs $X" into "this line costs $X and used Y gigabytes." Breakdowns run by category, line, device, and service over any date range, and payments are reconstructed from the payment references printed on later bills.

Exports are redacted by default — account numbers and line identifiers stripped — because a breakdown you want to share should not carry the identifiers you imported the bills to protect. A full backup/restore format exists for your own machine, versioned so future format changes fail loudly instead of corrupting silently.

## Why client-side-only

Three reasons, in order. First, the data: these documents should not be uploaded to a stranger's server, including mine. Second, verifiability: a static page with `connect-src 'none'` and vendored PDF.js can be audited in an afternoon; a SaaS privacy policy cannot. Third, longevity: no server means no shutdown notice, no pricing tier, no account. The page works offline once loaded, and the fictional demo data lets you see exactly what it does before trusting it with a real bill.

The trade-off is real too: parsing happens on your CPU, storage is your browser's, and if the carrier redesigns the bill again, the new dialect has to be written by someone. For a personal-finance tool, I will take that trade every time.

## What I would do next

Store availability and other carriers are the obvious expansions, but the honest next step is more layout eras from more people — every carrier redesign is a dialect waiting to be written, and the verification layer is what makes adding one safe. If your bills fail a check, that failure report is the most useful bug report there is: it says exactly which total did not reconcile, without sending anyone the bill.

The tool is live at [enonymous1.github.io/carrier-bill-dashboard](https://enonymous1.github.io/carrier-bill-dashboard/), source on [GitHub](https://github.com/enonymous1/carrier-bill-dashboard).
