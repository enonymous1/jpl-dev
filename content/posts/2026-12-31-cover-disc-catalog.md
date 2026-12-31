---
title: "I Found My Old PC Gamer Demo Discs and Built Them an Index"
slug: cover-disc-catalog
date: 2026-12-31
summary: "Forty PC Gamer demo discs from 1995 to 2001, five empty folders, 26.15 GiB of disc images recompressed per disc to 19.88 GiB, 85,519 files indexed, and a searchable catalog with identified demos, curated links, and title cards. The discs stay private; the index is public."
tags: [python, typescript, react, data-pipeline, preservation, retro-gaming]
image: /static/images/cover-disc-catalog/desktop-dark.png
card: 40 discs · 85,519 files indexed · 29/42 exact on the Internet Archive
pinned: false
---


My old PC Gamer demo discs survived as disc images in an archive:
40 discs with content, spanning July 1995 to April 2001, plus 5
empty folders (January 1998, March 1999, June 2000, January 2001,
and one optimistic February 2005) that read like placeholders for
discs meant to be filled in later.

<p>
  <a href="/static/images/cover-disc-catalog/timeline-light.png"><img src="/static/images/cover-disc-catalog/timeline-light.png" alt="Bar chart of discs by year, owned in red with hatched missing segments, 1995 to 2001 plus a 2005 placeholder, light theme" width="49%"></a>
  <a href="/static/images/cover-disc-catalog/timeline-dark.png"><img src="/static/images/cover-disc-catalog/timeline-dark.png" alt="Bar chart of discs by year, owned in red with hatched missing segments, 1995 to 2001 plus a 2005 placeholder, dark theme" width="49%"></a>
</p>

*The stash by year: 40 owned discs and 5 empty-folder placeholders.
Source: the catalog data, 45 entries.*

Cover discs were how a lot of us tried games before broadband made
demos a download. Each disc is a small time capsule: a handful of
demos, some patches, a DirectX redistributable, a WinZip installer, and
usually a Coconut Monkey sighting. The problem is that a stack of discs
has no index. "Which disc had the Fallout Tactics demo?" is a question
you answer by mounting discs one at a time, unless you build something.

So this became three projects in a trench coat: back the discs up,
index what is on them, and publish the index.

## Step one: back them up, privately

The discs lived in one existing 7-Zip archive: 63 files,
28,073,021,319 bytes of disc images packed to 21,680,569,431 bytes
with a small LZMA2 dictionary. That ratio is the first lesson. Demo
installers and videos are already compressed, so archive compression
only shaves off about a quarter, and the split by era is stark:
1995 to 1997 discs compress to mostly 51 to 68% of their source
size, while 1999 to 2001 discs land at mostly 86 to 97%, because by
then everything on the disc arrived pre-compressed.

<p>
  <a href="/static/images/cover-disc-catalog/compression-ratio-light.png"><img src="/static/images/cover-disc-catalog/compression-ratio-light.png" alt="Scatter chart of per-disc compression ratio from 1995 to 2001, rising from about 51 percent to 97.1 percent, light theme" width="49%"></a>
  <a href="/static/images/cover-disc-catalog/compression-ratio-dark.png"><img src="/static/images/cover-disc-catalog/compression-ratio-dark.png" alt="Scatter chart of per-disc compression ratio from 1995 to 2001, rising from about 51 percent to 97.1 percent, dark theme" width="49%"></a>
</p>

*Each dot is one disc: archive size as a percent of source, from
July 1995 at 50.8% to April 2001 at 97.1%. Source: the per-disc
recompress manifest in the catalog data, 40 owned discs.*

One archive is also the wrong shape for a cloud backup. Restoring
one disc means downloading all 20 GB, and one corrupt archive puts
the whole stash at risk. So I extracted it and recompressed one
archive per disc, each tested and SHA-256 hashed, with a manifest
recording every size and ratio. The surprise: the per-disc total,
19.88 GiB, came out smaller than the original single solid archive,
even after giving up cross-disc solid compression, because the
original used a small dictionary and the recompress used maximum
settings with a 128 MB one. Per-disc archives also mean adding a
disc later uploads one new file, and a restore pulls only the disc
I want.

