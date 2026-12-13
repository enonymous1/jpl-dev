---
title: "Choosing a Mapping Library for a Choropleth: D3, Leaflet, MapLibre, Datawrapper, and When to Hand-Roll"
slug: choosing-a-mapping-library-for-a-choropleth
date: 2026-12-12
summary: "Four families of mapping tools — static-choropleth libraries, slippy-map viewers, no-code makers, and desktop GIS — compared against a hand-rolled SVG approach, with the requirement changes that should trigger a switch."
tags: [data-visualization, maps, javascript, open-data]
card: Leaflet 44.5M downloads/mo · MapLibre 38.3M · deck.gl 5.5M
pinned: false
---

When I built my Virginia sales-tax map — 133 counties and independent cities, colored by tax rate — I hand-rolled it: precomputed SVG paths, no mapping library, no basemap, no dependencies. People reasonably ask why not just use Leaflet, or D3, or Datawrapper. The honest answer is that "mapping library" covers four different families of tools, and only one of them is actually comparable to what I built. Picking the wrong family is the common mistake; picking within the right family is mostly taste.

**TL;DR**

- **Static choropleth libraries** (D3, Observable Plot, Vega-Lite, ECharts, Plotly) are the true peers of a hand-rolled SVG map: polygons and color scales, no basemap.
- **Slippy-map viewers** (Leaflet, MapLibre GL, OpenLayers, deck.gl) put street/satellite tiles under your data with continuous pan and zoom — a different animal, worth it only when you need that context.
- **No-code makers** (Datawrapper, Flourish, MapChart) are comparable as products, not as stacks: fastest path to a publishable map, least control.
- **Desktop GIS and data prep** (QGIS, Mapshaper, geojson.io) aren't competitors at all — they're how you prepare boundaries and analyze before anything reaches a browser.
- For a fixed set of 133 localities, hand-rolled still wins on dependencies, accessibility, theming, and testability. The triggers to switch are requirement changes, listed at the end.

```mermaid
flowchart TD
    A[What does the map need?] --> B{Basemap context?<br/>roads, addresses, imagery}
    B -->|Yes| C[Slippy viewer:<br/>Leaflet or MapLibre GL]
    B -->|No| D{One-off publishable<br/>map, no repo?}
    D -->|Yes| E[Datawrapper or Flourish]
    D -->|No| F{Many maps, or<br/>less custom code?}
    F -->|Yes| G[D3 or Observable Plot]
    F -->|No| H[Hand-rolled SVG:<br/>zero dependencies]
```

## Family 1: code libraries for static choropleths

These draw polygons with a projection and a color scale. No tiles, no pan-and-zoom street map — the map *is* the data.

- **D3.js** (open source) is the library version of the hand-rolled approach: `d3-geo` provides projections including Albers, SVG/Canvas rendering, color scales and legends, usually paired with TopoJSON. It's a data-visualization library with strong geographic support rather than a mapping library, which makes it ideal for choropleths and custom projections. If I ever wanted the same result with less custom code — say, maps for other states — this is the pick.
- **Observable Plot** (open source, by the D3 team) is a higher-level grammar on top of D3; its geo mark draws choropleths in a few lines and supports GeoJSON with D3's projection system. Faster to write, less bespoke control over interaction.
- **Vega-Lite** (open source) is a declarative JSON spec with a geoshape mark; Altair is the Python wrapper. Good when the map is one panel in a dashboard.
- **Apache ECharts and Plotly** (both open source) are chart libraries with native map/choropleth types. Quick from Python or JS, but heavier and more opinionated in styling.

## Family 2: slippy-map viewers

These render a basemap — streets, labels, satellite imagery — and let you pan and zoom continuously. Only worth it if you need addresses, roads, or imagery under the polygons. For a county choropleth, that context is usually noise: nobody needs to see I-95 to understand a tax rate.

