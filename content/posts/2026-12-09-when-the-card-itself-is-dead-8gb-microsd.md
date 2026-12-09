---
title: When the Card Itself Is Dead — an 8 GB microSD Recovery That Mostly Wasn't
slug: when-the-card-itself-is-dead-8gb-microsd
date: 2026-12-09
summary: The day after recovering photos from a healthy 1 GB Motorola-era microSD card, an 8 GB card showed up RAW in Windows and hung FTK Imager at 72 MiB. Error-tolerant imaging with DMDE, probe copies to map readability, and a PhotoRec carve of the partial image identified it as a worn-out Wyze camera card — readable for the first ~75 MB, effectively gone after that, and not worth formatting back into service.
tags: [data-recovery, microsd, photorec, dmde, ftk-imager, wyze, forensics]
pinned: false
---

The day after [recovering photos from a 1 GB Motorola-era microSD card](/blog/recovering-photos-1gb-microsd-card/), I plugged in another card. That first card was healthy — it imaged cleanly with no bad blocks, and everything interesting was about deleted files. This one was the opposite problem: the filesystem was mostly intact, and the card underneath it was dying.

## TL;DR

- **RAW does not mean empty.** Windows saw an 8 GB card with a FAT32 partition spanning the whole device, but no mountable filesystem. The partition table was fine; something deeper was not.
- **Sequential imaging hangs on failing flash.** FTK Imager stalled at about 72 MiB and never moved again. A tool that retries a bad sector forever is the wrong tool for a card that cannot read it.
- **Error-tolerant imaging changes the question.** DMDE's Copy Sectors with skip-on-error reads what it can, pattern-fills the holes, and keeps going — but check the counters, not the file size. My first DMDE image grew past FTK's hang point while having successfully read **zero** sectors.
- **Probe before you commit.** Small 4,096-sector test copies at intervals across the card mapped readability in minutes: the first ~75 MB read cleanly, everything after that was 0–62 sectors out of 4,096.
- **The directory survived; the data didn't.** The partial image opened in DMDE and listed the root folder — `DCIM`, a `FOUND.000` full of chkdsk fragments from 2020 — but the file data clusters all sat past the readable region.
- **Carving salvaged the source, not the footage.** PhotoRec carved six ~4.9 MB MP4 segments from the readable chunk. Thumbnails on two of them identified the card: a Wyze camera I had set up at some point. Continuous recording had worn the card out.
- **Formatting will not resurrect worn NAND.** It rewrites the first few megabytes — the part that still works. This card is e-waste; its replacement for camera duty should be a high-endurance card.

The whole job, in order:

```mermaid
flowchart TD
    A["8 GB microSD card<br/>FAT32 partition, RAW volume"] --> B["FTK Imager raw image<br/>hung at ~72 MiB"]
    B --> C["DMDE Copy Sectors<br/>skip-on-error imaging"]
    C --> D{"Good counter<br/>moving?"}
    D -->|"No: Good = 0<br/>pattern fill only"| E["Reseat, different reader<br/>2 MiB test copy clean"]
    E --> C
    D -->|"Yes, then stalls<br/>at ~75 MB"| F["Probe copies<br/>1M / 4M / 8M / 12M / 15.74M"]
    F --> G["Readable: first ~75 MB<br/>after that: 0-62 of 4,096"]
    G --> H["Mine the partial image<br/>root listing readable<br/>file data past the dead zone"]
    H --> I["PhotoRec carve<br/>6 MP4 segments, ~4.9 MB each"]
    I --> J["Thumbnails identify it:<br/>worn-out Wyze camera card<br/>e-waste, do not reformat"]
```

## Step 1: Identify, then try to image

Same opening moves as the first card: check what Windows thinks the device is before touching anything. An 8 GB card, MBR, one FAT32 partition spanning essentially the whole device — but the volume reported no filesystem and size 0. Windows could see the partition; it could not parse what was inside it. No formatting, no initializing, no `chkdsk /f`.

FTK Imager raw image of the physical disk, same as before. This time the progress bar stopped almost immediately. The destination file sat at 75,497,472 bytes — about 72 MiB — unchanged across repeated checks. FTK was not slow; it was hung on a read it would retry indefinitely.

That hang is diagnostic. On the 1 GB card, a clean image proved the flash was healthy and the losses were deletions. Here, the card could not reliably return its own sectors.

## Step 2: Switch to error-tolerant imaging

The fix for a failing device is to stop reading it sequentially with infinite retries. Error-tolerant imagers read the easy areas first, skip sectors that error, fill the holes with a recognizable pattern, log what was skipped, and continue to the end. On Windows, DMDE's Copy Sectors does this: ignore I/O errors, zero retries, jump ahead 2,048 sectors after an error, read back after the jump to recover anything good inside the skipped range, destination set to a **file** — selecting a disk as the destination would overwrite that disk.

The first DMDE run looked like progress. The image file grew past FTK's 72 MiB hang point to 81 MiB. Then I looked at the actual counters:

```text
Current LBA Offset: 342 017 (175 MB)
Good: 0  Bad: 168  Skipped: 341 849
```