The obvious question came up: why not put the ISOs on GitHub and make
it a public download archive? Three reasons, in increasing order of
importance:

1. GitHub Pages sites are capped at 1 GB published, with a soft
   bandwidth limit of 100 GB a month. One CD image is most of that
   budget.
2. GitHub blocks repo files over 100 MiB, and Git LFS bandwidth counts
   against the repo owner. Release assets would technically fit, but
   using Releases as a public file host for other people's software is
   asking for a takedown.
3. A demo being free to play is not the same as free to redistribute.
   The disc as a whole, the magazine interface, artwork, videos, and
   patches, has no blanket permission attached. The Internet Archive
   already preserves hundreds of these discs, with the staff and the
   takedown process to match. My GitHub account carries my whole
   portfolio. It does not need to be the blast radius for a DMCA claim.

So the split is: disc images stay private, the catalog goes public,
and download links point to the Internet Archive.

## Step two: index the discs

<p>
  <a href="/static/images/cover-disc-catalog/pipeline-light.png"><img src="/static/images/cover-disc-catalog/pipeline-light.png" alt="Five-step pipeline diagram: one solid archive, recompress per disc, index the images, identify contents, publish the index, light theme" width="49%"></a>
  <a href="/static/images/cover-disc-catalog/pipeline-dark.png"><img src="/static/images/cover-disc-catalog/pipeline-dark.png" alt="Five-step pipeline diagram: one solid archive, recompress per disc, index the images, identify contents, publish the index, dark theme" width="49%"></a>
</p>

*The whole pipeline. The left half stays private; only the index
publishes.*

The indexer is a Python command line tool, standard library only. It
parses ISO 9660 by hand: the primary volume descriptor, the Joliet
supplementary descriptor for long mixed-case names, and the directory
tree, including directories that span multiple 2048-byte sectors and
the both-endian integer fields the format insists on. For each image
it computes a streaming SHA-256, lists every file with its size and
date, and classifies files heuristically by extension and path:
installer, patch, video, audio, docs, archive, and so on. The UI
labels that classification as a heuristic, because it is one.

The rule I cared most about: hand-written metadata is never
overwritten. Issue numbers, dates, demo lists, and notes live in a
JSON file I edit by hand. The indexer matches scans to those records
by exact image identity (CRC32 plus size), then by folder date, and
fills blanks only. That ordering turned out to matter: nine discs
carry generic image names, `PC_GAMER.ISO` four times and `Image.iso`
five times, and the first version matched by filename. It attached
the December 1995 scan to July 1995, consumed it, and reported 52
discs from 45 folders. Every extra entry got accounted for by name,
the scan records themselves were intact, and matching by identity
fixed it, with a regression test named after the bug. Re-running a scan
after re-ripping a disc cannot eat my notes. That rule is a test, not
a hope.

Validation is part of the pipeline too. Bad dates and duplicate disc
ids fail the build loudly. Two ISOs with the same hash get flagged as
duplicates and kept as separate entries, because silently merging
them would hide exactly the fact I need to see.

The catalog started from the archive listing itself, and the listing
answered the format question: every folder holds disc images only,
no extracted file trees. Twenty discs are ISO images and twenty are
BIN/CUE pairs. Two folders hold two discs each: December 1997
(`PCG3_9_1` plus `RBSII1`) and October 1998 (`PCGAMER4_4.ISO` plus
`PCGAMER4_4B.ISO`). The filenames often encode volume and issue,
`PCG5_7`, `PCGAMER3_12`, even `PCGAMER4_1A` for July 1998,
suggesting a disc A whose disc B I do not have. The image timestamps
sit in March 2024, which is when this stash took its current shape.

Then I ran the indexer over the extracted images, raw BIN sectors
and all. Forty discs indexed in about two and a half minutes,
85,519 file entries listed, zero per-disc errors, and every image
CRC32 cross-checked against the archive listing. Volume labels came
back for 34 of 40 discs. The cue sheets settled a small mystery: May
1996 and May 1998 really do carry audio tracks alongside the data
track, which their oversized cue files had hinted at.

