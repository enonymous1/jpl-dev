---
title: Recovering Photos from a 1 GB Motorola-Era microSD Card
slug: recovering-photos-1gb-microsd-card
date: 2026-12-08
summary: A roughly 1 GB FAT16 microSD card from an old Motorola phone still mounted, but the visible files were only part of the story. FTK Imager, PhotoRec, TestDisk, SHA256 deduplication, and a PhotoRec bruteforce pass recovered 70 complete deleted photos, reconstructed 21 more, and left 23 broken — and showed why recovery counts mean little until you hash and verify what you found.
tags: [data-recovery, microsd, photorec, testdisk, ftk-imager, forensics]
pinned: false
---

I plugged in a microSD card through a USB-C adapter and Windows mounted it without complaint. That is usually where a recovery story ends — copy the files off and move on. This one got more interesting the closer I looked.

The card was roughly 1 GB, FAT16, with root folders named `my_music`, `my_pix`, `my_flix`, and `my_sounds` dated 2007, plus a `motorola` folder from 2009. It was an old Motorola phone card. Newer metadata folders from macOS, Android, and Windows showed it had been plugged into several machines since, but the media layer underneath was from roughly 2007–2011.

The visible files were only part of what was on it. This is the recovery I ran, what each tool actually contributed, and why the most useful step was not a recovery tool at all — it was hashing everything and comparing the outputs against each other.

## TL;DR

- **Image first.** I made a raw image of the physical card with FTK Imager before recovering anything. The image verified against its MD5/SHA1 hashes with no bad blocks, and every later step worked from the image, not the card.
- **The visible export was not the whole card.** FTK exported 447 files, but the export total did not match the space Windows said was allocated — a sign that deleted entries and stale directory sizes were in the mix, and that exported did not automatically mean intact.
- **Carving found the deleted layer.** A PhotoRec free-space scan produced 336 JPGs. After hash deduplication against the FTK export, 232 were not exact duplicates of anything visible: 70 complete full-size photos, 44 broken ones, and 118 thumbnails.
- **TestDisk gave context, not intact photos.** Its FAT undelete view listed 318 JPG directory entries in `my_pix` dated 2008–2011, but the only 12 JPG copies that were new versus both other tools were undecodable.
- **Bruteforce earned its keep.** A second PhotoRec pass with bruteforce enabled reconstructed 21 of the 44 broken photos into complete files and partially improved one more, leaving 23 broken.
- **I stopped there.** DMDE's FAT scan was the next option. The marginal return did not justify learning another tool that night, and the image is preserved if I ever change my mind.

The whole job, in order:

```mermaid
flowchart TD
    A["1 GB microSD card<br/>FAT16, Motorola-era"] --> B["FTK Imager raw image<br/>hash-verified, no bad blocks"]
    B --> C["FTK export<br/>447 visible files"]
    B --> D["PhotoRec free-space carve<br/>336 JPGs"]
    B --> E["TestDisk FAT undelete<br/>318 JPG entries, 2008-2011"]
    C --> F["SHA256 comparison<br/>what is actually new?"]
    D --> F
    E --> F
    F --> G["70 complete deleted photos<br/>44 broken, 118 thumbnails"]
    G --> H["PhotoRec bruteforce<br/>21 reconstructed complete"]
    H --> I["23 broken photos remain<br/>image preserved for later"]
```

## Step 1: Identify the card, then image it

Before touching anything, I checked what Windows thought the device was: a USB card reader, MBR partition style, one FAT partition spanning essentially the whole roughly 1 GB card. That ruled out the common trap where the drive letter you see is a small boot or system partition on a much larger card.

Then, instead of copying files off the live card, I imaged the physical disk with FTK Imager:

- Format: raw (dd), one continuous file, no fragmentation of the image itself
- Source: the physical disk, not just the mounted drive letter
- Verification: computed MD5 and SHA1 matched the acquisition hashes, sector count matched the card size exactly, and there were **no bad blocks**

That last part matters. A clean read means the card itself was healthy; whatever was missing had been deleted, not lost to failing flash. And with a verified image on disk, every experiment after that point was free — if a tool made a mess, I still had the original bytes.

The rule I followed for the rest of the job: no formatting, no initializing, no `chkdsk /f`, no repair functions on the original card. Work from the image.

