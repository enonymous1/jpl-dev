---
title: "Eleven People, $96 Billion: Putting Virginia's Billionaires on a Scale"
slug: virginia-billionaires-wealth-tax-scale
date: 2026-12-11
summary: "Virginia has 11 billionaires worth about $96 billion combined. I ran the back-of-the-envelope math: what a hypothetical 5% wealth tax would raise, how that compares to state and federal tax revenue, and what universal childcare would cost next to it."
tags: [virginia, taxes, data, billionaires, childcare]
pinned: false
---

This started as a simple question: how many billionaires actually live in Virginia? The answer, per Forbes' real-time list as of December 10, 2026, is **eleven** — worth about **$96.4 billion combined**.

That number is hard to feel. So I kept going, the way you do: what would a hypothetical 5% wealth tax on those eleven people raise? How does that compare to what Virginia already collects in taxes? And what would something concrete — childcare for every young kid in the state — cost next to it?

This is arithmetic, not a policy proposal. The caveats section at the end explains why the real world would not cooperate with any of these numbers exactly. But scale is worth knowing before anyone argues about it.

**TL;DR**

- Virginia has **11 billionaires** worth **~$96.4 billion** combined. One person, Jacqueline Mars, holds more than half of it.
- A hypothetical **5% wealth tax** on all eleven would raise about **$4.82 billion** — roughly $543 per Virginia resident.
- For comparison, Virginia's state government collected **$40.3 billion** in taxes in FY2025, and the IRS collected **$125.9 billion** in federal taxes attributed to Virginia taxpayers.
- Making childcare affordable for all Virginia families is estimated by the state at about **$4.5 billion a year** — almost exactly what the hypothetical tax would raise. Free full-time center care for literally every child under five would cost more like **$7.7 billion**.

## The eleven