The duplicate report was the best surprise. There are 4,525 distinct
file contents shared across discs, 35,157 occurrences in total, and
almost all of it is installer payload: DirectX driver trees repeated
inside demo folders, the magazine interface, AOL and Acrobat
installers. One DirectX driver INI appears 144 times across 21
discs. The largest shared file is a 21 MB AOL setup program on six
discs. A cover disc, it turns out, is mostly other people's
redistributables wearing a magazine interface.

That left one gap. Hand-written demo lists covered two discs,
November 1996 and April 2001, because those were the two I had typed
up by hand. Every other disc showed folder names from the 8.3 era:
`BRAIN13/`, `BITDATA/`, `PUNKGRUB/`, `HODJPODJ/`. Accurate, and
useless to anyone who did not already know what was in them.

So the catalog grew a description mapping: 269 hand-maintained
entries keyed by folder name, each with a display title, a kind
(demo, patch, video, interface, redistributable), a confidence label
(confirmed, likely, or unknown), and a note on the basis for the
identification. It now identifies 868 of 1,597 top-level rows,
54.3% of rows and 74.5% of bytes. The rest stay unknown, labeled as
unknown. A wrong game title presented as fact would be worse than
`PUNKGRUB/` presented honestly. Better classification came with it:
the catch-all "other" category dropped from 68.8% of files to 19.9%.

From that mapping, every disc derives its own Demos, Extras, and
Patches lists: 216 demos, 318 extras, and 44 patches across the
collection. The two hand-written lists stay authoritative and are
never merged with derived entries. Likely identifications carry their
label into the lists, and each disc notes its own coverage, so a
short list reads as partial identification rather than a sparse disc.

Confirmed titles also get one curated external link each, MobyGames
first, then PCGamingWiki, then Wikipedia, because official pages for
1995 to 2001 demos are mostly dead or parked. 93 of 121 confirmed
titles are linked, every URL verified live before it shipped. Likely
and unknown titles never link. Linking a guess would compound it.

## Step three: the viewer

The catalog JSON the indexer emits is the whole backend. The viewer is
a static React and TypeScript site on GitHub Pages: search across
discs, demos, extras, patches, top-level contents names, image
filenames, volume labels, and issue codes; filter by year, content
type, and owned or missing status; a timeline of discs per year that
keeps the lone February 2005 placeholder out of the 1995 to 2001 run; and a detail page per
disc with its grouped contents summary, hashes, and Internet Archive
link. The full file listing for a disc is a separate data file that
loads on request: 85,519 entries do not belong in the catalog bundle,
and truncating them silently would be worse than loading them lazily.
Disc pages are hash-routed, so links are shareable without a server.
The disc grid toggles to a sortable table view for comparing all 45
entries at once, and each full file listing is a sortable table too,
name, size, modified date, and category.

Demos, extras, and patches render as small title cards. The obvious
flourish would be box art, and the obvious sources are other
people's scans, hotlinked or committed into a public repo. That is
the redistribution question from step one wearing a smaller hat, so
the cards use generated monogram tiles in the site palette instead:
initials, a kind badge, a confidence label where the identification
is only likely, and the whole card clickable only where a curated
link exists. Tool extras like WinZip and DirectX get a small generic
icon, drawn for the site rather than copied from brand logos. Every
card looks intentional, and none of them depends on someone else's
bandwidth or rights.

One detail fix deserves its sentence because it is the kind of thing
only a screenshot catches: every card spine showed the year except
April 2001, which showed 7.1, its issue code, because the spine
preferred issue code over year when one existed. November 1996 was
doing the same with 2.10. The spine is a scanning aid down a
chronological grid, so it reads the year everywhere now, the issue
code moved into the card metadata, and a guard test asserts every
spine matches the year pattern.

