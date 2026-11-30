---
title: No Master List for SMS Spam: How Shortcodes Actually Work
slug: no-master-list-for-sms-spam-how-shortcodes-actually-work
date: 2026-11-30
summary: There is no central list to check your number against, and no site that can tell you every marketing list you are on. A shortcode is leased to one brand, each program keeps its own subscriber list, and getting off means opting out per code. How to identify a code, stop it, and keep your number off new lists.
tags: [sms, privacy, security]
pinned: false
---

A text arrives from a five-digit number. DICK'S, 20% off, reply STOP to opt out. You never remember signing up for it — or you did, once, at a checkout three years ago — and now you want to know: am I still on their list? Is there somewhere I can check, and get myself off *all* of them at once?

Short answer: no. There is no master list, no central lookup for your number, and no site that can query every brand on your behalf. Each brand keeps its own subscriber list, and each shortcode program is opted out of separately. The good news is the system for identifying and stopping a code is simple, once you know it exists.

This is practitioner advice, not legal advice. The code numbers and help pages below are the ones I checked on November 30, 2026. Brands change codes and aggregators, so verify a code on the brand's own help page before you trust it.

## TL;DR

- **No master list:** there is no public database of who is subscribed to what. A lookup can tell you who leases a code, not whether your number is on that program's list.
- **Identify it:** reply **HELP** to the code. CTIA requires a shortcode program to answer with the program name and contact details.
- **Stop it:** reply **STOP** to that exact code, screenshot the confirmation, and turn SMS off in that brand's account settings too. One brand can use several codes, so STOP each one.
- **Do Not Call won't fix this:** donotcall.gov is for telemarketing calls. It does not override consent you already gave, and it does not stop scammers.
- **Scams are different:** never reply STOP to a text asking you to click, pay, or confirm account details. Forward it to **7726** (SPAM) and block it.

## What a shortcode actually is

