---
title: "I Built an SEO Crawler and Benchmarked It Against the Real Tools"
slug: i-built-an-seo-crawler-and-benchmarked-it-against-the-real-tools
date: 2026-12-17
summary: "A GitHub Pages site cannot crawl arbitrary websites, so my SEO auditor is a self-hosted crawler with a frozen demo. Rather than claim it is good, I planted 28 known issues in a fixture site and ran it against LibreCrawl, SiteOne, and Lighthouse on the identical target."
tags: [seo, analytics]
card: 28 planted issues · 28 found · 0 false positives · self-graded, caveat inside
pinned: false
---

The starting idea was simple: a GitHub Pages site where you paste a URL and get a technical SEO audit. It took about one minute of thinking to kill it. Pages serves static files, and a browser will not hand your JavaScript the HTML of an arbitrary site, because that is exactly what CORS exists to prevent. Most sites do not send the header that would allow it. The workarounds are a third-party CORS proxy you now have to trust with every URL your visitors type, or shrinking the tool to whatever some other API returns.

So the honest shapes are different. Either the crawler runs somewhere with a backend, or it is not really a crawler. I built [seo-site-auditor](https://github.com/enonymous1/seo-site-auditor): a self-hosted Flask and SQLite app (Docker, or a CLI for headless runs) that crawls a site you own, plus a [frozen demo](https://enonymous1.github.io/seo-site-auditor/) with seeded fictional data so you can click through the report UI on Pages without installing anything. The demo cannot crawl, and it says so on every page.

**TL;DR**

- A paste-a-URL crawler on GitHub Pages breaks on CORS. Self-hosted crawler plus frozen seeded demo is the honest version of that idea.
- The actively maintained open-source field is real: Lighthouse, LibreCrawl, SiteOne Crawler, SEOnaut, and OpenSEO each cover a different slice, and two of them need paid data to do their main job.
- I benchmarked mine against the runnable ones on a fixture site with 28 planted issues. Mine found 28 of 28 with no false positives, and that number comes with a caveat you should read before believing it.
- A Lighthouse SEO score of 100 means you passed 10 binary checks. It is a checklist, not a ranking.
- Backlinks, keyword volume, and rank tracking are paid data. Any tool that has them is reselling an API, and mine deliberately does not.

## The field, filtered for signs of life

Before building anything, I checked which open-source SEO tools are actually maintained, using the GitHub API: last push, stars, license. That filter matters, because SEO tool lists rot fast. One frequently recommended Python option, robbiecalvin's seo-auditor, no longer exists at all.

What survived the filter:

- **Lighthouse** (Google, Apache-2.0): single-URL lab audits. It does not crawl a site, and it was never trying to.
- **LibreCrawl** (MIT, Python and Playwright): a real site crawler with a web UI, JavaScript rendering, and exports. The closest thing to what I built, with more surface area.
- **SiteOne Crawler** (MIT, Rust binary): fast CLI crawler with SEO, security, accessibility, and best-practice analyzers plus quality scores. Built for CI.
- **SEOnaut** (MIT, Go and MySQL): self-hosted audit app with projects and history, slower release cadence but active.
- **OpenSEO** (MIT): the all-in-one Semrush-shaped option, keywords, backlinks, rank tracking, audits. The app is free, the data is not: it runs on your paid DataForSEO API key.

Two exclusions worth naming: SerpBear is rank tracking only and needs a paid SERP API, and Screaming Frog is the industry standard but proprietary. Both are fine tools. Neither belongs in an open-source comparison.

Notice the split. Technical and on-page checks (titles, canonicals, broken links, structured data, crawlability) are computable from the site itself, so free tools can do them well. Off-page data (who links to you, what a keyword is worth, where you rank) lives in someone else's index, and indexes cost money to build. That is the whole business model of the SEO industry in one sentence, and it decides what a free tool can honestly offer.

## Building mine anyway, then measuring it

So why build another crawler? Partly because I run dozens of small static sites and keep hitting the same class of bug: a sitemap that never made it into the deploy step, og:image dimensions that do not match the actual image, a canonical pointing at a dead URL. Partly because a tool I wrote, with checks I chose, run on my own schedule against my own sites, fits how I work. But "I built it and it seems fine" is not evidence. The interesting part was benchmarking it.

The method: a fixture site with 29 documented planted issues, 28 of them applicable over plain HTTP. Missing and duplicate titles, thin content, a noindex page, heading-order skips, missing alt text, invalid JSON-LD, an og:image whose declared size lies, broken internal and external links, a redirect chain, a redirect loop, orphan pages in both directions (in the sitemap but unlinked, linked but not in the sitemap), and more. Every runnable tool crawled the identical fixture.

| Tool | Planted issues found | Notes |
| --- | --- | --- |
| seo-site-auditor | 28/28, 0 false positives | 13 pages, 28 findings |
| LibreCrawl | about 25/28 | 98 issues reported in total |
| SiteOne Crawler | core issues, no score claimed | SEO quality 7.2/10 on the fixture |
| Lighthouse | per-URL only | home SEO 100, issue page SEO 92 |

Now the caveat, and it is not boilerplate: I wrote both the fixture and the checker, so 28/28 is a regression guarantee, not independent proof of superiority. Of course my tool finds the issues I planted for it to find. The informative part is the other columns. LibreCrawl missed heading-order skips, invalid JSON-LD (it reported no structured data instead, which is a different and less useful finding), and the og:image size mismatch. It also reported 98 issues where I reported 28, because its thresholds are stricter (thin content under 300 words, short titles flagged) and it checks things I do not, like duplicate H1s and non-indexable URLs sitting in the sitemap. That is genuinely useful signal at the cost of more triage. SiteOne caught the core metadata and link issues and adds security and accessibility analyzers I do not have, but does not report sitemap orphans, thin or duplicate content, or whether external links actually resolve.

Two tools I could not run, and the report says so instead of faking it: SEOnaut's documented deployment is Docker Compose with MySQL and my benchmark VM has no Docker, and OpenSEO needs Docker or Cloudflare plus the paid key. Their rows in the comparison are doc-based and labelled unverified by running.

The best moment of the benchmark was Lighthouse catching two bugs in my fixture that I had initially accepted as fine: a relative `Sitemap:` line in robots.txt and relative canonicals. Both became new checks before release. That is what a benchmark is for. It grades the grader.

## What a Lighthouse SEO 100 actually means

Lighthouse scored both of my live sites SEO 100, which sounds like a verdict and is not. The SEO category is 10 scored audits, each binary pass or fail, plus one manual structured-data check that does not affect the score. The scored list is mostly crawlability basics: not blocked from indexing (the heavily weighted one), successful HTTP status, valid robots.txt, crawlable links, a title, a meta description, descriptive link text, image alt text, valid hreflang, valid canonical.

That is a good checklist. It is also a small one. It says nothing about duplicate titles across pages, orphan pages, broken links three levels deep, or whether your sitemap matches your site, because Lighthouse audits one URL at a time and those are site-shaped problems. And the number people usually worry about, performance, is a separate category entirely: on the same runs where SEO was 100, Performance was 51 on this site and 72 on whenwhere.biz. Core Web Vitals live over there, not in the SEO score.

My own crawler on those two sites found no critical or high findings, and a pile of low-severity polish: titles and meta descriptions running long, heading order skips. Both statements can be true at once. Lighthouse says each page passes the basics. A crawler says the site has drift worth cleaning up. You want both views, and you should not confuse either one with ranking, which neither tool measures.

## Python or Node for crawling?

A fair question, since half the field is Node: Lighthouse is Node-native, SerpBear is Next.js, and Crawlee is the Node crawling framework people reach for. The Python side has Scrapy, requests or httpx, BeautifulSoup, and Playwright, which exists on both sides.

The honest answer is that for SEO crawling, the language is rarely the bottleneck. Crawling a site politely means waiting: a delay between requests, respecting crawl-delay, backing off on a 429. When you cap yourself at a few requests per second out of politeness, the event loop versus threads argument is academic. The work per page is parsing HTML and running checks, which both ecosystems do fine.

Where Node genuinely wins is JavaScript rendering and Lighthouse integration. If the sites you audit are SPAs, you need a real browser, and the Node tooling around that (Playwright, Puppeteer, Lighthouse itself) is the home turf. Where Python won for me is simpler: my stack is Flask, Jinja, and SQLite, the tool is one container with no account system to secure, and the CLI doubles as a CI gate that fails a build on critical findings. My v1 has no JavaScript rendering at all, which is its biggest capability gap, stated in the README rather than discovered by users. SPA sites will look empty to it. That is a scope decision, not an oversight, and Playwright support is the obvious next step if I ever need it.

## What is deliberately out of scope

No backlinks, no keyword research, no rank tracking. Not because they do not matter, but because they are paid data wearing a free tool's clothes, and bolting on an API key requirement changes what the thing is. If you need that surface, OpenSEO with a DataForSEO key is the honest route, and Google Search Console is free, essential, and the only source that actually knows how Google sees your site. No crawler, mine included, substitutes for it.

The crawler is also polite and defensive by default: robots.txt respected (with an explicit override for your own sites), an identifying user agent, crawl-delay honored, a 429 aborts the run, and an SSRF guard blocks private and loopback targets unless you explicitly allow local auditing. A tool that fetches arbitrary URLs on request is an SSRF machine if you let it be, so it does not get to be one.

## Lessons

Three, in order of how much they cost me to learn. First, the shape of the tool is decided by the platform constraint you find first, and CORS decided this one before any feature list did. Second, a benchmark you grade yourself is still worth running, as long as you label it and read the other columns harder than your own. Third, a perfect score on a 10-item checklist is a floor, not a finish line.

The code is MIT, the demo is seeded fiction, and the full comparison with method and caveats is in the repo: [seo-site-auditor on GitHub](https://github.com/enonymous1/seo-site-auditor), [frozen demo](https://enonymous1.github.io/seo-site-auditor/).