<p>
  <a href="/static/images/cover-disc-catalog/desktop-light.png"><img src="/static/images/cover-disc-catalog/desktop-light.png" alt="Cover Disc Catalog home page on desktop, light theme, showing stats, timeline, filters, and disc cards" width="49%"></a>
  <a href="/static/images/cover-disc-catalog/desktop-dark.png"><img src="/static/images/cover-disc-catalog/desktop-dark.png" alt="Cover Disc Catalog home page on desktop, dark theme, showing stats, timeline, filters, and disc cards" width="49%"></a>
</p>

*The viewer on desktop, light and dark. The theme control stores the
mode, and Auto follows the operating system live.*

<p>
  <a href="/static/images/cover-disc-catalog/mobile-light.png"><img src="/static/images/cover-disc-catalog/mobile-light.png" alt="Cover Disc Catalog home page on a Pixel 7 viewport, light theme" width="32%"></a>
  <a href="/static/images/cover-disc-catalog/mobile-dark.png"><img src="/static/images/cover-disc-catalog/mobile-dark.png" alt="Cover Disc Catalog home page on a Pixel 7 viewport, dark theme" width="32%"></a>
</p>

*The same catalog on a phone viewport (Pixel 7 device descriptor in
the screenshot run, not a real device).*

<p>
  <a href="/static/images/cover-disc-catalog/detail-dark.png"><img src="/static/images/cover-disc-catalog/detail-dark.png" alt="July 1995 disc detail page showing Demos and Extras title cards with monogram tiles, kind badges, and MobyGames links, dark theme" width="64%"></a>
  <a href="/static/images/cover-disc-catalog/list-dark.png"><img src="/static/images/cover-disc-catalog/list-dark.png" alt="Cover Disc Catalog list view on desktop, dark theme, sortable table of all 45 discs" width="32%"></a>
</p>

*Left: July 1995 detail, identified folders as title cards. Right:
the sortable list view of the same 45 discs.*

There is no database and no API, on purpose. The catalog changes when
I run a scan, not when a visitor arrives. A server would add hosting
cost and uptime duty to serve one JSON file.

## Why this stack

This project doubles as portfolio proof, so the stack choices were
deliberate:

- **Python data pipeline:** parsing a binary format, schema
  validation, deterministic output, and a merge rule with tests. That
  is data engineering in miniature.
- **TypeScript and React:** typed data contract shared with the
  pipeline, pure search and filter logic under Vitest, accessibility
  checked with axe in the screenshot run.
- **CI/CD:** GitHub Actions with validate, build, and deploy as
  separate jobs, plus a guard that fails CI if a disc image is ever
  tracked in the repo. The gate at the time of writing: pytest 84,
  Vitest 54, axe zero violations across seven screenshot states.

The ingestion scripts are part of the repo too, byte-identical to the
ones that produced this catalog: the per-disc recompress script, the
indexer scan script, and a sidecar copy script that places each
disc's JSON sidecar beside its archive so the private backup is
self-describing, hash-verified on every copy. An ingestion history
doc records the pipeline in order, inputs, outputs, and lessons, so
the next person with a stack of discs can follow the same path
without reverse-engineering it from commit messages.

What I did not add matters too. No Go service, no Rust rewrite, no MCP
server bolted on for resume keywords. Nothing in this problem needs
them, and pretending otherwise would make the project less honest, not
more impressive.

## Lessons

- Preservation and publication are different jobs. Backing up my own
  discs, indexing them, and redistributing them are three different
  acts with three different risk profiles. Only the first two are
  mine to do casually.
- "Free demo" describes the price, not the license.
- A data contract you validate beats a database you do not need. One
  versioned JSON file, checked on every build, carried the whole
  project.

The catalog is live at
[enonymous1.github.io/cover-disc-catalog](https://enonymous1.github.io/cover-disc-catalog/)
and the code is at
[github.com/enonymous1/cover-disc-catalog](https://github.com/enonymous1/cover-disc-catalog).
What remains is small: the five missing discs are all available on
the Internet Archive, every owned disc is already preserved there in
some rip, and the contribution shortlist from comparing checksums
came out effectively empty. The index is the finished small thing;
the discs stay private.