A US shortcode is a five- or six-digit number leased for high-volume texting — order alerts, login codes, fraud warnings, promotions. In the US they are administered by CTIA through the US Short Code Registry at [usshortcodes.com](https://usshortcodes.com), operated by iconectiv. Every active code has a registered lessee, and a legitimate code maps to a single leasing organization.

That registry is the authoritative source for whether a code is leased. Its public lookup is limited, though: it is built to let organizations check whether a code is available to lease, not to serve as a public directory of every code's owner or campaign. Some guides say it only answers "taken" or "available"; the registry moved to a new platform on January 1, 2026, and other guides say an unavailable code now shows the current registrant. Either way, do not expect it to tell you whether *your* number is subscribed. That list lives with the brand or its messaging aggregator, and it is not public — which, for once, is the privacy-protecting outcome.

The other way codes are tracked is community directories — sites that list codes other people have reported, sometimes checked against the owner's own documentation. They are useful as a second opinion and unreliable as a sole source: entries go stale when a code is re-leased, and an unverified entry can mislead you into trusting a scam or stopping the wrong program.

## Identify the code first

Work down the list until one answers yes:

| Check | What it tells you |
|---|---|
| Reply **HELP** to the code | Program name and contact details — required by CTIA's Short Code Monitoring Handbook, Sec. 3.4 |
| The brand's own help / SMS terms page | Whether the brand claims that code, and the exact STOP keyword |
| [usshortcodes.com](https://usshortcodes.com) | Whether the code is currently leased |
| Search `"34257" + "Dick's"` or `"34257 scam"` | Reports from other recipients, and whether the code is being impersonated |

HELP is the most reliable of the four, because it comes from the program itself. It also has a cost: replying confirms your number is active to whoever runs that program. For a code you can already identify from the brand's own site, skip HELP and go straight to STOP.

## Get off the list

There is no "unsubscribe from all SMS marketing" button, because there is no all. Do this per code:

1. **Reply STOP to that exact shortcode.** You should get a confirmation text. Screenshot it.
2. **Turn SMS off in the brand's account too.** A checkout opt-in and a loyalty-program opt-in can be separate lists. Check notification / communication preferences in the account, and uncheck SMS at checkout next time.
3. **Wait, then escalate if it continues.** Dick's own help page says a stop request can take up to 10 days to process. If texts keep coming after that, contact customer service with your number and ask to be removed — and keep the STOP screenshot.
4. **Block the code in your phone after STOP**, so a re-add does not buzz you again.

One brand, several codes, is the trap. DICK'S Sporting Goods lists **34257** for its text alerts, and Golf Galaxy — same company — lists **453499**. Dick's marketing also arrives via Attentive on codes like **41389**, with links to `dsg.attn.tv`. STOP to 34257 does not necessarily stop 41389, because they are different programs. Your Messages app is the audit list: go through every five- or six-digit sender, HELP the ones you cannot identify, and STOP each marketing one separately.

| Code | Program | STOP |
|---|---|---|
| 34257 | DICK'S Sporting Goods text alerts | Text STOP to 34257 |
| 453499 | Golf Galaxy text alerts | Text STOP to 453499 |
| 41389 | DICK'S marketing via Attentive (seen in the wild) | Text STOP to 41389 |
| 7726 | Report spam — not a sender | Forward a spam text to 7726 |

## What Do Not Call does and doesn't do

Register at [donotcall.gov](https://www.donotcall.gov). It is free, permanent, and worth doing. It tells legitimate telemarketers not to call you.

It was built for sales calls. It does not block texts by itself, it does not stop scammers who already ignore the law, and it does not override consent you already gave a brand — if you opted into Dick's texts at checkout, being on Do Not Call does not cancel that opt-in. STOP does.

The same federal law that governs many of those calls, the Telephone Consumer Protection Act (TCPA), is also the law behind marketing texts: they generally require prior express consent, and a STOP reply must be honoured. If a legitimate program keeps texting after a STOP and a reasonable processing window, report it to the FCC and the FTC at [reportfraud.ftc.gov](https://reportfraud.ftc.gov).

## Scams: don't reply, report

STOP is for legitimate marketing programs you can identify. It is the wrong move for a smishing text — a fake bank alert, a fake delivery notice, a message asking you to click a link, pay, or confirm account details. Replying tells the scammer your number is live.

For those: forward the message to **7726**, report it at ReportFraud.ftc.gov, block the sender, and delete it. Do not click the link to "unsubscribe" — that link is part of the scam.

## Where your number came from

Most marketing lists start with something you did once: a checkout opt-in, a loyalty signup, a contest or warranty card, "text me order updates." Some start with a data broker, which compiled your number from public records, app permissions, and online signups and sold it on.

You cannot delete yourself from every broker in one place either, but the big ones are worth doing first, and each opt-out is free:

| Site | Opt-out |
|---|---|
| Whitepages | whitepages.com/suppression-requests |
| Spokeo | spokeo.com/optout |
| BeenVerified | beenverified.com/faq/opt-out |
| Intelius | intelius.com/optout |
| PeopleFinder | peoplefinder.com/optout |

Expect 24–48 hours to a few days per site, and expect listings to reappear in three to six months as brokers re-import public records. It is maintenance, not a one-time fix. The habit that matters more going forward is giving retail signups a secondary number — a Google Voice number works — instead of your real one.

## What I would build next

The gap this post leaves open is the directory itself: the official registry does not publish a clean public owner list, and the community lists are unverified. A useful version would be a curated, verified directory — one entry per code, with a source link to the brand's own help page, and no phone numbers collected ever. No "check if my number is on a list" lookup, because that cannot exist without brands sharing subscriber lists, and asking users for their numbers to run it would be a privacy trap of its own.

I am scoping that as a separate repo. If it happens, this post will link to it.

## The short version

No master list exists, and no site can check it for you. Reply HELP to identify a code, STOP to that exact code to leave it, turn SMS off in the brand's account, and forward scams to 7726 instead of replying. Do Not Call is worth registering for, but it is not a text blocker. And the next time a checkout asks for your number, ask yourself whether the order updates are worth another list.

*Codes and help pages checked November 30, 2026. Brands change codes and aggregators; verify a code on the brand's own help page before you trust it.*