- **Leaflet** (BSD-2) — small, simple, huge plugin ecosystem; raster tiles plus GeoJSON polygons. I already have it vendored in a drone-show workbench for venue picking, which is exactly its sweet spot: a real place on a real map.
- **MapLibre GL JS** (BSD-3) — WebGL vector-tile rendering, smooth zoom/rotate/tilt, JSON style files, no token or vendor lock-in; it's the open-source fork of Mapbox GL JS from before Mapbox went proprietary. Pair with Protomaps/PMTiles for self-hosted tiles in a single file.
- **OpenLayers** (BSD-2) — the GIS-grade option: almost any format and projection, WMS/OGC services, drawing and editing. Powerful, heavier than a choropleth needs.
- **deck.gl** (MIT) — GPU layers for very large datasets; kepler.gl (MIT) is the drag-and-drop explorer built on it, good for a first look at point or trip data.

## Family 3: no-code makers

Comparable as products, not as stacks. If the deliverable is one publishable map rather than a maintained site, these beat everything above on time-to-publish.

- **Datawrapper** (freemium) — the newsroom standard: thousands of built-in basemaps, custom TopoJSON upload, clean responsive embeds, quantile/Jenks/custom color scales. The free tier carries their credit; paid removes it and adds export options.
- **Flourish** (freemium, now part of Canva) — animated, filterable region maps and data stories; since the 2022 Canva acquisition, free projects are private until published.
- **MapChart** — simple hand-coloring of states and counties for one-off images. Felt, Tableau, and ArcGIS Online sit at the team/commercial GIS end.

## Family 4: desktop GIS and data prep

Not competitors — upstream tools. Every approach above still needs clean boundaries, and this is where they come from.

- **QGIS** (GPL, free) — full desktop GIS for spatial analysis and print-quality map layouts; exports GeoJSON/SVG, and the qgis2web plugin can export a Leaflet/OpenLayers site.
- **Mapshaper** (open source) — browser/CLI tool to simplify and convert Shapefile/GeoJSON/TopoJSON; it's the off-the-shelf version of the boundary-prep step I wrote by hand.
- **geojson.io and uMap** — quick viewing/editing and embeddable OpenStreetMap-based maps, respectively.

## Popularity is not the same as fit

Monthly npm downloads (late 2026) show how lopsided adoption is — and why “just use the popular one” misleads here. Leaflet and MapLibre dominate because most web maps *do* need a basemap; that says nothing about a county choropleth.

```mermaid
xychart-beta
    title "Monthly npm downloads, millions (late 2026)"
    x-axis ["Leaflet", "MapLibre GL", "deck.gl", "OpenLayers"]
    y-axis "Downloads (M)" 0 --> 50
    bar [44.5, 38.3, 5.5, 4.4]
```

## What hand-rolling actually costs

The honest trade: hand-rolled means owning the projection math, the legend, the tooltip, keyboard navigation, and screen-reader text for every region. That's real work, and it's exactly the work libraries exist to absorb. What it buys is control where it matters for a public-data page — definitions next to numbers, a payload budget measured in kilobytes, theming that matches the rest of the site, and tests that fail when a locality goes missing. Accessibility cuts both ways: a library's default canvas rendering can be a black box to assistive tech, while hand-rolled SVG can carry a real text alternative per region — but only if you actually write it.

## The verdict for 133 localities

| Approach | Dependencies | Basemap | Control | Best when |
| --- | --- | --- | --- | --- |
| Hand-rolled SVG | None | No | Full | Fixed regions, custom interaction, strict payload budget |
| D3 / Observable Plot | One library | No | High | Many choropleths, less projection code |
| Leaflet / MapLibre GL | Library + tiles | Yes | Medium | Roads, addresses, or imagery matter |
| Datawrapper / Flourish | Hosted service | Optional | Low | One-off map, no repo, deadline today |
| QGIS + Mapshaper | Desktop tools | N/A | N/A | Analysis, print, boundary prep |

None of these beats the current stack for a fixed set of 133 localities: zero dependencies, precomputed SVG paths, full control over accessibility, theming, definitions, and detail panels, and deterministic tests that assert the map renders the same way every build. A library would add weight and opinions without adding capability the page uses.

The trigger to switch would be a change in requirements, not a better library appearing:

- **D3 or Observable Plot** if I start producing many state or country choropleths and want to write less projection code.
- **Leaflet or MapLibre** if a map needs a real basemap under it — venue picking already proved that case.
- **Datawrapper** for a one-off publishable map with no repo.
- **QGIS + Mapshaper** when the work is analysis or print rather than a website.

Choose the family by what the map needs to show, and the library mostly chooses itself.