| Person | Town | Net worth | Where it comes from |
| --- | --- | --- | --- |
| Jacqueline Mars | The Plains | $50.35B | Inherited ~1/3 of [Mars, Inc.](https://www.mars.com) (candy, snacks, pet care; private) |
| Pamela Mars | Alexandria | $12.59B | Inherited [Mars, Inc.](https://www.mars.com) stake (Jacqueline's niece; private) |
| Robert Pender | Falls Church | $11.35B | Co-founded [Venture Global](https://ventureglobal.com/investors/) (LNG exports; NYSE: VG) |
| Winifred J. Marquart | Virginia Beach | $5.76B | Heir to [S.C. Johnson](https://scjohnson.com) (Windex, Ziploc, Glade; private) |
| Daniel D'Aniello | Vienna | $5.00B | Co-founded [Carlyle Group](https://ir.carlyle.com) (private equity; NASDAQ: CG) |
| William Conway Jr. | McLean | $3.95B | Co-founded [Carlyle Group](https://ir.carlyle.com) (NASDAQ: CG) |
| Steve Case | McLean | $2.34B | Co-founded AOL; Revolution investment firm |
| Richard Fairbank | McLean | $1.51B | Co-founded [Capital One](https://www.capitalone.com) (NYSE: COF) |
| Sheila Johnson | The Plains | $1.21B | Co-founded BET; [Salamander Hotels](https://salamanderhotels.com) (private) |
| Sarah Humphreys Atkins & family | Arlington | $1.21B | Heiress to [TAMKO](https://www.tamko.com) roofing shingles (private) |
| Craig Abod | Great Falls | $1.14B | Founded [Carahsoft](https://www.carahsoft.com) (government IT reseller; private) |

Four of the eleven inherited their fortunes — the two Mars heirs, Marquart, and Atkins — but those four hold about **$69.9 billion, or 72.5%** of the total. The other seven are primarily company founders. Geographically it's almost all Northern Virginia and the hunt country west of it; Marquart in Virginia Beach is the exception.

```mermaid
%%{init: {'themeVariables': {'pie1': '#d97706', 'pie2': '#0284c7', 'pieSectionTextColor': '#ffffff', 'pieStrokeColor': '#888888', 'pieStrokeWidth': '2px'}}}%%
pie
    title Where the $96.4B sits
    "Inherited — 4 people ($69.9B)" : 69.91
    "Founders — 7 people ($26.5B)" : 26.50
```

The distribution is the story. Jacqueline Mars alone is worth more than the other ten combined:

```mermaid
xychart-beta
    title "Virginia billionaires by net worth ($B, Dec 10 2026)"
    x-axis ["J. Mars", "P. Mars", "Pender", "Marquart", "D'Aniello", "Conway", "Case", "Fairbank", "Johnson", "Atkins", "Abod"]
    y-axis "$ billions" 0 --> 55
    bar [50.35, 12.59, 11.35, 5.76, 5.00, 3.95, 2.34, 1.51, 1.21, 1.21, 1.14]
```

## The 5% question

Five percent of $96.41 billion is **$4.82 billion**. Jacqueline Mars alone would account for $2.52 billion of it — 52% of the total, from one taxpayer.

Two design choices move the number a lot:

- Tax only wealth **above** each person's first $1 billion, and it drops to about **$4.27 billion**.
- It's a tax on a **stock** (net worth), not a flow (income). Collected once, it's $4.82 billion once. Collected every year, it would keep taking 5% of whatever the fortunes are worth that year — which compounds against the fortune unless it grows faster than 5% a year.

## Against what Virginia already collects

Using the latest complete fiscal year (FY2025):

| Revenue | Amount |
| --- | --- |
| Virginia state taxes | $40.26B |
| Federal taxes attributed to Virginia taxpayers | $125.95B |
| **Combined** | **$166.20B** |
| Hypothetical 5% billionaire wealth tax | $4.82B |

```mermaid
xychart-beta
    title "Annual tax collections vs. the hypothetical wealth tax ($B)"
    x-axis ["5% wealth tax", "VA state", "Federal from VA"]
    y-axis "$ billions / year" 0 --> 140
    bar [4.82, 40.26, 125.95]
```

So the hypothetical tax equals about **12% of everything Virginia's state government collects in taxes in a year**, or 2.9% of state-plus-federal collections combined. It excludes local taxes — property tax and friends — which would add tens of billions to the denominator.

Two definitional notes: Virginia's fiscal year ends June 30 and the federal one ends September 30, so the periods don't perfectly overlap. And the federal figure is IRS *gross* collections before refunds, attributed by the taxpayer's address — a company headquartered in Virginia counts here even if its income was earned elsewhere.

## Against childcare

The comparison I actually wanted: what does a big, concrete thing cost?

Virginia has about **479,000 children ages 0–4**. Full-time center care averaged **$14,404–$17,264 per child** in 2025 depending on age; licensed family-home care ran $12,636–$13,780. Paying the full current price for every child under five would cost roughly:

- **$7.7 billion/year** in center-based care
- **$6.3 billion/year** in family-home care

But nobody serious proposes buying a full-time center slot for every infant in the state — many families don't want or need one. The Virginia Department of Education's "Affordability for All" scenario — families pay 0–10% of income, 240,000 additional children served, educator pay raised — is estimated at about **$4.5 billion a year** once fully phased in.

```mermaid
xychart-beta
    title "Childcare (under-5s) vs. the hypothetical wealth tax ($B/year)"
    x-axis ["VDOE plan", "5% wealth tax", "Free home care", "Free center care"]
    y-axis "$ billions / year" 0 --> 9
    bar [4.5, 4.82, 6.3, 7.7]
```

> **The coincidence, stated plainly:** one year of a 5% wealth tax on eleven people ≈ one year of making childcare affordable statewide, under the state's own estimate.

Which lands almost exactly on the $4.82 billion from the hypothetical tax. Coincidence, but a useful one for scale: *one year of a 5% wealth tax on eleven people ≈ one year of making childcare affordable statewide, under the state's own estimate.*

## Caveats, because they matter

- **Only three of these companies are public.** Venture Global (VG), Carlyle (CG), and Capital One (COF) publish earnings and have a market price — the investor-relations links in the table go there. Mars, S.C. Johnson, TAMKO, Salamander, and Carahsoft are private, so there are no earnings reports to check a valuation against.
- **Net worth is an estimate.** Mars and S.C. Johnson are private companies; Forbes is valuing stakes that have no market price. The $96.4B could be off by billions in either direction.
- **Wealth isn't cash.** Most of these fortunes are ownership stakes. Collecting 5% in cash means selling shares, borrowing against them, or paying in kind — each with its own complications, especially for private-company owners.
- **Residence is movable.** The list is "lives in Virginia" as Forbes records it. A state-level wealth tax would test exactly how attached eleven very mobile people are to their current addresses.
- **Behavior changes the base.** Any real tax changes how people hold, value, and report assets. The static arithmetic here assumes nobody reacts to anything, which is never true.
- **The childcare figure is a scenario, not a quote.** VDOE's $4.5B is a ten-year phase-in estimate in today's dollars, before inflation, and it assumes families still contribute up to 10% of income.

None of that makes the scale comparison useless. It just means $4.82 billion is the answer to "what does 5% of the Forbes number equal," not "what would Virginia actually collect."

## Sources

- Forbes Real-Time Billionaires, Virginia residents, December 10, 2026 (via [Billionaire Tracker](https://billionairetracker.us/states/virginia))
- U.S. Census Bureau, Annual Survey of State Government Tax Collections FY2025 (via [FRED](https://fred.Stlouisfed.Org/release/tables?rid=143&eid=153385))
- IRS Data Book Table 1-5, gross collections by state, FY2025 ([IRS SOI](https://www.irs.gov/statistics/soi-tax-stats-gross-collections-by-type-of-tax-and-state-irs-data-book-table-1-5))
- U.S. Census Bureau QuickFacts / Population Estimates, July 1, 2025 (Virginia population 8,880,107; ages 0–4 ≈ 479,212)
- Child Care Aware of America, *Child Care in America: 2025 Price & Supply* (Virginia averages)
- Virginia Department of Education early-childhood affordability scenarios, October 2026 (reported by [Fredericksburg Free Press](https://www.fredericksburgfreepress.com/2026/10/20/closing-virginias-child-care-affordability-gap-could-cost-up-to-4-5b-per-year/))
