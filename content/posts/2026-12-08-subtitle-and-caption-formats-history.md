---
title: "Subtitles Are a Format War: SRT, ASS, WebVTT, TTML, and the Bitmaps"
slug: subtitle-and-caption-formats-history
date: 2026-12-08
summary: Subtitle formats split into four waves — broadcast grids, optical-disc bitmaps, PC-era text formats, and web/streaming standards. Why .srt won on simplicity, why .ass still rules anime, and why HDR and accessibility rules are breaking legacy formats.
tags: [subtitles, captions, video, formats, accessibility]
pinned: false
---

Every subtitle file is an answer to the same engineering question: do you send the player rigid visual instructions — pixel bitmaps, fixed screen coordinates — or lightweight text and let the player style it? For thirty years, formats have swung between those poles, and the result is that a modern media library can contain a dozen subtitle formats that all do nominally the same job.

This is the history of how we got here: four overlapping waves, the two formats from the turn of the millennium that still anchor the enthusiast world, and the accessibility and HDR pressures now exposing the limits of the old designs.

## TL;DR

- **Broadcast came first.** North America's CEA-608 hid captions in analog scan line 21; Europe used Teletext page 888. Both were fixed character grids, and both are still embedded in broadcast chains today.
- **Optical discs chose bitmaps.** DVD VobSub and Blu-ray PGS store pre-rendered pictures, not text — which is why extracting them means OCR, and why some Plex clients transcode instead of playing them.
- **The PC era chose text.** SubRip (.srt, 1999) won by being almost nothing: an index, two timestamps, and lines of text. SubStation Alpha (.ssa/.ass, 1996) went the opposite way — full typesetting, vector drawing, karaoke — and still owns anime subtitling.
- **The web split in two.** Browsers standardized on WebVTT (SRT's cleaned-up descendant); broadcasters and streamers standardized on XML-based TTML and its IMSC1 profile.
- **Nothing ever fully dies.** EBU-STL from 1991, CEA-608 from the analog era, and .srt with no standards body at all all remain in daily use, because ecosystem alignment beats feature breadth.
- **New pressure:** the European Accessibility Act (2025), the FCC's caption-customization rule (compliance deadline August 2026), HDR brightness, and 360° video all punish formats that hard-code how captions look.

```mermaid
timeline
    title Subtitle and caption formats by era
    1991 : EBU-STL (European broadcast interchange)
    1996 : SubStation Alpha (.ssa) for anime fansubbing
    1998 : SAMI (Microsoft)
    1999 : SubRip (.srt) and SubViewer
    2000 : MicroDVD frame-numbered cues
    2004 : TX3G timed text for MP4 : First TTML draft (DFXP)
    2010 : TTML1 finalized : WebSRT draft (becomes WebVTT)
    2018 : TTML2 and IMSC1 unify broadcast/streaming
    2025 : European Accessibility Act takes effect
    2026 : FCC caption-customization compliance deadline
```

## The format zoo at a glance

| Format | Extension | Origin | Era | Paradigm |
|---|---|---|---|---|
| EBU-STL | .stl | European Broadcasting Union | 1991 | Binary fixed-block broadcast interchange |
| CEA-608 | .scc (delivery) | EIA (now CTA) | 1990s | Analog Line 21 text grid |
| SubStation Alpha | .ssa | Kotus | 1996 | Scripted styled text for fansubbing |
| SAMI | .smi | Microsoft | 1998 | HTML/CSS-like sync blocks |
| DVD VobSub | .idx + .sub | DVD / VobSub software | DVD era | 4-color raster bitmaps |
| SubRip | .srt | Brain, T.V. Zuggy | 1999 | Minimalist timed text |
| MicroDVD | .sub | MicroDVD Player | 2000 | Frame-numbered text cues |
| Advanced SSA | .ass | Gabest (VSFilter) | Post-SSA v4 | Vector drawing, overrides, karaoke |
| CEA-708 | Embedded | CEA / CTA | DTV transition | Digital caption services, 64 colors |
| TX3G | tx3g sample entry | 3GPP / ISO | 2004–2006 | Timed text native to MP4 |
| Blu-ray PGS | .sup | Blu-ray standard | HD era | 256-color HD bitmaps |
| TTML / IMSC1 | .ttml | W3C with SMPTE, EBU | 2004–2018 | Strict XML broadcast/streaming profiles |
| WebVTT | .vtt | WHATWG / W3C | 2010–2011 | HTML5 track text with CSS styling |

## Wave 1: Broadcast grids — Line 21 and Teletext

Closed captioning started as broadcast engineering: squeezing text into spare bandwidth inside an analog signal. In North America, CEA-608 — "Line 21 captions," because the data rode invisibly in scan line 21 of the NTSC signal — carried four caption channels (CC1–CC4) and four text services in a fixed grid of monospaced white letters on a black box, often all uppercase. The character set covered seven Latin-script languages. Post-production houses exchanged captions as Scenarist .scc files, a workflow that persists today.

Digital television brought CEA-708: up to 63 caption services per stream, Unicode, eight fonts, 64 colors, adjustable opacity, freely positioned windows. But broadcast chains still embed 608 payloads inside 708 streams ("608 over 708") for legacy receivers, and there is no standard way to down-convert native 708 back to 608 — the older format simply cannot represent the styling or character sets. Dual-compatible delivery is the permanent compromise.

Europe went a different route: World System Teletext, with subtitles on page 888 by convention, rendered in eight colors on a 40×25 grid. To exchange subtitles between broadcasters in the floppy-disk era, the EBU published EBU-STL in February 1991: a rigid binary file with a 1,024-byte header followed by 128-byte blocks, the whole file locked to 25 or 30 fps and a single character code table. It has famous conversion hazards — Teletext color codes occupy visible character cells, so a leading style code shifts the text right and eats a column — yet it remains entrenched because the installed base of Teletext decoders is vast and the bandwidth cost is tiny.

## Wave 2: Optical discs — subtitles as pictures

DVD and Blu-ray players were not expected to run font-rendering engines, so discs store subtitles as pre-rendered raster graphics. DVD subtitle streams are 4-color run-length-encoded bitmaps (background, shadow, outline, text) at standard-definition frame sizes. The PC ripping tool VobSub popularized extracting them as a pair: a text .idx index with timestamps and palette, and a binary .sub holding the images. The Library of Congress notes the format has no unified formal specification outside tool implementations.

Blu-ray's Presentation Graphic Stream (.sup) kept the bitmap approach and removed the bottlenecks: full 1920×1080 frames, 256-color palettes with per-color opacity, 90 kHz timing ticks, forced-subtitle flags, fades via repeated redraws.

The cost of pictures instead of text shows up in a home library. Bitmap subtitles upscale poorly, carry no searchable character strings or language tags, and force server-side burn-in transcoding on Plex-style setups when the client cannot render them. Recovering editable text means OCR — Tesseract or newer engines inside tools like Subtitle Edit — with all the error correction that implies.

## Wave 3: The PC era — SRT minimalism vs. ASS maximalism

Around 1998–2000, video moved to PCs, and AVI containers with DivX/XviD codecs could not hold graphic DVD subtitle streams — only text. That constraint produced a burst of lightweight sidecar formats for desktop players. Two of them defined opposite ends of the design space, and both are still here.

### SubRip: the format that won by omitting everything

SubRip (.srt) was created in 1999 by Brain and first released March 3, 2000, alongside a free Windows DVD-ripping utility that pulled frames with AviSynth and extracted subtitle text and timings into a file editable in Notepad. Each block is four things: a sequential number, start and end timestamps separated by `-->` with a comma before the milliseconds, one or more text lines, and a blank line.

That is the entire format, and it is why .srt became the near-universal interchange format — DirectShow filters, desktop players, hardware players, and YouTube (which added SRT caption support in August 2008) all speak it.

The catch: .srt never had a standards committee, so everything beyond the core is unofficial convention. HTML-style bold/italic/color tags may render, be stripped, or apply to a whole line depending on the player. Pixel coordinates appended to timestamp lines are mostly ignored. And there is no encoding declaration, so parsers guess from byte-order marks and heuristics — the classic source of garbled text when a legacy Windows code page meets a UTF-8-only platform.

### SubStation Alpha: typesetting as a programming language

SubStation Alpha went the other way. Kotus created .ssa in 1996 for anime fansubbing — overlaying translated dialogue, signs, and karaoke first on VHS, then on digital encodes. Gabest extended SSA v4 into Advanced SubStation Alpha (.ass) inside VSFilter, adding named styles, virtual-resolution scaling, inline override tags for karaoke timing, animated transforms, blur, opaque boxes, and vector drawing commands. Paired with Matroska containers and embedded font attachments, .ass enabled "softsubbing" — styled subtitles that no longer had to be burned into the video. Aegisub became the authoring tool; Crunchyroll made it commercial practice.

ASS has never been ratified by a standards body. Its real specification is the original script notes plus the behavior of two reference renderers: VSFilter and its forks, and the open-source libass (used by mpv, VLC, FFmpeg, HandBrake, and Crunchyroll). libass is still actively maintained — release 0.17.5 shipped in June 2026 — largely in service of precise VSFilter parity, because decades of fansubs depend on pixel-exact quirks.

### The peers that mostly faded

The era had other contenders. Microsoft's SAMI (.smi, 1998) used HTML/CSS-like sync blocks with no explicit end times; it survives mainly in Korean subtitles. SubViewer (.sbv, 1999) came from a friend of SubRip's creator and also landed on YouTube in 2008. MicroDVD (.sub, 2000) keyed cues to frame numbers instead of time — play it at the wrong frame rate and drift compounds to roughly 42 seconds by frame 25,000. Sharing the .sub extension with both SubViewer and binary VobSub caused endless confusion. TX3G (2004/2006) put timed text natively inside MP4 containers, where it still lives quietly in phone-recorded and iTunes-era files.

## The same cue, four formats

The design philosophies are easiest to see side by side. One line of dialogue, four ways:

**SRT** — index, timestamps, text. Nothing else is guaranteed:

```text
1
00:00:01,000 --> 00:00:03,500
<i>We need to talk about the format war.</i>
```

**WebVTT** — SRT's descendant, with a header, period milliseconds, and voice labels:

```text
WEBVTT

00:00:01.000 --> 00:00:03.500
<v Narrator>We need to talk about the format war.</v>
```

**ASS** — a styled event with an override tag, positioned by the script's virtual resolution:

```text
Dialogue: 0,0:00:01.00,0:00:03.50,Default,,0,0,0,,{\pos(960,980)}We need to talk about the format war.
```

**TTML** — strict XML, layout and styling declared up front:

```xml
<p begin="00:00:01.000" end="00:00:03.500" region="bottom">We need to talk about the format war.</p>
```

## Wave 4: The web splits — WebVTT for browsers, TTML for broadcast

HTML5 forced a choice. In 2010 the WHATWG picked a lighter SRT-derived format over XML: first drafted as WebSRT, renamed WebVTT once the syntax diverged from real SRT files, and paired with the HTML `<track>` element in January 2011. The W3C took over in 2014; the format gained mandatory UTF-8, voice labels for screen readers, comment blocks, regions, cue positioning, and CSS `::cue` styling. YouTube added .vtt support in 2013, Firefox enabled it by default in 2014, and it reached W3C Candidate Recommendation in 2019. It is now the only natively supported text-track format in HTML5 video — though desktop editors like Premiere Pro, DaVinci Resolve, and Final Cut Pro still lack native VTT workflows and default to SRT.

Broadcasters and streamers needed stricter layout determinism and legacy interoperability, so they built on TTML: first draft 2004, TTML1 in 2010, TTML2 in 2018. Industry profiles multiplied — SMPTE-TT in the US (with Base64 tunneling for CEA-608/708, DVB, and Teletext payloads, plus embedded PNG images), EBU-TT variants in Europe — until W3C unified them in IMSC1, with Text and Image profiles. By 2018, IMSC1 and EBU-TT-D were the interoperability baseline across ATSC, DVB, HbbTV, Apple HLS, Netflix, and CMAF.

YouTube also illustrates the risk of the undocumented path. Its proprietary SRV3/.ytt format allowed rich styling — custom fonts, colors, placement, ruby annotations — that official uploads could not match, and VTuber and anime subtitling communities built workflows on it. In January 2026 YouTube temporarily disabled SRV3 uploads and serving, citing playback failures; uploads were restored that February, but playback of heavily stylized captions remains restricted on some devices. A format with no specification can change under you at platform speed.

## Feature comparison

| Feature | SRT | ASS | SAMI | MicroDVD | WebVTT | TTML/IMSC1 |
|---|---|---|---|---|---|---|
| Paradigm | Plain text | Scripted INI-style text | HTML/CSS subset | Frame-indexed text | Text + CSS | Strict XML |
| Timing | Elapsed, 1 ms (comma) | Elapsed, 10 ms | Start-only sync | Frame numbers | Elapsed, 1 ms (period) | Elapsed/frame/tick |
| Encoding | Undeclared | Undeclared | Undeclared | Undeclared | UTF-8 required | XML-declared |
| Formatting | Unofficial tags | Full override tags | HTML + CSS classes | Brace codes | Spans, voice, `::cue` | XML style attributes |
| Positioning | Unofficial coordinates | PlayResX, margins | None | Rarely supported | line/position/regions | Layout regions |
| Graphics | None | Vector drawing, karaoke | None | None | Vertical text | Base64 PNG (image profile) |
| Standard | De facto | Renderer-defined | Proprietary legacy | Informal legacy | W3C Candidate Rec. | W3C/SMPTE/EBU/ISO |

## Why the old formats will not die — and what is finally pressuring them

Format longevity has depended less on feature breadth than on ecosystem alignment. .srt endures as universal glue. .ass survives where bespoke typesetting matters. EBU-STL and CEA-608/708 persist inside regulated broadcast pipelines. WebVTT and IMSC1 carry web and streaming forward. Every attempt to replace one of these has to move an installed base, not just win a spec comparison.

Two forces are now pushing harder than spec elegance ever did:

**Accessibility law.** The European Accessibility Act took effect June 28, 2025, requiring covered services to meet EN 301 549/WCAG standards for newly published online video. In the US, the FCC's caption display customization rule — effective September 2024, compliance deadline August 17, 2026 — requires viewer-configurable fonts, colors, sizes, and backgrounds that are proximate, discoverable, previewable, and persistent. That mandate directly favors customizable standards (CEA-708, WebVTT, IMSC1) over rigid legacy captions whose look is baked in.

**New display physics.** SDR video treats peak white as a 100-nit reference; HDR describes peaks up to 10,000 nits. Legacy subtitle files encode nominal RGB values, not physical brightness, so white SRT, ASS, or PGS subtitles can be blinding against dark HDR scenes — players like mpv now add explicit subtitle luminance caps. In 360° and VR video, flat bottom-center placement breaks when the viewer looks away from the speaker, and teams are experimenting with head-locked versus world-locked caption placement. Neither problem is expressible in a 1999 text file.

## The practical takeaway

If you keep a media library, the format map is simple:

- **.srt** for maximum compatibility; accept that styling and encoding are conventions, not guarantees.
- **.ass** when typesetting is part of the work — and keep a libass-based player around to render it faithfully.
- **WebVTT** for anything delivered in a browser.
- **TTML/IMSC1** when a broadcaster or streaming platform is paying for determinism.
- **Bitmaps (VobSub/PGS)** are archival artifacts of the disc era; convert to text with OCR if you want search, restyling, or cheap client playback.

Thirty years in, the trade-off has not changed — rigid pictures versus flexible text. What has changed is who gets to decide how captions look: increasingly, the viewer, backed by law. The formats that survive the next wave will be the ones that let them.

## Sources

- Library of Congress, [SubRip Subtitle format](https://www.loc.gov/preservation/digital/formats/fdd/fdd000569.shtml) and [VobSub Subtitle File](https://www.loc.gov/preservation/digital/formats/fdd/fdd000571.shtml)
- [SubRip](https://en.wikipedia.org/wiki/SubRip), [SAMI](https://en.wikipedia.org/wiki/SAMI), [WebVTT](https://en.wikipedia.org/wiki/WebVTT), and [Timed Text Markup Language](https://en.wikipedia.org/wiki/Timed_Text_Markup_Language) — Wikipedia
- [libass](https://github.com/libass/libass) and its [releases](https://github.com/libass/libass/releases)
- W3C, [TTML Profiles for Internet Media Subtitles and Captions 1.0.1 (IMSC1)](https://www.w3.org/TR/ttml-imsc1.0.1/)
- Aegisub, [ASS override tags](https://aegisub.org/docs/latest/ass_tags/)
- YouTube Community, [temporary issues with YTT/SRV3 captions files](https://support.google.com/youtube/thread/403530058) (January–February 2026)
