# Gutta Caddy

A 3D-printed, double-sided endodontic chairside block. One face is maxillary (MB, DB, MB2, P), the other mandibular (MB, ML, DB, DL). Each face has four click-stop working-length rails (18–25 mm scale, a click every ½ mm), four gutta-percha cone wells and two rinse channels. "GUTTA CADDY" is lettered on both long edges, with the U drawn as a caddy bag holding cones.

Printed on a Bambu Lab A1 with AMS Lite on a textured PEI plate.

![Gutta Caddy V13](previews/Gutta-Caddy-V13-hero-render.png)

## Status

| | |
|---|---|
| Body | **V13**, 124.9 × 52.4 × 11.7 mm, three colours (navy body, white markings, orange caddy-bag U) |
| Two-colour option | V12, 2 mm wider, much faster to print |
| Sliders | V7 (only V7 sliders fit V7 and later bodies) |
| Next step | **Print slider test plate v6.** Nothing has been printed or sliced yet, so click feel and retention are unverified. The V13 body is on hold until the test picks a slider |
| Slider favourite (before testing) | **C**: top click, slides on from the open end with a ratchet lock. Sliders stay one colour |
| Latest slider test plate | [`slider-tests/v6/`](slider-tests/v6/): v5 plus a C rail printed face-down on supports, and C sliders in standard/firm × normal/short arrow |

Last updated 2026-12-13. If you are an AI assistant picking this up, read [`AGENTS.md`](AGENTS.md) first.

## What's where

| Folder | Contents |
|---|---|
| [`print_files/`](print_files/) | Ready-to-print Bambu Studio 3MF files: V13 body (3 colour), V12 body (2 colour), 32 V7 sliders, single-rail slider test |
| [`slider-tests/`](slider-tests/) | Slider redesign test plates v1–v6 (3MF + previews + the scripts that made them). v6 is current |
| [`source/`](source/) | Python pipeline that rebuilds V13 from the two original files, plus the final V13 meshes as numpy arrays |
| [`originals/`](originals/) | The two original 3MF files the pipeline starts from (inputs only) |
| [`previews/`](previews/) | Renders and mock-ups of V9, V12 and V13 |
| [`branding/`](branding/) | Vector wordmark (bag-U logo) in navy, white, and navy with a coral U |
| [`docs/`](docs/) | Full design handoff ([`HANDOFF.md`](docs/HANDOFF.md)), whole-tool review figures, trademark/domain name check |
| [`marketing/`](marketing/) | Flyer renders and source for the top-click (C) slider version |

Read [`docs/HANDOFF.md`](docs/HANDOFF.md) for the geometry, the reasons behind each design decision, print notes and open items. Paths in it such as `print_files/` and `source/` are relative to the repository root.

## Slider test history

| Plate | What changed |
|---|---|
| v1 | A = current V7 snap-on; B = captive dovetail slide-in; C = snap-on with the click on top of the rail |
| v2 | Engineering pass: C became slide-on (its walls could not flex enough to snap on). B2 and C2 slide in from the open end with a ratchet tooth and stop wall. Standard (0.84 mm) and firm (1.00 mm, dot) springs |
| v3 | C2 with two recessed arrowhead index marks |
| v4 | C2 with a V notch cut through each side wall at the index, so the navy body shows through |
| v5 | See-through arrowheads, base toward the centre and point at the edge |
| v6 | **Current, the one to print.** Every v5 part unchanged, plus (1) one C rail printed face-down with per-object supports, because on the real body one face prints down and C's grooves land on supports, and (2) C sliders one of each: standard and firm spring, each with the v5 arrow and with a short arrow (0.2 mm shorter, leaves more wall at the index, marked by a small side dot) |

None of these has been printed or opened in Bambu Studio yet. Spring stiffness is estimated, not measured. On v6, check in the slice preview that supports appear only under the face-down rail (the per-object support setting is untested). There are no full B2/C2 body print files yet; the body mock-ups in `slider-tests/v2/` are visual only.

## Rebuilding from source

```sh
pip install trimesh "manifold3d<4" shapely rtree scipy matplotlib pillow
GC_HOME=/tmp/gc-build sh source/rebuild.sh
```

`manifold3d` 4.x changed `offset()` and breaks stage 2, so keep it below 4. The rebuilt V13 3MF matches `print_files/` entry for entry (checked 2026-12-10, about 10 s).

The scripts under `slider-tests/` and `marketing/` were written as one-off working scripts. They have hard-coded `/tmp` paths (for example `/tmp/gc/Gutta-Caddy-handoff/source` for this repo's `source/`, and `/tmp/w/t` for the unzipped `print_files/Gutta-Caddy-Slider-Test-A1.3mf`). Adjust those paths before re-running them.

## Print settings (in the 3MF files)

0.16 mm layers (the white inserts are 4 layers, so keep 0.16), 6 walls, 8 top/bottom layers, 15 % gyroid, supports on build plate only, ironing on the topmost surface, textured PEI. PETG is recommended where the tool will see bleach; the files are still set to Generic PLA.

## Open items

- Print and evaluate the v6 slider test plate, then build full body files for the chosen slider (no C body file exists yet; the C body would be about 48.4 mm wide instead of 52.4).
- PETG print profiles (not done).
- Before selling: trademark decision (see [`docs/name-check.md`](docs/name-check.md)), domain, and the flyer placeholders (website, email, price).

## Owner decisions so far

- Favourite slider before testing is **C** (top click, compact, no debris trap). The test print decides.
- Sliders must be **one colour**. The index mark is a see-through cutout, not a second filament. Fallback if strength is a worry: a plain straight see-through line. Never weaken the slider for looks.
- Any footprint saved comes off the tool's real dimensions, never left as blank space.
- From the whole-tool review ([figures](docs/whole-tool-review/)), declined: opening the roofed passages between wells (they are easy to see through and clean), a support-interface material (no second plastic), switching to PETG for now, and moving the RINSE lettering onto the face. Still unanswered: a true-size cone gauge between wells, a tray grip, and the side lettering colour count.
- Working style: previews or options before branding changes, small exact changes, small footprint, a test print before any full print.

## Licence

All rights reserved. This is an unreleased commercial design; no licence is granted to copy, print or sell it.
