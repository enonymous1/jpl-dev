---
title: "OpenSCAD: The 3D Compiler That Waited Six Years for a Release"
slug: openscad-history-and-modern-usage
date: 2026-12-08
summary: "OpenSCAD turns text into printable geometry — no mouse sculpting, no STEP files, and until November 2026, no official release in nearly six years. Its history, the CGAL-to-Manifold kernel swap, and why code-CAD still wins for parametric parts."
tags: [openscad, 3d-printing, cad, parametric]
image: /static/images/project-thumbs/openscad-toolkit.png
pinned: false
---

OpenSCAD is CAD for people who would rather write a program than push vertices around. You describe a part in a declarative scripting language — cubes, cylinders, booleans, loops — and it compiles that description into a watertight mesh you can print. It's free and open source (GPLv2), it came out of the RepRap 3D-printer movement in 2010, and for most of the last six years its official download page pointed at a release from January 2021 while all the real development happened in nightly snapshots. That finally changed in November 2026 with the first release candidate since 2021 — and the reason it matters is a geometry kernel swap that turned multi-minute renders into seconds.

**TL;DR**

- OpenSCAD (2010, Clifford Wolf and Marius Kintel, Metalab hackerspace, Austria) models by **Constructive Solid Geometry**: primitives combined with union/difference/intersection, written as code.
- Its defining trade-off: mesh-based CSG in, mesh out (STL, 3MF, DXF, SVG). No analytical B-Rep kernel, so **no native STEP export** and no clicking a generated edge to fillet it.
- Stable releases: 2015.03 → 2019.05 (Customizer UI) → **2021.01**, then nearly six years of snapshots.
- **2024:** the Manifold kernel joined the snapshots, replacing CGAL's exact-rational arithmetic with parallel floating-point — complex renders drop from minutes to seconds.
- **November 2026:** 2026.11-RC0, the first release candidate since 2021, with official WebAssembly builds; RC1 followed three weeks later.
- The ecosystem does the heavy lifting vanilla OpenSCAD doesn't: BOSL2, NopSCADlib, browser customizers, Python bridges, and — increasingly — LLMs generating `.scad` code because it's small, safe to sandbox, and deterministic.

```mermaid
timeline
    title OpenSCAD, 2010 to 2026
    2010 : Created at Metalab for RepRap part design
    2015 : 2015.03 — mid-2010s milestone release
    2019 : 2019.05 — Customizer UI turns variables into sliders
    2021 : 2021.01 — last stable release for nearly six years
    2024 : Manifold kernel lands in snapshots
    2026 : 2026.11-RC0 and RC1 — first RCs since 2021, WASM builds
```

## Born in the RepRap movement

OpenSCAD originated in 2010, about a year after a foundational Stratasys patent expired and the RepRap self-replicating-printer community was designing its own printable parts. Clifford Wolf and Marius Kintel, collaborating with the local RepRap team at Vienna's Metalab hackerspace, wanted a repeatable, text-based way to design mechanical parts — something a programmer could diff, parameterize, and regenerate. Kintel became the project's long-term maintainer.

The founders deliberately skipped the industrial route. Instead of embedding a Boundary Representation (B-Rep) kernel like OpenCASCADE — over a million lines of C++ with massive build complexity — OpenSCAD was assembled from established free libraries: a Qt interface, OpenCSG/OpenGL for the fast interactive preview (F5), CGAL for exact mesh evaluation on final render (F6), and Boost/Eigen/GLEW underneath. That choice — mesh CSG over analytical B-Rep — is still the whole story of what OpenSCAD is good at and what it can't do.

## The release history, including the long quiet stretch

