---
title: "Your ZIP Code Is Lying About Your Internet Options"
slug: isp-search-exact-address-retention-cgnat
date: 2026-12-28
summary: ZIP-code listicles said my part of Spotsylvania County had fiber. The exact address said one wired provider, no fiber, wireless waitlisted or deprioritized. Here is the search method that got the real answer: FCC map first, Broadband Facts labels second, provider checkers last, plus the definitions, the double NAT versus CGNAT trap, and the retention script.
tags: [consumer-rights, internet]
card: 1 wired provider · 0 fiber · $50 retention target
pinned: false
---

Search by ZIP code and you get a confident list. Mine included fiber.
At my exact address in Spotsylvania County, Virginia, the fiber
vanished: one wired provider (cable), no fiber or DSL, one wireless
service waitlisted, another deprioritized, satellite priced like a car
payment. Somewhere in the ZIP, fiber exists. It just does not reach
my house, the only address I pay a bill at.

This post is the method, not the price list. Prices and phone numbers
rot, so everything is date-stamped and linked to the official page.
There are no affiliate links in this post.

**TL;DR checklist**

1. Put your exact address, unit included, into the FCC National
   Broadband Map. Note every provider, technology, and speed.
2. Cross-check your state broadband map. In Virginia that is
   Commonwealth Connection and the state BEAD address check.
3. Confirm each candidate on the provider's own checker at the same
   exact address. Orderable beats advertised.
4. Compare Broadband Facts labels, not ads: total price, what it
   becomes, fees, equipment, data terms, typical down and up, latency.
5. Check upload and latency before download. They are where plans
   actually differ.
6. Cellular or satellite? Check for CGNAT before counting on port
   forwarding or remote access to your own gear.
7. Call retention with one real alternative and a walk-away number.
   Confirm the new total out loud before hanging up.
8. Date-stamp what you found. Re-check before you cancel anything.

## Start at the exact address, not the ZIP