> **The one rule that makes everything else safe:** recover from the image, never from the card. Once the image verifies, every tool becomes a reversible experiment — and stopping early stops being a loss.

## Step 2: Export what the filesystem still knows

From the image, FTK Imager exported the root filesystem: **447 files, about 273 MiB**.

| Type | Count | Notes |
|---|---:|---|
| JPG | 232 | The photo library, or what remained of it |
| `.tn` | 168 | Almost certainly phone-generated thumbnails |
| MP3 | 20 | Music |
| M4A | 18 | More audio |
| Everything else | 9 | A WMA, a database, a few small system files |

No obvious video files, despite the `my_flix` folder. The one deleted entry FTK flagged was a 0-byte temporary file from 2026 — harmless, and not deleted media.

One number did not add up, though. Windows had reported only about 186 MiB allocated on the volume, yet the export totaled about 273 MiB. That gap means the export included deleted directory entries and/or stale file sizes from the FAT directory — entries pointing at space the filesystem considered free. So "exported" did not mean "intact," and I could not trust the visible set as a clean baseline without checking it.

That discrepancy turned out to be the theme of the whole recovery: every tool's headline count needed verification before it meant anything.

## Step 3: Carve the free space with PhotoRec

PhotoRec ignores the filesystem and scans raw bytes for known file signatures. I ran it against the image, restricted to the FAT partition's **free (unallocated) space**, keeping corrupted files, with paranoid mode on and bruteforce off for the first pass.

It reported 220 files saved. The output folder actually contained **339 files**: 336 JPGs, two tiny `.gz` false positives, and PhotoRec's own report. No deleted audio or video was carved — the deleted layer was photos and thumbnails.

336 JPGs sounds like a lot. It is also meaningless until you ask how many of them you already had.

## Step 4: Hash everything, then compare

This was the step that turned tool output into knowledge. I hashed every carved file with SHA256 in PowerShell and compared the hashes against every file in the FTK export. For each carved JPG I also checked the JPEG start/end markers (`FF D8` … `FF D9`) and whether Windows could decode its dimensions.

PhotoRec's filename prefixes already hint at quality — `f*` for recovered files, `b*` for broken ones, `t*` for thumbnails — but the hash comparison is what made the result precise:

| Carved JPGs | Count |
|---|---:|
| Exact duplicates of FTK-exported files | 104 |
| Not exact duplicates of anything exported | 232 |
| — Complete full-size photos (valid markers, mostly 2048×1536) | 70 |
| — Broken/truncated full-size photos | 44 |
| — Thumbnails (mostly 320×240) | 118 |

So the free space held **70 complete photos that were not in the visible filesystem at all**, plus 44 damaged ones. That is the actual recovery result; "336 JPGs" was marketing.

Two caveats I kept in mind. First, "not an exact duplicate" does not prove a photo is visually unique — a carved file can be a different, truncated version of a photo that also exists in the export. Perceptual deduplication would be needed to settle that. Second, none of the 70 complete photos carried EXIF `DateTimeOriginal`, so there were no capture dates hiding in the files themselves. If I wanted names and dates for the deleted photos, they would have to come from the filesystem's leftovers.

I copied the 232 non-duplicates into sorted folders — complete, broken, thumbnails — leaving the original carve output untouched.

## Step 5: TestDisk undelete — a catalog, not a rescue

TestDisk's FAT undelete view reads deleted directory entries directly, which is exactly where original filenames and timestamps live. I ran it against the image, selected everything, and copied it out — carefully avoiding its Write, Boot, and Repair FAT functions, which modify the source.

TestDisk copied **830 files**. That headline number dissolved under the same hash comparison:

- 642 files came from `my_pix`, including **318 JPG directory entries dated 2008–2011** — a genuinely useful catalog of what the photo library once contained.
- 140 files were macOS Spotlight index junk.
- Only **12 JPGs were new versus both FTK and PhotoRec**, and all 12 were undecodable with bad JPEG markers.
- The 70 complete carved photos mostly did not hash- or size-match TestDisk entries, so I could not reliably attach original names and dates to them.

This is expected behavior for deleted FAT files, not a TestDisk failure. Deletion clears the FAT cluster chain, so an undelete tool knows where a file started and how big it was, but not which clusters followed. For fragmented files, the copy can have the right name and size and the wrong content. TestDisk's contribution was the map — names, dates, and the shape of the original library — even though its photo copies added nothing intact.

