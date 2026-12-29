---
title: "My Modem Knew More Than Xfinity's Outage Map"
slug: xfinity-outage-map-black-box
date: 2026-12-29
summary: Power came back and internet did not, for more than a day. Xfinity's outage map gave three ETAs, no start time, no last-updated stamp, and the wrong year twice. My modem log named the failure mode. Here is the timeline, the log decode, and the local black box recorder I am building so the next outage comes with proof.
tags: [consumer-rights, internet]
card: 3 ETAs · 0 explanations · 1 wrong year
pinned: false
---

My internet went down with the power on the night of December 27 to 28,
2026, in Spotsylvania County, Virginia. Power came back. Internet did
not. It returned on the morning of December 29, at about 10:08 a.m.
Eastern, more than a day after I first found it down.

In between, I had two sources of information. One was [Xfinity's outage map](https://www.xfinity.com/support/statusmap). The other was my own cable modem's event log. The modem was more
useful, and it was not close.

This is the companion to my [ISP search guide](/blog/isp-search-exact-address-retention-cgnat/). That post was about
choosing a provider when you have almost no choice: at my address,
cable is the only wired option. This one is about what happens after
you have chosen, or had the choice made for you, and the service goes
down. What does the provider actually tell you, and what can you prove
yourself?

## The timeline Xfinity gave me

| When (Eastern) | What the outage map said |
|---|---|
| Dec 29, 1:55 a.m. | Channel(s), Internet, and Voice outage detected, due to severe weather. Expected restoration approximately Dec 29 at 2:15 a.m. The year shown was 2027. |
| Dec 29, 2:54 a.m. | Same outage, same wording, no ETA. Restoration was now "as soon as possible". |
| Later that morning | A third ETA: Dec 29 at 10:35 a.m. The year shown was still 2027. |
| Dec 29, about 10:08 a.m. | Service actually returned. |

Credit where due: the final ETA was close. The map was
address-specific, it named the services affected, and it gave a cause
category. That is more than nothing.

But look at what is missing. There is no incident start time, so there
is no duration, and duration is what a credit request turns on. There
is no last-updated timestamp, so a page refreshed a minute ago and a
page stale for six hours look identical. There is no ETA history and
no reason for the changes: 2:15 a.m., then no ETA at all, then
10:35 a.m. Each version simply replaced the last, as if the earlier
ones had never been shown.

The status text never advanced either. "Once the area is declared
safe, our teams will assess the network and begin work to restore
your services" is a reasonable sentence on hour one. It is the same
sentence whether nobody has looked at the problem yet or a crew is
already splicing fiber. Assessment, dispatch, and repair are different
stages with different waits, and the page does not distinguish them.

"Severe weather" is a category, not a cause. Power lost to a node, a
cut line, a flooded amplifier, and a failed piece of plant equipment
all fit under it, and they do not get fixed on the same schedule. The
map legend counts affected members in buckets, but the banner for my
address never said which bucket I was in. There was no next-update
time, so the only strategy the page offers is to keep refreshing it.

And the year was wrong. Both ETAs that carried a date said 2027. That
is a small bug, but small bugs on a status page do outsized damage:
if the page cannot get the year right, why trust the hour?

## What my modem said

On December 28, while the outage map was still a black box, my
NETGEAR CM2000 event log was specific:

- SYNC failures: the modem could not acquire QAM/QPSK timing from the
  network. In plain terms, it could hear no usable downstream signal
  to lock onto.
- FEC failures: forward error correction could not recover the data,
  which fits a signal that is absent or badly degraded, not a router
  having a bad day.
- CMTS-MAC all zeros: the modem never got far enough to identify the
  cable modem termination system it was supposed to talk to.
- Earlier T3 and T4 timeouts: ranging requests to the network went
  unanswered, then the modem gave up and restarted its connection
  attempts. UCD invalid entries pointed the same way.

None of that proves which piece of outside plant failed. A modem log
cannot split a problem in my house coax from a problem on Comcast's
side of the tap. One test can: connect the modem directly at the
service entry point, bypassing splitters and in-house wiring. If it
still cannot sync there, the fault is outside, and you can say so to
support with timestamps instead of "it is down, I restarted it".

That is the practical value. Before you call, you can rule out your
router, your Wi-Fi, and your firmware. Cable modem firmware is pushed
by the ISP, not updated by you, so "update your modem" is never the
fix a customer can apply. My firmware already matched the version
Comcast deploys for this model. The log said the signal was not
there. The outage map eventually agreed, in its own vague way, by
listing my address in an outage.

## The black box problem

An outage page has one job: reduce uncertainty. Mine reduced it to a
single number, then changed the number twice without explanation.

A status page that respected its readers would show five things it
already knows internally: when the incident started, when the page
was last updated, what stage the work is in, why the ETA moved, and
when the next update will come. None of that requires revealing
anything sensitive. It requires treating the ETA as a claim with a
history, not a slot machine.

Until then, the honest summary of the official channel is: something
is wrong, weather is involved, check back later. Everything else, I
learned from equipment I own.

## Build your own black box

So the follow-up project is a small local recorder, the kind of black
box the outage map is not. The design is deliberately boring:

1. Every minute, check five things in order: the router is up, the
   modem answers on its local address, the WAN gateway pings, a
   public DNS query resolves, and one HTTPS fetch succeeds. That
   order separates Wi-Fi failure, modem failure, plant failure, and
   DNS failure, which feel identical from a couch.
2. Log state transitions with timestamps, plus an hourly heartbeat so
   silence itself is data. CSV or SQLite, small enough to keep for
   years.
3. On restoration, report the outage length. That number is what a
   credit request needs, and it is the number the outage map never
   gave me.

Two limits, stated plainly. First, with no backup connection, alerts
cannot leave the house during an outage. The log is for proof,
credits, and patterns over time, not live notification. Live alerting
needs cellular failover, which is a buying decision, not a script.
Second, scraping the modem's own log is fragile: the interface can
require authentication and can change when the ISP pushes firmware.
Manual log snapshots during an outage are the honest version one.

I am not building a public status page, and I am not scraping
Xfinity's map with other people's addresses. A community version
would need opt-in reporting, coarse geography, and moderation. That
is a different project with different responsibilities.

## What to do during your next outage

1. Check the outage map for your address and screenshot it with the
   time visible. Screenshot every ETA change. The history is the
   evidence.
2. Read your modem log before restarting anything. SYNC and FEC
   failures with no CMTS identified point outside your house.
3. Restart once, cleanly. Repeated restarts erase the log context you
   want to keep.
4. If you can, test the modem at the service entry point. That one
   result ends the "have you tried your router" script.
5. Note when service returns, as exactly as you can. Then check
   credit eligibility through your signed-in provider account, with
   your screenshots and timestamps in hand. Whether a credit is owed
   is the provider's call under its terms. Whether you can prove the
   duration is yours.

## Update log

- 2026-12-29: Published. Restoration time is approximate, based on
  when I found service back that morning. Credit request outcome and
  the black box recorder build will land here as dated updates, not
  silent edits.