The [FCC National Broadband Map](https://broadbandmap.fcc.gov/about)
is the one public record of who claims to serve each location. Enter
the street address, pick the matching location, and stay on the fixed
broadband view for home service. Each row is a provider, a technology
(cable, fiber, DSL, fixed wireless, satellite), and the maximum
advertised download and upload it reports there. The FCC's own
[how-to guide](https://help.bdc.fcc.gov/hc/en-us/articles/10467446103579-How-to-Use-the-FCC-s-National-Broadband-Map)
walks through the search.

Two limits matter. The data is provider-reported, filed twice a year,
so it can lag and it can be wrong. And maximum advertised is a
ceiling, not a typical speed or a price. Treat the map as claims to
verify. When a claim is wrong, the same screen takes an availability
challenge with your evidence attached. It will not connect your house
tomorrow, but it is how the record, and the public money that follows
it, gets fixed.

Virginia adds state layers: the
[DHCD broadband page](https://www.dhcd.virginia.gov/broadband),
[Commonwealth Connection](https://commonwealth-connection.com/) as the
state availability map, and the
[BEAD address check](https://deployment.bead.dhcd.virginia.gov/progress-hub/check-address)
for deployment status and timeline, the useful one if today's answer
is "nothing good" and you want to know if funded construction is
coming.

Last, confirm on each provider's own checker with the same exact
address: [Xfinity](https://www.xfinity.com/learn/internet-service),
[Verizon](https://www.verizon.com/home/internet/),
[T-Mobile Home Internet](https://www.t-mobile.com/home-internet),
[AT&T](https://www.att.com/internet/),
[Spectrum](https://www.spectrum.com/internet), and
[Starlink](https://www.starlink.com/). A provider that really serves
you shows plans you can order, with prices. A waitlist, a notify-me
form, or a ZIP-level "available in your area" is not service. Screenshot
the result with the date. You will want it on the retention call.

## Read the Broadband Facts label, not the ad

Every standalone home internet plan has a standard label, modeled on a
nutrition label. The FCC
[label glossary](https://www.fcc.gov/broadbandlabels-glossary) defines
every line. Read it top to bottom as price, then fees, then
performance, then policy:

- **Monthly price** is before extra fees and taxes, and before
  discounts like autopay. Your cart can be lower or higher.
- **Introductory rate** says how long the cheap price lasts and what
  it becomes. The month-after price is the real price.
- **Provider monthly fees** itemize equipment rental and similar
  recurring charges. A "free gateway" and a $15 rental are a $180 a
  year difference hiding under identical headline prices.
- **Data included** states the cap, if any, and what happens past it:
  overage charges, or a slowdown.
- **Typical download, typical upload, typical latency** are the
  performance numbers to compare. Typical is not advertised, and
  neither one is a promise for your Wi-Fi.

If a checkout flow will not show you the label for your exact address,
that is information too. Ask for it on the call, by name.

## Definitions that change the decision

| Term | Plain meaning | Why it matters |
|---|---|---|
| Download (down) | Data arriving to you, in Mbps | Streaming, downloads, page loads. Most households need less than they are sold. |
| Upload (up) | Data leaving you, in Mbps | Video calls, cloud backup, remote access to home gear. Cable tiers often cap this hard. |
| Latency (ping) | Round-trip delay, in ms. Lower is better | Gaming, calls, remote desktop. Geostationary satellite loses here no matter the speed. |
| Jitter | How much latency wobbles | Choppy calls on a connection that tests "fast". |
| Packet loss | Share of data that never arrives | Freezes and retries that no speed tier fixes. |
| Mbps vs MB/s | Megabits vs megabytes, 8 to 1 | 500 Mbps is about 62 MB/s before overhead. Download managers speak MB/s. |
| Advertised vs typical | Marketing maximum vs label typical | Compare labels across providers, never ads. |
| Data cap vs deprioritization | Hard limit or overage vs slowed when the network is busy | Fixed wireless is usually the second. "Unlimited" can still mean slow at 7 p.m. |
| Promo vs regular rate | Intro price and what it becomes | Budget on the regular rate. Treat the promo as a coupon with an expiry date. |
| CGNAT | Provider shares one public IPv4 across many homes | No inbound port forwarding. Details below. |
| Double NAT | Two routers in your home translating in a row | Annoying, but yours to fix with bridge mode or passthrough. |

## Technology trade-offs, in upload and latency order

Download speed is the number on the billboard. Upload and latency are
where these technologies actually separate:

| Technology | Typical shape | Watch out for |
|---|---|---|
| Fiber | Symmetric or near it, low latency | Availability is street by street. "Fiber in your ZIP" means nothing. |
| Cable | Fast down, much slower up unless upgraded, low latency | Upload is the tier gate. The cheapest tier with the upload you need is usually the sweet spot. |
| DSL | Slow both ways, distance-sensitive | Often listed long after it stopped being competitive. Check the label, not the listing. |
| 5G fixed wireless | Decent down, modest up, mid latency, deprioritized when busy | CGNAT, gateway placement, and evening congestion. Great backup, careful primary. |
| LEO satellite (Starlink) | Usable down and up, latency in the tens of ms | CGNAT on residential plans, dish placement, price. A real option where nothing wired exists. |
| GEO satellite (Viasat, HughesNet) | Latency in the hundreds of ms by physics | Last resort. Calls and gaming suffer regardless of headline speed. |

## Double NAT versus CGNAT: the cellular and satellite trap

These two get blurred in most guides, and the difference decides
whether you can fix the problem.

**Double NAT is in your house.** The provider gateway is routing, and
your own router behind it is routing again. Your router's WAN address
is private: 192.168.x.x, 10.x.x.x, or 172.16.x.x through 172.31.x.x.
Fix it yourself: bridge mode or IP passthrough on the gateway, or
remove one router. An OpenWrt router behind a provider gateway is
exactly this setup, and it is fine once only one box is translating.

**CGNAT is in the provider's network.** Carrier-grade NAT shares one
public IPv4 address across many customers, so your home never gets an
address of its own. It is standard on T-Mobile Home Internet, AT&T
Internet Air, and Starlink residential service, and common on Verizon
5G Home lines, so check rather than assume. Starlink documents its
default plainly: CGNAT from the 100.64.0.0/10 range, all inbound ports
blocked, with an optional public IP on its Priority-tier plans
([Starlink IP address help](https://starlink.com/pg/support/article/ac09301b-cef6-a125-c251-856196a77f92)).
Cable and fiber usually give you a public IPv4, where port problems
are more likely double NAT.

The two-minute check: look at your router's WAN or internet address,
then compare it with the public IP a website reports for you. WAN in
100.64.0.0 through 100.127.255.255 means CGNAT, full stop. WAN private
and different from the public IP means something upstream is
translating. A match means you have a normal public address.

What breaks behind CGNAT: inbound port forwarding, strict game NAT,
direct remote access to a home media server, cameras or self-hosted
services reached by IPv4. Outbound everything still works, which is
why most people never notice. Real fixes, in order: a public IP option
from the provider where one exists (ask about business plans on 5G),
native IPv6 where inbound is actually allowed, or an outbound tunnel
such as Tailscale or Cloudflare Tunnel, which needs no inbound port at
all. No router setting at home switches CGNAT off.

## The worked example, anonymized

My address, checked 2026-12-28 against the FCC map and the provider
checkers. Prices are a dated snapshot, not a quote for your house:

| Option | Price/mo | Typical down/up | Latency | Terms |
|---|---|---|---|---|
| Xfinity 500 Mbps | $50, 5-year lock | 586 / 117 Mbps | 14 ms | Unlimited, no contract, gateway included |
| Xfinity 300 Mbps | $45, 5-year lock | 352 / 117 Mbps | 15 ms | Unlimited, no contract, gateway included |
| Xfinity 1 Gig | $60, 5-year lock | 1,172 / 117 Mbps | 14 ms | Unlimited, no contract |
| Xfinity 2 Gig | $85, 5-year lock | 2,336 / 293 Mbps | 15 ms | Unlimited, no contract |
| AT&T Internet Air | $55 with autopay | 89-346 / 8-30 Mbps | 40-69 ms | Unlimited, deprioritized, CGNAT |
| Starlink Residential Max | $156 | 170-320 / 20-40 Mbps | 30-40 ms | Unlimited, CGNAT |
| Verizon Fios / 5G Home | not available | none | none | Notify-me only |
| T-Mobile Home Internet | waitlist only | none | none | Not orderable here |

Three lessons generalize. First, the upload gate: three cable tiers
share the same 117 Mbps typical upload, so the 500 Mbps tier at $50 is
the sweet spot and 2 Gig only earns its $85 if upload above that
matters to you. Second, the map can be wrong in both directions: the
FCC map showed placeholder-grade speeds for two wireless providers
whose own checkers gave the real answer, one orderable and one
waitlisted. Third, the caveat that sets up the next section: those
cable prices are new-customer offers, and there is already an account
at this address. They are a negotiation target, not a plan-change
price. Existing-customer pricing hides behind sign-in, which is
exactly why the call exists.

For outage backup here, Internet Air ranked first on price, Starlink
a distant second, GEO satellite not at all.

## The retention call

Prep before dialing: your current tier, the total monthly bill
including fees and equipment, when any promo ends, contract or
early-termination status, and one real alternative with its label
price from your exact-address check. Decide your walk-away number in
advance. Then say, in your own words:

> I am calling about my internet bill. I am paying $X total for
> [tier]. [The alternative] at my address is $Y for [tier] with
> [terms]. I would rather stay, but not at a higher price for the
> same service. What can you do to match or beat that?

Then stop talking and let them search. If the first offer is weak:
"That still leaves a gap of $Z a month, about twelve times that a
year. Is there a loyalty or retention offer, a price lock, an
equipment credit, or a lower tier with the same upload? I do not need
more download." Counter-asks if the price will not move: waive the
equipment rental, a one-time bill credit, remove add-ons you do not
use, the autopay and paperless discount, a longer price guarantee.

Keep it clean: only cite offers you could actually take, never invent
a price or a move, and only set a cancellation date you would honor.
A winback offer after scheduling one is a bonus, not the plan.

Before hanging up, confirm out loud: the new total including taxes
and fees, what the price becomes and when, contract or no contract,
any equipment change, a confirmation number, and a confirmation email.
Then check the next bill against all of it. The confirmation number
is the difference between an offer and a rumor.

## Who to call, checked 2026-12-28

Third-party "cancel number" sites disagree with each other, so every
number sits beside the provider's own page. Re-check before dialing.

| Provider | Number | Official page and route note |
|---|---|---|
| Xfinity | 1-800-934-6489 | [xfinity.com/cancel](https://www.xfinity.com/cancel) books a callback; say "cancel service" for retention |
| Spectrum | 1-833-267-6094 | [spectrum.net/contact-us](https://www.spectrum.net/contact-us); ask for retention |
| AT&T Fiber / Internet Air | 800.288.2020 | [AT&T cancel page](https://www.att.com/support/article/my-account/KM1009500/) lists this number for both |
| Verizon Fios / 5G Home | 1-800-837-4966 | [Verizon contact](https://www.verizon.com/support/contact-us/); disconnect also starts in My Verizon |
| T-Mobile Home Internet | 1-844-275-9310 support, 1-800-937-8997 customer service | [T-Mobile Home Internet contact](https://www.t-mobile.com/support/home-internet/contact-us); home internet is handled separately from phone lines |
| Starlink | 888-467-8275 (888-GO-STARLINK) | [Starlink support](https://starlink.com/support); a ticket from your account keeps a written record |

## Testing what you actually get

Test wired, one device, more than once, again at peak evening hours.
A Wi-Fi test measures your Wi-Fi.
[Cloudflare's test](https://speed.cloudflare.com/) adds jitter and
packet loss, [Ookla](https://www.speedtest.net/) is the familiar
baseline, and [Measurement Lab](https://www.measurementlab.net/tests/ndt/)
is the open-data option. Believe the pattern across repeats, not the
best run, and compare with the label before calling anyone.

## Update log

- 2026-12-28: Published. The retention call described above is
  pending as of this date. When it happens, this section gets the
  outcome: the date, the offer made, the new total including fees,
  when the price changes, and whether the confirmation matched the
  next bill. Prices and phone numbers above are the 2026-12-28
  snapshot and will be corrected here, not silently edited, if they
  move.

## Sources, checked 2026-12-28

- [FCC National Broadband Map](https://broadbandmap.fcc.gov/about) and
  its [how-to guide](https://help.bdc.fcc.gov/hc/en-us/articles/10467446103579-How-to-Use-the-FCC-s-National-Broadband-Map)
- [FCC broadband label glossary](https://www.fcc.gov/broadbandlabels-glossary)
- [Virginia DHCD broadband](https://www.dhcd.virginia.gov/broadband),
  [Commonwealth Connection](https://commonwealth-connection.com/),
  [Virginia BEAD address check](https://deployment.bead.dhcd.virginia.gov/progress-hub/check-address)
- Provider checkers and contact pages linked in the tables above
- [Starlink IP address help](https://starlink.com/pg/support/article/ac09301b-cef6-a125-c251-856196a77f92)
  for the CGNAT default and public IP option
- Worked-example figures: my own exact-address checks on 2026-12-28,
  anonymized to county level