## Step 6: PhotoRec bruteforce for the broken 44

The remaining target was the 44 broken full-size photos. PhotoRec has a bruteforce mode for exactly this: when a JPEG is fragmented, it tries combinations of fragments to reconstruct a valid file. It is CPU-intensive, so I ran a second pass with bruteforce enabled, JPEG signatures only, still limited to free space.

A side note: at one point the PhotoRec window appeared stalled on disk identification. It was not stalled. The window title started with "Select," meaning Windows console text-selection mode had paused the process — clicking or dragging inside a console window does that. Pressing Esc resumed it. Worth knowing before you kill a recovery that was never hung.

The bruteforce output contained 336 JPGs again, and the hash comparison against all three previous outputs — FTK, PhotoRec pass one, and TestDisk — showed what changed:

| Result | Count |
|---|---:|
| Exact duplicates of the first PhotoRec pass | 314 |
| New versus all three previous outputs | 22 |
| — Complete 2048×1536 photos with valid markers | 21 |
| — Still broken, but a larger partial recovery | 1 |

Broken full-size photos dropped from **44 to 23**: 22 remained exactly as broken as before, 21 were reconstructed into complete files, and one was partially improved.

The 21 reconstructed files size-matched TestDisk `my_pix` entries to within a few dozen bytes, which suggests they are clean reconstructions of named 2009–2011 photos whose FTK/TestDisk copies had bad endings or extra trailing data — better versions of known photos rather than 21 brand-new scenes. Either way, they are complete, decodable files where previously there were broken ones.

## Where I stopped, and why

The next option was DMDE, whose FAT reconstruction can sometimes find older directory fragments and file chains that other tools miss. It is a new tool to learn, with its own interface and its own quirks, aimed at 23 broken photos whose missing fragments may simply have been overwritten years ago.

I decided the recovery was done. That decision is only comfortable because of step one: the verified image still exists. Stopping is not abandoning the data — it is parking the problem with the evidence preserved. If those 23 photos ever matter enough, DMDE can run against the same image and pick up exactly where this left off.

## What I would tell someone doing this themselves

1. **Do not recover from the original card.** Image it first, verify the image hashes, then work from the image. Every tool after that becomes a safe experiment.
2. **Check what the drive letter actually is.** Confirm the mounted volume is the whole card, not a small partition on a larger one, before you conclude anything about capacity or contents.
3. **Never trust a tool's file count.** FTK said 447, PhotoRec said 220, TestDisk said 830. None of those numbers described the recovery. Hash-based comparison between outputs did.
4. **Verify files, don't just collect them.** SHA256 for identity, JPEG markers for completeness, decoded dimensions for sanity. A file that exists is not a file that opens.
5. **Use each tool for what it is good at.** FTK for imaging and the visible filesystem, PhotoRec for carving deleted data, TestDisk for deleted-entry names and dates, bruteforce for fragmented JPEGs.
6. **Expect deleted FAT copies to lie.** Right name, right size, wrong content is normal once the cluster chain is gone.
7. **Know your stopping point.** Preserve the image, and "done for now" stops being a loss.

## The final tally

```mermaid
flowchart LR
    A["336 carved JPGs"] --> B["104 exact duplicates<br/>of the visible export"]
    A --> C["232 not in the<br/>visible filesystem"]
    C --> D["70 complete<br/>full-size photos"]
    C --> E["44 broken<br/>full-size photos"]
    C --> F["118 thumbnails"]
    E --> G["21 reconstructed<br/>by bruteforce"]
    E --> H["23 still broken"]
```

| Source | What it actually contributed |
|---|---|
| FTK Imager | Verified raw image; 447-file export of the visible filesystem |
| PhotoRec (free space) | 70 complete deleted photos, 44 broken, 118 thumbnails |
| TestDisk undelete | Catalog of 318 `my_pix` JPG entries, 2008–2011; no new intact photos |
| PhotoRec bruteforce | 21 broken photos reconstructed complete, 1 partially improved |
| Remaining | 23 broken photos, preserved in the image for a future attempt |

A 1 GB card from a phone I have not owned in over a decade still had 70 complete photos hiding in its free space, and 21 more that only needed their fragments put back in order. The card read cleanly, the tools each did one job well, and the hashing is what let me tell the difference between output and recovery.
