---
title: "The EXIF Remover That Asks for Your Photo Is the Problem: Building exif-scrub"
slug: exif-scrub-photo-metadata-without-uploading
date: 2026-12-30
summary: "Most online EXIF removers start by asking you to upload the photo, GPS coordinates and all. I built one that runs entirely in the browser, proves it with a content security policy, verifies its own exports byte for byte, and ships with a history page that explains what your photos have been carrying since 1995."
tags: [javascript, privacy, exif, react, typescript]
image: /static/images/project-thumbs/exif-scrub.png
card: 0 uploads · connect-src 'none' · pixels byte-identical
pinned: false
---

Search for an EXIF remover and the first thing most of them ask for is your photo. Upload it here, we will strip the GPS coordinates, the camera serial number, and the timestamp, and hand it back clean. The service may be perfectly honest. That is not the point. The point is that you just sent the exact data you wanted gone to a stranger's server, and the only evidence it was deleted is a privacy policy.

So I built [exif-scrub](https://enonymous1.github.io/exif-scrub/): a static page that reads, edits, and scrubs photo metadata entirely in your browser. There is no backend, no analytics, and no external font or script. The built page carries a Content Security Policy of `connect-src 'none'`, which means the browser itself blocks the page from opening any network connection. The privacy claim is enforced by the platform, not promised by me. View source, check the policy, pull the network cable: it still works.

**TL;DR**

- Photo metadata leaks more than location: serial numbers link accounts, embedded thumbnails remember crops, and MakerNote keeps a second copy of what you thought you deleted.
- Fields are grouped by privacy risk, with presets (Share-safe, Strip everything, Edit only, Custom) instead of an all-or-nothing strip button.
- JPEG export rewrites only the metadata segments. The compressed image data is spliced through untouched, then the export is re-parsed and verified: removed fields gone, kept fields present, pixels byte-identical.
- Both libraries I started with were effectively unmaintained, so the writer is now my own code and the reader is a maintained one, lazy-loaded.
- The tool ships with a [Background & history](https://enonymous1.github.io/exif-scrub/#/history) page: a 1995 to 2026 timeline, a clickable anatomy of a JPEG, and the failure modes that make metadata interesting.

## What a photo actually carries

One geotagged photo is a data point. Ten evening photos at the same coordinates are a home address. School, workplace, and a child's routine all emerge from repetition, not from any single file. That aggregation problem is why "my photos only have GPS sometimes" is weaker comfort than it sounds.

Location is only the headline. Body and lens serial numbers are permanent hardware identifiers: a real-name account and a pseudonymous account that both publish originals from the same camera can be linked with no GPS involved. Camera-owner and artist fields inherit your real name, email, or phone from setup screens and travel with every export. Exact timestamps reveal when a home sits empty during travel.

Two leaks surprise people most. The first is the embedded thumbnail: a crop is not a redaction if the pre-crop preview is still inside the file, viewable at thumbnail size. The second is MakerNote, the proprietary vendor blob inside EXIF. Clear the serial number by name while leaving MakerNote in place and the serial may still be recoverable from the binary blob by a specialized reader. Deleting fields one by one is not the same as removing the copies.

And the layers duplicate each other. GPS can live in EXIF and again in XMP, so scrubbing one and leaving the other accomplishes nothing. PNG text chunks carry whatever an image generator wrote into them, which lately means full AI prompts, including anything personal typed into the prompt.

## Risk tiers instead of a strip button

The usual interface is one button: remove everything. That is safe, and it also destroys the exposure settings, focal length, and lens data that photographers legitimately want to keep and share. The opposite default, keep everything, is how serial numbers end up on public posts.

exif-scrub sorts every field into a risk tier. High is GPS, location names, serials, owner and artist names, MakerNote, unique image IDs, and the embedded thumbnail. Medium is timestamps, make and model, software, descriptions, and contact fields. Low is exposure, focal length, ISO, dimensions, and orientation, the craft data that says how the photo was taken without saying where or by whom.

Presets sit on top of the tiers. Share-safe, the default, drops High and Medium and keeps Low. Strip everything removes all metadata segments. Edit only keeps everything and just applies your edits. Custom is per-field checkboxes, and touching one switches you there without losing the preset's starting point. A short list of typed fields can be edited or added, with validation, so fixing a wrong timestamp does not require a second tool.

Format support is labeled honestly in the interface. JPEG gets the full treatment: view, edit, export. PNG and WebP are strip-only, by removing metadata chunks losslessly. HEIC, AVIF, TIFF, and GIF are read-only, with export disabled and the reason stated, rather than a button that quietly re-encodes your photo through a canvas and calls it cleaned.

## Verify the export, do not trust it

A scrubber that says "done" is making the same kind of promise as the upload sites. So after export, the tool re-parses the exact bytes it produced and shows the result: the removed fields are gone, the kept fields are present, and the compressed pixel data is byte-identical to the original. That last check matters. The JPEG writer rebuilds only the metadata segments and splices them into the original segment stream, so the image itself is never decoded and re-encoded. No generation loss, no quality slider, no surprises.

There is a built-in fictional sample photo for trying all of this safely: drawn in the browser, GPS at Null Island (0, 0), serial number `FICTIONAL-0001`. Its segment stream is measured, not illustrative. The sample is 26,711 bytes, and 80 percent of it is the compressed image scan. EXIF is 15.4 percent. Share-safe rebuilds that EXIF block down to 274 bytes. Those numbers are guard-tested against the real file, so the page cannot drift into claiming sizes the sample does not have.

## Both libraries were dead, so one got replaced and one got written

The first version leaned on two libraries: piexifjs for writing and exifr for reading. Checking their health turned up a familiar story. piexifjs last shipped in 2019 and silently drops unknown tags on rewrite, which is a bad property for a tool whose job is deciding what survives. exifr last released in 2021. Neither is a scandal; EXIF moves slowly. But unpatched and unmaintained is a poor foundation for a privacy tool.

The reader is now ExifReader, actively maintained, in its lean composable build, lazy-loaded from the same origin on first file read so it costs nothing until you open a photo. The writer is my own raw-entry serializer. Writing it fixed the unknown-tag problem outright: tags the tool does not recognize are listed as medium risk, removed by Share-safe, and preserved byte-for-byte when you choose to keep them. A trial with kill criteria came first, in a scratch copy, before either swap touched the real tree. As of this writing the suite is 186 tests, with accessibility checks clean across 28 device-descriptor screenshots, desktop and mobile, dark and light.

## The history page is half the project

Somewhere along the way the explanations outgrew tooltips, so the tool has a second tab: [Background & history](https://enonymous1.github.io/exif-scrub/#/history). It covers the timeline from Exif's 1995 origins through the phone era to C2PA content credentials, a clickable anatomy of a JPEG where every segment and IFD card opens its marker hex, identifier bytes, common fields, and what each preset does to it, and a proportional bar showing where the sample photo's bytes actually go.

It also covers the layers honestly. EXIF, IPTC, XMP, and ICC profiles coexist in one file, duplicate each other's facts, and only C2PA is signed. The failure catalog is my favorite part: no timezone for two decades, ASCII-only text until 2023, unsigned and forgeable everything, and the quiet one, stripping metadata destroys photographer credit and rights information along with the GPS. Privacy and provenance pull in opposite directions, and pretending otherwise helps nobody.

Every visual on that page is tied to something checkable. The byte bar is measured from the sample. The privacy card tags are guard-tested against the same classifier the tool uses, including the awkward cases: XMP is medium to high risk because mirrored GPS is high while edit history is medium, and the children-and-school entry gets no invented tier, just the stronger recommendation. If the tool's behavior changes, the tests make the page change with it.

## Try it

The tool is live at [enonymous1.github.io/exif-scrub](https://enonymous1.github.io/exif-scrub/), the history page is one tab over, and the source is on [GitHub](https://github.com/enonymous1/exif-scrub). Start with the fictional sample, watch the verification panel re-parse the export, then decide whether it earns a real photo. That order, proof before trust, is the whole design.