| Milestone | Date | What changed |
| --- | --- | --- |
| Origins | 2010–2011 | Wolf and Kintel build it for RepRap parts; parser work, CGAL/OpenCSG architecture |
| 2015.03 | Mar 2015 | Mid-2010s milestone; the 2015–2019 cycle adds `d=` diameter arguments, `children()`, UTF-8 strings, `norm()`/`cross()`, crash-recovery backups |
| 2019.05 | May 2019 | Built-in **Customizer UI** — commented variables become sliders and dropdowns; later `assert()`, `let()`, `$preview`, SVG/3MF/AMF import |
| 2021.01 | Jan 2021 | CLI stdin/stdout piping, `--export-format`, `--animate`, persistent `rands()` seeds — then the latest official release for nearly six years |
| Snapshot era | 2021–2025 | Development continues in nightly snapshots; **Manifold** backend added 2024, Clipper2 and OpenCSG updates follow |
| 2026.11-RC0 | Nov 2026 | First release candidate since 2021; Windows/macOS/Linux packages plus three official WebAssembly builds (web, Node, Node module) |
| 2026.11-RC1 | Nov 23, 2026 | ~66 PRs merged since RC0; MCAD unbundled, `object()` and JSON import graduate from experimental, deterministic mesh output |

The six-year gap had a real cost: openscad.org kept its main download button pinned to 2021.01, so anyone restricted to verified releases — corporate machines especially — was locked into the slow pipeline while the project looked dormant from the outside. The RCs are the project formalizing years of snapshot work for general release.

## The kernel swap: CGAL out, Manifold in

For over a decade, OpenSCAD's bottleneck was the F6 full render. CGAL evaluates booleans with Nef Polyhedra and arbitrary-precision exact rational arithmetic. Exact rationals never drift and shrug off degenerate cases like coincident faces — but denominators compound with every boolean, memory balloons, and intricate designs take minutes to tens of minutes.

Manifold, added in 2024, takes the opposite bet: double-precision floating point, strict topological invariants, Morton-code spatial sorting, and parallel algorithms across cores, guaranteeing watertight output.

| | CGAL (2021.01 default) | Manifold (2024+ snapshots, 2026 RC) | OpenCASCADE (the road not taken) |
| --- | --- | --- | --- |
| Representation | Mesh-based Nef Polyhedra | Watertight triangle meshes | B-Rep NURBS faces/edges/vertices |
| Arithmetic | Exact rationals | Double-precision float, parallel | Exact analytical curves |
| Degenerate geometry | Very forgiving | Needs valid manifold inputs | Sensitive to coplanar faces (fillets!) |
| Speed | Minutes to 20+ min on complex parts | Reported 20×–200× faster | Fast analytical modeling |

One honesty note on that speed row: there's no peer-reviewed CGAL-vs-Manifold benchmark suite. The 20×–200× figures come from a February 2026 technical blog analysis (ModelRift: 540 s → 27 s, 1,132 s → 11 s), consistent with developer and community reports that complex renders drop from minutes to seconds. The project's own RC announcement just says "orders of magnitude faster," which matches my experience — models that used to be a coffee break now render while I'm still looking at the editor.

## The language is not what it looks like

OpenSCAD syntax resembles C or JavaScript, but it's a compile-time declarative language with two stages: variable evaluation, then CSG tree construction. Consequences that bite every newcomer:

- **Variables aren't mutable slots.** Assign a variable twice in one scope and the final value applies throughout the entire scope — including `echo()` calls written earlier in the file.
- **Loops don't accumulate.** Each iteration is an isolated scope; iterative math needs recursive functions or list comprehensions.
- **Geometry isn't data.** Solids can't be stored in variables, and code can't inspect the bounding box, edges, or faces of what it generated. There is no "select that edge and chamfer it" — you construct the chamfer.

The modeling syntax is a Lisp-like prefix tree: transforms (`translate`, `rotate`, `mirror`) and booleans (`union`, `difference`, `intersection`) wrap primitives (`cube`, `sphere`, `cylinder`) or extruded 2D outlines. A parametric part is just a function of its dimensions:

```openscad
// A tray that rescales with its parameters — change one number, re-render.
module card_tray(cards = 60, wall = 2, clearance = 0.4) {
    card_w = 63.5;  // trading card width, mm
    card_h = 88.9;
    depth  = cards * 0.35 + clearance;
    difference() {
        cube([card_w + 2 * wall, depth + 2 * wall, card_h * 0.6]);
        translate([wall, wall, wall])
            cube([card_w, depth, card_h]);
    }
}
card_tray();
```