Good: **0**. DMDE had not successfully read a single sector. The growing file was pattern fill — `BAD!` and `SKIP` markers where data should be. A growing image file is not evidence of recovery; the Good counter is.

> **Check the counters, not the file size.** An error-tolerant imager will happily produce a full-size file of pattern fill from a device that returns nothing. Good sectors read is the only number that means data.

After reseating the card in a different reader, a 2 MiB test copy of sectors 0–4095 read perfectly — 4,096 sectors, zero errors — and the first 512 bytes of the FTK partial turned out to be a real MBR with a FAT32 partition entry. The start of the card was genuinely readable. So I started a full DMDE pass. It read well until about LBA 148,000 — the same ~75 MB neighborhood where FTK hung — and then Good barely moved while Skipped ballooned by the tens of thousands, with semaphore timeouts on every jump.

## Step 3: Map readability with probe copies

Crawling through a dead region 2,048 sectors at a time, eating a timeout on each jump, could take forever and says nothing about the rest of the card. Instead, I mapped it: 4,096-sector probe copies at intervals, same skip-on-error settings, noting how many sectors actually read.

| Start sector | Approx. position | Sectors read (of 4,096) |
|---|---|---|
| 0 | start | 4,096 (test copy, clean) |
| 1,000,000 | ~512 MB | 62 |
| 4,000,000 | ~2 GB | 62 |
| 8,000,000 | ~4 GB | 0 |
| 12,000,000 | ~6 GB | 38 |
| 15,740,000 | near end | 15 |

The 2,048-sector jump inflates the skipped counts, but the read counts are the story: past the first ~75 MB, the card returns almost nothing, anywhere, through two different readers. That is not localized damage to image around. That is a card whose flash or controller is done.

## Step 4: Mine the partial image

What I had was a partial image: ~75 MB of real data, pattern-filled holes after it. Opening it in DMDE, the FAT32 volume mounted and the root directory listed cleanly:

- `DCIM`, modified 2021 — but empty-looking
- `FOUND.000`, from February 2020 — hundreds of `.CHK` fragments, a few of them 4.3–4.8 MB
- `FFDB`, `.config`, `System Volume Information`, and one garbled-name entry

The directory structure lived in the readable chunk. The file contents did not: the `.CHK` cluster numbers placed their data far past 75 MB. A listing is not a recovery.

The last move was carving what was actually in the readable region. PhotoRec against the partial image, whole partition, all file types. The first run found **0 files** — and the log said why: "1 first-level signatures enabled." PhotoRec had loaded my saved configuration from the previous card's JPEG-only bruteforce pass. Saved tool settings are silent scope: check what a tool is actually looking for before trusting a zero.

With all signatures enabled, PhotoRec carved **six MP4 files**, each about 4.9 MB, all from inside the readable chunk. Uniform sizes, segmented recordings. They did not quite play — carved MP4s often lose their index data — but thumbnails on two of them were enough to identify the source: a Wyze camera I had set up at one point. That explained everything. Continuous recording overwrites the card endlessly; cheap NAND wears out; this one had already had a chkdsk episode in 2020 and finally gave up.

For the next card that shows up RAW, the decision tree I will actually use:

```mermaid
flowchart TD
    A["Card shows RAW<br/>or needs formatting"] --> B["Do not format, initialize,<br/>or run chkdsk /f"]
    B --> C["Identify: size, partition<br/>table, filesystem type"]
    C --> D["Try a sequential<br/>raw image"]
    D -->|"Completes, hashes verify"| E["Healthy flash<br/>recover deleted data<br/>from the image"]
    D -->|"Hangs or errors"| F["Error-tolerant imaging<br/>skip-on-error, pattern fill"]
    F --> G{"Good counter<br/>moving?"}
    G -->|No| H["Reseat, different reader<br/>small test copy first"]
    H --> F
    G -->|Yes| I["Probe copies across<br/>the device"]
    I -->|"Damage localized"| J["Image around the damage<br/>recover the readable regions"]
    I -->|"Dead everywhere<br/>past one region"| K["Mine the partial<br/>carve what is readable<br/>retire the card"]
```

## Should you format it and reuse it?

No. Formatting rewrites the filesystem structures in the first few megabytes — the one region of this card that still works. It does nothing for the 99% of the card that times out on reads. Best case, the format appears to succeed and the card fails again the first time a camera writes past ~75 MB, silently eating footage. A full write/read test would prove the point, but an 8 GB card costs a few dollars, and for continuous-recording duty the replacement should be a high-endurance card anyway.

## What this one taught me

The two cards were mirror images. The 1 GB card was healthy flash with deleted data: image it once, then every tool is a reversible experiment. The 8 GB card was a mostly intact filesystem on dead flash: the imaging strategy itself had to change, and most of the data was simply not there to recover.

The transferable lessons are the checks, not the tools: a growing image file is not progress until the Good counter moves; probe a failing device before committing hours to a full pass; a directory listing is not file recovery; and a zero result from a carver means check its saved configuration before believing the media is empty. Knowing which kind of failure you have — deleted data or dead hardware — decides everything downstream.
