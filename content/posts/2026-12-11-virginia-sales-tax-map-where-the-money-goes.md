---
title: "Where Does the Sales Tax on Your Receipt Actually Go? A Virginia Map"
slug: virginia-sales-tax-map-where-the-money-goes
date: 2026-12-11
summary: "A receipt shows one tax number. In Virginia that number is a stack — state, local, regional — and each layer goes somewhere different. I built an interactive map of all 133 localities that follows the money."
tags: [virginia, sales-tax, data-visualization, open-data]
image: /static/images/project-thumbs/virginia-sales-tax-map.png
card: 133 localities · 4 rates · 5.3%–7.0%
pinned: false
---

Look at the bottom of a receipt sometime and stare at the tax line. It's one number, but it isn't one tax. In Virginia, the rate you pay is a stack of components — a state rate, a local rate, and in some regions additional layers on top — and each layer is routed somewhere different: the state general fund, K-12 education, transportation, your county or city. The receipt doesn't tell you any of that. Neither, really, does any single official page: Virginia Tax publishes an address lookup that tells you *your* rate, but there's no clean statewide view of how the rates are distributed or what they're built from.

So I built one: the [Virginia Sales Tax Map](https://enonymous1.github.io/virginia-sales-tax-map/) — an interactive choropleth of all **133 localities** (95 counties and 38 independent cities), colorized by combined rate, with the component breakdown for every locality and layers that follow the money to schools, local government, and transportation projects. The [source and datasets are on GitHub](https://github.com/enonymous1/virginia-sales-tax-map).

**TL;DR**

- Virginia has exactly **four combined general rates**: 5.3% (94 localities), 6.0% (28), 6.3% (8), and 7.0% (3).
- Every rate starts from the same base: **4.3% state + 1.0% local = 5.3%**. The higher tiers are regional and additional local taxes layered on top.
- The state 4.3% itself splits three ways: **2.025%** general fund, **1.375%** K-12 education, **0.9%** transportation.
- The map doesn't stop at the rate — it shows what each locality actually received, what its schools and local government spend, which transportation projects are programmed there, and how much taxable sales dealers report.
- Honest caveats are built in: most of this money is **pooled, not earmarked**, and dealer-reported taxable sales don't reconcile with distributions. The map says so where it matters.

```mermaid
xychart-beta
    title "Virginia localities by combined general rate"
    x-axis ["5.3%", "6.0%", "6.3%", "7.0%"]
    y-axis "Localities" 0 --> 100
    bar [94, 28, 8, 3]
```

## The stack

| Combined rate | Localities | How it's built |
| --- | --- | --- |
| **5.3%** | 94 | 4.3% state + 1.0% local — the statewide floor |
| **6.0%** | 28 | Base + 0.7% regional transportation tax (Northern Virginia / Hampton Roads) |
| **6.3%** | 8 | Base + 1.0% additional local tax (Historic Triangle and a few others) |
| **7.0%** | 3 | Base + regional + additional layers combined |

And the state portion — the part that's identical on every receipt in Virginia — is itself three taxes wearing one coat:

| State component | Rate | Destination |
| --- | --- | --- |
| General fund | 2.025% | State general fund |
| K-12 education | 1.375% | Returned to localities for public education |
| Transportation | 0.9% | State transportation funding |
| **State total** | **4.3%** | Plus 1.0% local option = 5.3% floor |

Groceries and personal hygiene items are the exception most people notice: they carry a reduced **1%** rate (the local option only) instead of the full stack. The map shows that rate for every locality too.

## Following $100

The feature I wanted most is the one the receipt can't give you: take a $100 purchase and trace the tax through its components to their destinations. The map's **Follow $100** view does that as a Sankey-style diagram with a text table — statutory splits exact, pooled destinations labeled illustrative, because that's the honest version: once money enters a pooled fund, no specific dollar of yours pays for a specific thing.

```mermaid
flowchart LR
    A["$100 purchase<br/>at 5.3%"] --> B["$5.30 tax"]
    B --> C["$2.025<br/>state general fund"]
    B --> D["$1.375<br/>K-12 education return"]
    B --> E["$0.90<br/>transportation"]
    B --> F["$1.00<br/>local option"]
```

Beyond that one purchase, each locality's detail strip shows what it actually received (the FY2025 education return plus local-option distributions, with a five-year history), and six dialogs go deeper:

- **Schools & spending** — per-pupil funding sources, spending by function, and a payroll estimate built from positions × average pay by role, each row labeled with its source.
- **Local government** — revenue by source and spending mix from the Auditor of Public Accounts comparative report; localities that haven't reported show as unavailable, never estimated.
- **Transportation projects** — VDOT's Six-Year Improvement Program projects assigned to the locality, labeled as what it is: a plan funded from pooled sources, not paid by the locality's sales tax.
- **Taxable sales** — dealer-reported sales trend, rank of 133, and largest dealer classifications, with the caveat front and center: reported sales don't reconcile with local-option distributions (distributions imply a larger base; remote and use-tax sales are under-captured), so they don't multiply out to the money received. The gap is roughly 1.4×, and the map shows it instead of hiding it.

There's also a compare-two mode — pick Spotsylvania County and York County, say, and get rates, components, tax on $100, received dollars, school and spending counters side by side with a Difference column. Both selections are shareable deep links.

## How it's built, and how it stays current

It's a static site — no backend, no accounts — with the datasets published alongside it as validated open data. The boundaries come from Census Bureau cartographic files, shoreline-clipped so the Chesapeake Bay and Eastern Shore render correctly. The map itself is careful not to trap your scroll: plain wheel and one-finger touch scroll past it; Ctrl+wheel, pinch, and drag pan and zoom, so the tiny independent cities stay reachable.

Rates and source data change, so automation watches them: a weekly rate check, a monthly data watcher that diffs live sources against recorded vintages, and a link checker — each opening a single tracking issue when something moves. Nothing auto-commits; a human reviews every change before it ships. A couple of sources block datacenter IPs, so those checks have a manual path rather than pretending to be automated.

## The point

None of this changes what you pay. But the next time the tax line on a receipt catches your eye, it's worth knowing it's not one number — it's a stack, most of it identical statewide, with the differences telling you which regional and local choices your locality made. And if you want to see where your locality's share lands — schools, services, roads — [the map](https://enonymous1.github.io/virginia-sales-tax-map/) will show you, caveats included.

## Sources

- [Virginia Tax — sales tax rate and locality code lookup](https://www.tax.virginia.gov/sales-tax-rate-and-locality-code-lookup)
- Virginia Tax annual report (Table 4.3 distributions) and taxable-sales workbooks via data.virginia.gov
- Virginia Department of Education (VDOE) FY2025 school finance data
- Auditor of Public Accounts (APA) Comparative Report FY2025
- VDOT Six-Year Improvement Program FY2027–FY2032
- U.S. Census Bureau cartographic boundary files
- [Project source and datasets](https://github.com/enonymous1/virginia-sales-tax-map)