Curves are faceted meshes, with resolution governed by `$fn`: a cylinder at `$fn=32` is 124 triangles (~7 KB STL); at `$fn=256` it's 1,020 triangles (~54 KB). That mesh-native design exports STL, 3MF, OFF, and AMF (plus DXF/SVG for 2D) beautifully — and is exactly why there's no STEP file for analytical CNC or injection-molding handoffs.

## The ecosystem does the heavy lifting

Vanilla OpenSCAD is primitives and booleans. Serious work leans on libraries:

| Library | Focus | Status |
| --- | --- | --- |
| **BOSL2** | The de facto standard library: `attach()` positioning, rounded primitives, sweeps, Beziers/NURBS, gears, threads, printer-fit `$slop` tolerances | Actively developed |
| **NopSCADlib** | 200+ pre-modeled hardware parts ("vitamins" — motors, rails, PCBs, fasteners), BOM generation, batch export, assembly manuals | Actively maintained |
| **MCAD** | Legacy bundled parts: gears, screws, bearings | Largely inactive since 2021; unbundled in RC1 |
| Specialized libs | dotSCAD (patterns), UB.scad (printing utilities), board-game box generators, and more | Community-maintained |

Around that core: open-source scientific hardware (peer-reviewed parameterized optics mounts, 96-well plate holders, ISO 8655 pipettes, glove-box parts — adapt the dimensions, slash the equipment cost), laser cutting via SVG/DXF projection, and the Customizer lineage from Thingiverse's server-side rendering to Bambu Lab's MakerWorld Parametric Model Maker (2024). WebAssembly ports — the OpenSCAD Playground, NASSCAD, and now official WASM builds — run the whole thing in a browser tab with BOSL2 bundled.

Two newer currents matter. Python bridges (SolidPython, PythonSCAD, scad123d) work around the language's missing objects and package manager. And LLMs have adopted OpenSCAD as a CAD target: the vocabulary is small, there's no file I/O, network, or system access to abuse, and headless renders let an agent *look* at its output, fix errors, and export a slicer-ready 3MF. Multi-agent frameworks and MCP servers built on that loop appeared through 2026.

## Where it sits, honestly

Against B-Rep code-CAD — CadQuery, Build123d, Onshape's FeatureScript — the criticism is fair: vanilla OpenSCAD barely abstracts geometric design, you can't select generated edges for chamfers or uniform wall thickness, and tessellated output is wrong for traditional manufacturing handoffs.

What it keeps: a self-contained executable (now also a browser tab), backward compatibility with decade-old scripts, the BOSL2/NopSCADlib codebases, and — with Manifold — renders fast enough that the edit-render loop feels like programming again instead of batch processing. For parametric 3D-printed parts, it's still the tool I reach for: my [openscad-toolkit](https://github.com/enonymous1/openscad-toolkit) is a growing catalog of exactly that kind of model — trays, dispensers, boxes, connectors — each one a script with parameters at the top and a [live catalog](https://enonymous1.github.io/openscad-toolkit/) rendered from the same source.

Six years between releases sounds like abandonment. It was actually a kernel transplant, a WASM port, and a language growing objects — done in snapshots, in public, the whole time. The RCs just finally put a version number on it.

## Sources

- [OpenSCAD — About](https://openscad.org/about.html) and [News](https://openscad.org/news.html)
- [OpenSCAD 2026.11-RC0 announcement](https://lists.openscad.org/empathy/thread/4INROLXVKUGWDWBYW6DQH3KD4A5AP727) and [RC1 announcement](https://lists.openscad.org/empathy/thread/MEJGNY2JMK6SUG4IMEJVMIUII2BHFBLC) (Marius Kintel, November 2026)
- [Why OpenSCAD? — ModelRift](https://modelrift.com/blog/why-openscad/) (kernel comparison and speed figures)
- [OpenSCAD — Wikipedia](https://en.wikipedia.org/wiki/OpenSCAD)
- [BOSL2 wiki](https://github.com/BelfrySCAD/BOSL2/wiki)
- [OpenSCAD Playground](https://ochafik.com/openscad/)
