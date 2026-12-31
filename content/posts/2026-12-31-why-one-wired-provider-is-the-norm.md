---
title: "Why One Wired Provider Is Still the Norm"
slug: why-one-wired-provider-is-the-norm
date: 2026-12-31
summary: At my Spotsylvania County address, cable is the only wired option. That is not mainly a secret exclusive franchise. It is construction math, pole rules, apartment contracts, state limits on municipal networks, and a federal rulebook that courts have narrowed since 2025. California and open-access countries show what changes the answer, and what does not.
tags: [consumer-rights, internet]
card: 18.3% cable-only · $18/ft underground · 16 states restrict muni
pinned: false
---

This is the third post in a short internet series. The first,
[Your ZIP Code Is Lying About Your Internet Options](/blog/isp-search-exact-address-retention-cgnat/),
was the method for finding what actually serves an exact address. At
mine in Spotsylvania County, Virginia, the answer was one wired
provider, cable, with no fiber. The second,
[My Modem Knew More Than Xfinity's Outage Map](/blog/xfinity-outage-map-black-box/),
was about proving an outage when you cannot switch away from it.

This post answers the prior question: why is one wired provider still
the norm at so many addresses, even after fiber, 5G home internet,
and Starlink? The short answer is not a secret exclusive city
franchise. It is mostly construction economics, plus poles,
apartment contracts, state limits on public networks, and a federal
consumer rulebook that got narrower in 2025 and 2026. There are no
affiliate links in this post, and volatile figures are date-stamped.

**TL;DR**

- Choice is improving, on paper. An analysis of FCC data through
  June 30, 2026 found cable was the only fast option at 18.3% of
  U.S. homes, down from 43.1% in 2022. Counting wired networks
  alone, 54.0% of homes had two or more high-speed providers.
- Improving is not the same as competitive at your door. A second
  wire costs about as much to build as the first: 2025 medians were
  $18.00 per foot underground and $8.00 per foot aerial, with labor
  the largest share. Splitting one street of customers two or three
  ways often does not pay that back.
- The bottlenecks stack. Pole attachment rules split across federal,
  state, municipal, and cooperative owners. About 9.9 million
  households sit under apartment or HOA bulk contracts. Sixteen
  states still substantially restrict municipal broadband.
- Federal protections narrowed. Courts set aside federal net
  neutrality rules in January 2025, the FTC click-to-cancel rule in
  July 2025, and the FCC digital discrimination rule in May 2026.
  The $30 Affordable Connectivity Program discount ended in 2024.
- Other models exist. Sweden, France, Australia, and the United
  Kingdom separate the wire from the retail seller to different
  degrees. California shows a state can protect consumers on
  conduct and billing, and still have high prices when few
  facilities-based providers overlap.

## How we got here, briefly

Cable started in the late 1940s and 1950s as Community Antenna
Television, built to pull weak broadcast signals into towns that
could not receive them well. Congress then swung between
deregulation and re-regulation for decades. Two laws still shape
the bill: the 1992 Cable Act, which created must-carry and
retransmission consent for broadcast channels, and the
Telecommunications Act of 1996, which ended most cable rate
regulation beyond the basic tier and set up the modern
classification fight over broadband.

```mermaid
timeline
    title From community antenna to one wire at the door
    1948 : Community Antenna Television begins
    1978 : Pole Attachment Act
    1984 : Cable Communications Policy Act deregulates rates
    1992 : Cable Act re-regulates and creates retransmission consent
    1996 : Telecommunications Act ends most cable rate regulation
    2024 : Affordable Connectivity Program ends June 1
    2025 : Courts set aside net neutrality and click-to-cancel rules
    2026 : Charter-Cox, Verizon-Frontier, and AT&T-Lumen deals close
```

Pay TV is shrinking and streaming is the default for many
households, so the wire now matters mainly as the internet pipe.
That pivot is why cable operators defend broadband subscribers so
hard, and why losing a video customer matters less than losing the
connection itself.

## Choice is better than it was. Read the definitions.

The FCC's 2026 Section 706 Report, released August 14, 2026 on
June 30, 2025 data, found 96.9% of Americans had access to fixed
terrestrial broadband at 100/20 Mbps (99.5% urban, 86.7% rural),
and 76.9% had at least two terrestrial providers at that speed
([FCC release](https://docs.fcc.gov/public/attachments/DOC-424190A1.txt)).
Terrestrial there includes 5G fixed wireless, not only wires.

[WiFiShark's 2026 competition report](https://wifishark.com/research/2026-broadband-competition-report/),
built from all nine FCC Broadband Data Collection releases through
June 30, 2026, counts a provider only at 100/20 Mbps or better and
merges brands by parent company. It found:

| Measure, June 30, 2026 | Share of U.S. homes |
|---|---|
| Two or more fiber, cable, or 5G providers | 68.6% |
| Cable is the only fast option | 18.3%, down from 43.1% in 2022 |
| Two or more wired providers (fiber and cable) | 54.0%, up from 34.9% in 2022 |
| Homes fiber can reach | 62.3%, up from 37.8% in 2022 |
| No fiber, cable, or 5G home internet | 5.0% |

Credit where due: that is real movement in four years, driven by
fiber builds and 5G home internet. Two caveats keep it honest.
First, FCC availability is provider-reported. It records who claims
to serve a location, not whether service installs cleanly, holds
speed at 7 p.m., or fits a budget. Second, counting satellite makes
almost every home look served, which is true for coverage and
misleading for choice, because price, latency, and capacity caps
differ. My address sits in the wired column that matters most for
this post: one wire, plus wireless and satellite alternatives with
real trade-offs, covered in the first post.

Ownership also consolidated further in 2026, which cuts the other
way:

| Deal | Closed | What changed |
|---|---|---|
| Verizon and Frontier | January 20, 2026 | About $20 billion enterprise value; Frontier fiber joined Verizon |
| AT&T and Lumen consumer fiber | February 2, 2026 | $5.75 billion cash for Quantum Fiber markets in 11 states, over 4 million locations ([AT&T](https://about.att.com/story/2026/att-lumen-deal-close.html)) |
| Charter and Cox | August 20, 2026 | $34.5 billion enterprise value; Spectrum brand across Cox markets, parent to take the Cox Communications name within a year ([Broadband Breakfast](https://broadbandbreakfast.com/charter-closes-cox-acquisition/)) |

Before that merger, Charter reported 29.6 million internet
customers at March 31, 2026
([Charter](https://corporate.charter.com/newsroom/charter-announces-first-quarter-2026-results)),
and Comcast reported about 28.7 million U.S. residential broadband
customers in the same quarter. The combined Charter and Cox
company reported more than 35 million broadband subscribers at
closing. Fewer, larger owners of the same local wires is the
pattern: competition arrives by overbuilding a street, then the
overbuilders merge.

## Three layers, one bill

It helps to separate what a monthly statement bundles together.

```mermaid
flowchart TD
    A["Layer 1: The wire in the street<br/>Cable coax, fiber, or phone copper<br/>Usually one private owner per street"]
    B["Layer 2: The poles and rights-of-way<br/>Electric utilities, cities, cooperatives<br/>Rent, make-ready work, permits"]
    C["Layer 3: Content and retail service<br/>Channels, streaming, support, billing<br/>Where brands compete, if they can get in"]
    A --> B
    C --> A
```

The last-mile wire is overwhelmingly private. Cable networks are
hybrid fiber-coaxial: fiber to a neighborhood node, coax the last
stretch into the house. Fiber networks run glass all the way.
Either way, in the U.S. model the company that owns the wire
usually holds exclusive retail rights over it. A rival must dig or
string a duplicate wire, or come in by wireless or satellite.

Poles are usually owned by someone else: an investor-owned
electric utility, a municipal power utility, or a rural electric
cooperative. Content is a third business again, owned by media
companies and broadcasters, and sometimes by the cable company
itself, as with Comcast and NBCUniversal. Retransmission consent
lets local broadcasters charge cable operators to carry their
signal, which is why channel blackouts and programming-fee fights
land on TV bills. For internet-only households, the fight that
matters is layers 1 and 2.

## Why one wire wins

```mermaid
flowchart TD
    A["Build a second wired network"] --> B["Pay full construction cost again<br/>labor is most of the spend"]
    B --> C["Split the same street of customers<br/>with the incumbent"]
    C --> D{"Does the smaller share<br/>repay the build?"}
    D -->|"Dense or wealthy area: often yes"| E["Fiber overbuild arrives<br/>real wired choice"]
    D -->|"Suburb or rural route: often no"| F["No second wire<br/>cable-only or nothing wired"]
    F --> G["5G or satellite fills the gap<br/>with capacity and latency trade-offs"]
```

### 1. Natural monopoly economics

The Fiber Broadband Association and Cartesian 2025 deployment
cost report, surveyed in September and October 2025, put median
construction at $18.00 per foot underground and $8.00 per foot
aerial. Labor was typically 72% of underground cost and 64% of
aerial cost. A buried home drop ran about $556 under 100 feet and
$675 over 500 feet. Ninety-two percent of respondents said costs
rose in 2025
([report PDF](https://fiberbroadband.org/wp-content/uploads/2026/01/FBA_Cartesian_Fiber-Deployment-Cost-Annual-Report_2025.pdf)).

Because labor dominates, a second trench costs nearly what the
first did. The glass is cheap. The digging, splicing, permitting,
and restoration are not. In a dense neighborhood, a fiber
overbuilder can sign enough households to repay that. On a
lower-density road, splitting the same potential subscribers
between two wired companies leaves both short. Economists call
that a natural monopoly. Households just call it one choice.
Historically, large cable operators reinforced it by not building
over each other's footprints. Charter and Cox, for example, did
not overlap in local residential markets before merging, so their
merger removed a potential competitor more than a current one.

### 2. Poles, and three rulebooks on one route

Aerial fiber is cheaper, but only if you can get on the poles.
Section 224 of the Communications Act lets the FCC set attachment
rules for investor-owned utility poles. Updated rules took effect
May 7, 2026, with tiered timelines by order size, faster contractor
approval, and expanded self-help remedies when utilities miss
deadlines
([FCC notice](https://docs.fcc.gov/public/attachments/DA-26-446A1.docx)).

Two gaps remain. First, 23 states plus the District of Columbia
have certified that they regulate pole attachments themselves, a
setup called reverse preemption, so FCC timelines do not apply
there unless the state adopted similar ones. The FCC opened an
inquiry in June 2026 into whether some of those certifications,
many filed before 1996, still amount to effective regulation
([FCC public notice](https://docs.fcc.gov/public/attachments/DA-26-579A1.txt)).
Second, Section 224 does not cover poles owned by municipal
utilities and rural electric cooperatives at all. One rural route
can cross three rulebooks, and make-ready work, moving existing
wires to make room, can add months before the first customer
connects. None of that shows up in an advertised price.

### 3. Apartment and HOA bulk billing

Some households have no individual choice even where fiber passes
the building. FCC rules ban exclusive-access contracts between
landlords and providers and require disclosure of exclusive
marketing deals. Bulk billing is different and remains legal: the
property owner contracts with one provider for every unit and
rolls the cost into rent or HOA fees. In January 2025 the FCC
withdrew a proposal that would have banned the practice.

A May 2026 Cartesian study for the industry-backed Bulk Broadband
Alliance estimated about 9.9 million U.S. households, roughly 7%
of housing, live under bulk arrangements, and claimed bulk prices
run more than 50% below comparable retail, about $5.6 billion a
year in aggregate
([Business Wire release](https://www.businesswire.com/news/home/20260521091637/en/New-Study-Reveals-Bulk-Billing-Arrangements-Save-Multi-Family-Housing-Residents-More-Than-50-on-Broadband)).
Treat that as an industry claim with a real dataset behind it,
over 1,000 contracts, not as a neutral audit. The trade-off is
genuine either way. Bulk deals can be cheap and can fund building
upgrades, because providers compete for the whole building at
once. They also lock a tenant into a provider they did not pick,
with no opt-out discount if they would rather buy their own.

### 4. State limits on municipal broadband

When residents dislike the incumbent, one alternative is a
city-owned network. Sixteen states still impose substantial legal
roadblocks to municipal broadband, with three more imposing
milder hurdles, per BroadbandNow tracking updated after Minnesota
removed its restrictions in 2024
([BroadbandNow](https://broadbandnow.com/report/municipal-broadband-roadblocks-2023),
[Institute for Local Self-Reliance](https://communitynetworks.org/content/state-preemption)).
The tactics vary: referendum requirements, bans on expanding past
city or electric-service boundaries, financing limits, and
phantom-cost rules that force a public network to price as if it
paid taxes and fees it does not owe.

Virginia is a useful example because it is restrictive without
being a flat ban. State law lets localities that operate an
electric distribution system provide telecommunications services
with a state certificate, and lets other localities offer
qualifying communications services only after petitioning the
State Corporation Commission and showing an unmet need. Prices
under that second path may not undercut an incumbent's price for
a functionally equivalent service, and cross-subsidy from other
local revenue is barred
([Va. Code 15.2-2160](https://law.lis.virginia.gov/vacode/15.2-2160/),
[Va. Code 56-484.7:1](https://law.lis.virginia.gov/vacode/56-484.7:1/)).
Read that price floor again. A Virginia locality that clears every
hurdle still cannot simply win on price. That is a policy choice,
made in Richmond, and it is part of why a Spotsylvania County
household waits for a private overbuilder instead.

## What federal law does now, and what it stopped doing

Between 2024 and 2026, courts narrowed the federal floor under
broadband consumers. The pattern is consistent: after the Supreme
Court ended Chevron deference in Loper Bright, judges read the
statutes themselves and found the agencies had claimed more
authority than Congress wrote.

| Area | Status at December 31, 2026 | What it means |
|---|---|---|
| Net neutrality | Set aside January 2, 2025, Sixth Circuit | Broadband is an information service, so the FCC cannot ban blocking, throttling, or paid prioritization without Congress ([CRS summary](https://www.congress.gov/crs_external_products/LSB/HTML/LSB11264.web.html)) |
| FTC click-to-cancel | Vacated July 8, 2025, Eighth Circuit | The easy-cancellation rule died on procedure, days before enforcement. Case-by-case FTC authority and state auto-renewal laws remain |
| Digital discrimination | Vacated May 6, 2026, Eighth Circuit | The FCC rule fell because Congress did not authorize disparate-impact liability. The agency must start over |
| Affordable Connectivity Program | Ended June 1, 2024 | Up to $30 a month, $75 on qualifying Tribal lands, for over 23 million enrolled households. Lifeline remains at up to $9.25 |
| Broadband labels | In effect | Standardized price, fee, speed, and data disclosures survive. Read them, per the first post |
| BEAD deployment money | All 56 state and territory plans approved August 25, 2026 | The $42.45 billion program was restructured in June 2025 from fiber-first to technology-neutral, lowest-cost bidding |

Two of those deserve a plain sentence each. The ACP was a one-time
$14.2 billion appropriation, and Congress did not refill it. A
Brattle Group estimate put resulting disconnects at about
5 million households, mostly wireless, which is an estimate, not
a count
([Brattle report](https://www.brattle.com/wp-content/uploads/2025/02/Paying-for-Itself-How-the-Affordable-Connectivity-Program-Delivers-More-Than-It-Costs.pdf)).
And BEAD is construction money, not a monthly discount. It can
wire an unserved road. It does not lower an existing cable bill,
and under the 2025 restructuring more of it can go to fixed
wireless and satellite instead of fiber.

The net result is not no regulation. Merger review, labels,
pole rules, and state law still bite. It is that pricing, network
neutrality, and cancellation ease now depend mostly on which
state you live in.

## California: strong rules, familiar prices

California is the test case for how far a state can go alone. Its
2018 net neutrality law, SB 822, bans blocking, throttling, paid
prioritization, access fees charged to websites, and discriminatory
zero-rating. The Ninth Circuit upheld it in January 2022, reasoning
that because the FCC had classified broadband as a lightly
regulated information service, it had no authority to preempt the
state
([CRS summary](https://www.congress.gov/crs_external_products/LSB/PDF/LSB10693/LSB10693.1.pdf)).
Its Honest Pricing Law, SB 478, effective July 1, 2024, bars
advertising a price that omits mandatory fees. Its auto-renewal
statute still requires notice and easy cancellation after the
federal click-to-cancel rule fell. The state is also building a
public open-access middle-mile fiber network under SB 156, so
last-mile providers can connect on equal terms.

Then federal money collided with state law. California's BEAD
award, about $1.42 billion, carried Condition 50, which requires
a state to commit not to enforce laws regulating broadband rates,
terms, net neutrality, or open access against funded providers
anywhere they operate in the state, for as long as a subgrant is
in its performance or federal-interest period. On November 2,
2026, the California Public Utilities Commission signed the award
with a letter calling the condition vague and ambiguous, noting
that state law declares any waiver of net neutrality protections
void, and saying it would not sign provider subgrants until the
disagreement is resolved
([CPUC letter](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/communications-division/documents/broadband-implementation-for-california/bead/final-proposal-webpage/2026-11-02---cpuc-bead-program-noa-letter.pdf?ref=broadbandbreakfast.com)).
As of this writing that clash is unresolved. It is the cleanest
example in the country of the current tension: Washington will
fund wires, but only if states stop regulating the service on
them.

And prices? BroadbandNow's March 2026 analysis of active
internet-only plans put California's average advertised price at
$82.89 a month, slightly above the $81.16 national average in the
same dataset
([BroadbandNow](https://broadbandnow.com/research/home-internet-costs-by-state)).
That is an average of advertised plans, not of bills paid, so
compare it only to itself. The CPUC Public Advocates Office has
argued that a handful of large providers, Comcast, Charter, AT&T,
Frontier, and Cox before the Charter merger, set most California
prices with little territorial overlap, and that stronger local
competition tracks lower prices
([Public Advocates](https://www.publicadvocates.cpuc.ca.gov/press-room/reports-and-analyses/broadband-competition-and-pricing-strategies-in-california-urban-markets)).
Critics reply that its headline savings claims rest on gigabit
tiers and unweighted plan averages. Both can be partly right.
The lesson that survives the argument is narrower: conduct rules
stop the worst behavior, but they do not create a second wire,
and without overlap, prices stay where the incumbent sets them.
One concrete condition did come out of merger review: the CPUC
required a $20 a month 100/20 Mbps low-income plan as part of
approving Charter and Cox in August 2026.

## How other countries structure it

The divide is a design choice. The U.S. mostly chose facilities
competition: duplicate the wire or do without. Many peer
countries chose open access: build one high-capacity network,
publicly or under wholesale regulation, and let retail providers
compete over the same glass.

```mermaid
flowchart LR
    subgraph US["U.S. vertical model"]
        U1["One owner: wire plus retail"] --> U2["Household: take it or leave it"]
    end
    subgraph OA["Open-access model"]
        O1["Neutral wire owner"] --> O2["Retail provider A"]
        O1 --> O3["Retail provider B"]
        O1 --> O4["Retail provider C"]
        O2 --> O5["Household picks and can switch"]
        O3 --> O5
        O4 --> O5
    end
```

- **Sweden** is the municipal version. About 170 city networks,
  roughly 90% municipally owned, operate in about 200 of 290
  municipalities and account for about half of national fiber
  infrastructure. Most separate the passive network owner, an
  active communications operator, and competing retail providers.
  About 98% of addresses were within reach of fiber and 85.4% had
  fiber in the building as of October 2024. In mature networks
  such as Linkoping's, residents pick from 20 or more providers
  through a portal and switch on 30 days' notice
  ([Swedish Local Fibre Alliance report](https://stadsnatsforeningen.se/globalassets/in-english/facts-and-statistics/the-municipal-network-principle-in-europe-_2026.pdf)).
- **France** is the regulated version. Regulator Arcep required
  incumbent Orange to unbundle its copper local loops at capped
  prices, and fiber builders must share infrastructure on fair,
  transparent terms, including shared wiring inside apartment
  buildings, which lowers the cost of entry for rivals
  ([Arcep](https://en.arcep.fr/arcep/arcep-europe-international/fixed-ultra-fast-broadband-regulation-france.html)).
  France reached 82% fiber share of fixed subscriptions in 2025.
- **Australia** is the cautionary version. The government built
  the National Broadband Network as a wholesale-only platform and
  moved Telstra's legacy lines onto it. Public ownership alone did
  not guarantee low prices: the multi-technology mix drew years
  of criticism over construction cost and wholesale fees.
- **The United Kingdom** split the difference. Regulator Ofcom
  forced BT's infrastructure arm, Openreach, into functional and
  later legal separation, so rival retailers sell over the same
  lines on non-discriminatory terms, without full divestiture.

I am deliberately not printing a country price league table here.
The commonly copied ones mix crowd-sourced guesses, advertised
promos, and different speed tiers, then present them as
like-for-like. They are not. What can be compared cleanly is
structure and fiber share. Across the OECD, fiber was about 51%
of fixed subscriptions in 2025, with Korea at about 92% and
France at 82%
([OECD](https://www.oecd.org/en/data/insights/statistical-releases/2025/10/fibre-and-5g-drive-oecd-digital-transformation-as-broadband-markets-mature.html)).
The U.S. is not slow: median download speeds on subscribed plans
are near the top tier, because cable and fiber tiers here are
fast. Where the U.S. trails is price for a given tier, upload
symmetry on cable, and choice at the door. Even the price trend
needs care. USTelecom, an industry group, reports inflation
adjusted prices for popular 100 to 940 Mbps plans fell 6.0% in
2025 and 43.6% since 2014, while speeds rose about 145%
([USTelecom](https://ustelecom.org/research/2026-bpi/)). That is
a real index of advertised plan prices, and it can be true while
your bill rises, because it does not track your promo expiring,
your equipment fee, or the tier you were upsold into. Both
numbers belong in the same paragraph, which is where I have put
them.

## What would actually change my street

Nothing in this post is a prediction, and I am not going to pretend
a blog post rewires Spotsylvania County. But the mechanics point
at the levers, in order of how directly they touch a one-wire
address:

1. A fiber overbuild, if density and take rate ever pencil out,
   or BEAD or state grant money closes the gap. That is the only
   lever that creates a second wire.
2. Pole and permitting timelines that hold in every state, not
   only FCC-jurisdiction ones, so an overbuilder's cost and delay
   stop depending on who owns each pole.
3. State law that lets a locality build without a price floor
   protecting the incumbent. Virginia's current rules are the
   opposite of that.
4. Federal rules Congress actually wrote, on neutrality,
   cancellation, and affordability, instead of agency rules that
   courts keep setting aside. The ACP showed a $30 discount moves
   adoption. It also showed a one-time appropriation ends.
5. Open-access terms on publicly funded networks, so public
   money buys a platform rivals can sell on, not a new private
   monopoly with a ribbon cutting.

Until one of those lands, the practical advice stays what the
first two posts said. Check the exact address, read the label,
keep outage proof, and negotiate with the one real alternative
you have. The monopoly is not a conspiracy. It is arithmetic,
plus rules that protect the arithmetic. Arithmetic can be
changed, but only by changing the inputs.

## Update log

- 2026-12-31: Drafted from a research document I supplied, with
  claims rechecked against primary and reputable sources before
  publication. Figures are as of the dates given in the text.
  Corrections will land here as dated updates, not silent edits.

## Sources, checked 2026-12-31

- FCC, [2026 Section 706 Report release](https://docs.fcc.gov/public/attachments/DOC-424190A1.txt), August 14, 2026
- WiFiShark, [2026 Broadband Competition Report](https://wifishark.com/research/2026-broadband-competition-report/), FCC data through June 30, 2026
- Fiber Broadband Association and Cartesian, [2025 Fiber Deployment Cost Annual Report](https://fiberbroadband.org/wp-content/uploads/2026/01/FBA_Cartesian_Fiber-Deployment-Cost-Annual-Report_2025.pdf)
- FCC pole attachment notices, [effective date May 7, 2026](https://docs.fcc.gov/public/attachments/DA-26-446A1.docx) and [reverse-preemption inquiry](https://docs.fcc.gov/public/attachments/DA-26-579A1.txt)
- Bulk Broadband Alliance and Cartesian bulk billing study, [May 2026 release](https://www.businesswire.com/news/home/20260521091637/en/New-Study-Reveals-Bulk-Billing-Arrangements-Save-Multi-Family-Housing-Residents-More-Than-50-on-Broadband)
- BroadbandNow, [municipal broadband roadblocks](https://broadbandnow.com/report/municipal-broadband-roadblocks-2023) and [home internet costs by state](https://broadbandnow.com/research/home-internet-costs-by-state), March 2026
- Virginia Code [15.2-2160](https://law.lis.virginia.gov/vacode/15.2-2160/) and [56-484.7:1](https://law.lis.virginia.gov/vacode/56-484.7:1/)
- Congressional Research Service, [net neutrality ruling](https://www.congress.gov/crs_external_products/LSB/HTML/LSB11264.web.html) and [California SB 822 ruling](https://www.congress.gov/crs_external_products/LSB/PDF/LSB10693/LSB10693.1.pdf)
- Brattle Group, [Affordable Connectivity Program report](https://www.brattle.com/wp-content/uploads/2025/02/Paying-for-Itself-How-the-Affordable-Connectivity-Program-Delivers-More-Than-It-Costs.pdf), February 2025
- CPUC, [BEAD Notice of Award letter](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/communications-division/documents/broadband-implementation-for-california/bead/final-proposal-webpage/2026-11-02---cpuc-bead-program-noa-letter.pdf?ref=broadbandbreakfast.com), November 2, 2026
- Swedish Local Fibre Alliance, [municipal network principle in Europe](https://stadsnatsforeningen.se/globalassets/in-english/facts-and-statistics/the-municipal-network-principle-in-europe-_2026.pdf), 2026
- Arcep, [fixed broadband regulation in France](https://en.arcep.fr/arcep/arcep-europe-international/fixed-ultra-fast-broadband-regulation-france.html)
- OECD, [fibre and 5G statistical release](https://www.oecd.org/en/data/insights/statistical-releases/2025/10/fibre-and-5g-drive-oecd-digital-transformation-as-broadband-markets-mature.html), October 2025
- USTelecom, [2026 Broadband Pricing Index](https://ustelecom.org/research/2026-bpi/), May 2026
- Charter, [first quarter 2026 results](https://corporate.charter.com/newsroom/charter-announces-first-quarter-2026-results); AT&T, [Lumen fiber closing](https://about.att.com/story/2026/att-lumen-deal-close.html); Broadband Breakfast, [Charter closes Cox acquisition](https://broadbandbreakfast.com/charter-closes-cox-acquisition/)
