# Gutta Caddy: project handoff

> **Update 2026-12-13:** this document describes the design as handed over on 2026-12-10 (V13 body, V7 sliders). Work since then is the slider redesign in `slider-tests/` (v6 is the current test plate, not yet printed) and the owner decisions listed in the root `README.md`. Where the two differ, the README is newer.

Read this first. It gives a new Claude conversation everything needed to continue work on **Gutta Caddy**, a 3D-printed
endodontic chairside tool, without the original chat. Upload this whole folder (or its zip) to the new conversation.

---

## 1. What the tool is

A double-sided block. One face is **maxillary**, the other **mandibular** (flip it over). Each face has:

- **Four click-stop rails, one per canal.** A snap-on slider records the working length on a 18–25 mm scale and clicks at every ½ mm.
  Maxillary canals: MB, DB, MB2, P. Mandibular canals: MB, ML, DB, DL.
- **Four canal wells (cone wells),** about 26 mm long inside. The floor slopes deeper toward the centre, where the wells connect under a bridge through central flow passages.
  The outer end of each well has a ~34° ramp, so a gutta-percha cone can rest half in and half out, or sit fully submerged.
- **Two flat rinse channels,** 27 × 7.2 mm and 2.5 mm deep, one at each end, with raised "RINSE" lettering in the floor.
- **Side branding on both long edges: "GUTTA CADDY".** The U in GUTTA is drawn as a caddy bag: slanted right, with a sling and three slim gutta-percha cones fanned to the right.

The owner designs and prints these on a **Bambu Lab A1 with AMS Lite** and a **textured PEI plate**, and may sell them.

## 2. Current state (latest = V13)

| | |
|---|---|
| Body size | **124.9 × 52.4 × 11.7 mm** (the original was 158 × 64 × 16.4 mm) |
| Body file | `print_files/Gutta-Caddy-V13-Body-3color-A1.3mf`: 4 bodies on one plate, 2 maxillary-up, 2 mandibular-up |
| Filaments | Slot 1 navy (body), slot 2 white (numbers, labels, ticks, side letters), slot 3 orange (caddy-bag U). All Generic PLA in the file |
| Two-colour option | `print_files/Gutta-Caddy-V12-Body-A1.3mf`: same tool, 2 mm wider (7 mm wells), side lettering recessed navy-on-navy. Much faster to print |
| Sliders | `print_files/Gutta-Caddy-V7-Sliders-32-A1.3mf`: 32 sliders. **Only V7 sliders fit V7 and later bodies** |
| Slider test | `print_files/Gutta-Caddy-Slider-Test-A1.3mf`: one-colour 42 mm rail section (8 stops, 18–21.5) plus 4 sliders. Print this first |
| Print settings in files | 0.16 mm layers (the white inserts are 0.64 mm = 4 layers, so keep 0.16), 6 walls, 8 top/bottom layers, 15% gyroid, supports on build plate only (snug), ironing "topmost surface", textured PEI, prime tower in the middle of the pinwheel |

**Status:** the owner has **not yet printed or tested** the V7 slider on a slimmed rail. Click feel and retention are unverified.

## 3. Key geometry and design decisions (with reasons)

**Rails and sliders**
- Rail = dovetail. A ~1.8 mm neck flares into a head with wavy click bumps. The slider's two snap lips catch under the flare.
- The slot floor was raised 1.3 mm, so the slider top sits about 0.5 mm below the face. It's easy to push but the tool can't rock on it.
- Scale: 7 mm of travel per 1 mm on the scale; clicks every 3.5 mm (one per ½ mm). The original was 8 mm per mm.
  The slider was scaled by the same 7/8 along the rail. The click works because each 3.6 mm lip only just fits between bumps,
  so rail and slider must always be scaled together.
- Slimming (V7): the rail head edges, hooks and slider walls moved inward 0.6 mm per side. The catch and click surfaces are identical.
  The slot is 8.6 mm wide (was 10.4) and the slider 7.1 mm wide (was 8.3). Side clearance is about 0.25 mm; the floor fillet is 0.5 mm.
  Simulated interference along the rail drops to exactly 0 at every tick, the same pattern as the original but about 12% lower peak (expect a slightly lighter click).
- Slot ends are **open** at the body's ends (V9). The end stop is flush with the end face.
- Slot top edges: 0.25 mm wide × 0.4 mm deep chamfer. The white inserts are only 0.41 mm from the slot edge, so a full 0.4 mm chamfer would cut into them.
- **Retention risks:** the slider is 12.5% shorter (narrower snap arms), and the rail neck is 1.8 mm instead of 3.0 mm.
  Fixes offered if the test feels weak: extend the hooks 0.1–0.15 mm further under the head; preload the slider walls slightly inward;
  or widen the neck to about 2.4 mm (costs about 1.2 mm of total width).
- Thick-wall alternatives considered and rejected: an internal T-slot slider (narrower, but a hidden channel next to bleach can't be cleaned or inspected).

**Wells and rinse**
- Canal wells: the outer end was cut short while **keeping the original floor slope** (floor z = 0.926 + 0.041·|x| in V7+ coordinates). Width 6 mm in V13 (was 8, then 7).
- Rinse channels sit centred between the MB/DB and MB2/P label rows (and the mandibular equivalents), out toward each end.

**Overall footprint**
- Thickness: removed 2.33 mm of solid from each half. The thinnest web is about 2 mm, between the deepest ends of the canal wells on the two faces.
  It prints fully solid with 8 top/bottom layers.
- The shell is rebuilt as a rounded rectangle: 3.1 mm corner radius, 0.4 mm edge round.

**Branding**
- Name history: Tooth Hugger → Gutta Buddy (another product turned up under that name) → **Gutta Caddy**. Tooth Hugger was dropped because of rights.
- Side text: Inter Black with softened corners, recessed 0.6 mm. Each long side reads correctly when that edge faces you.
  Layout: "G[bag]TTA CADDY", centred. The bag sits 0.5 mm wall-to-wall from the G and the T.
- Bag U: `logo_a2.py::u_bag(cap, spread=0.85, top_shift=0.7, cone_rise=2.0)`, about 7 mm tall. Cones are about 0.45 mm at the cap end, near the minimum for a 0.4 mm nozzle.
- Vector wordmark (bag U in coral, the rest navy) in `branding/`.
- Flyer (Claude Design canvas, owned by the original account):
  https://claude.ai/artifact/GmwBbfT2CnoqE442Ymwk5d.
  It uses the V12 render, and its placeholders [YOUR WEBSITE], [YOUR EMAIL] and [YOUR PRICE] are still unfilled.
  A new account may not be able to open it. If not, rebuild a US Letter flyer using `previews/Gutta-Caddy-V13-hero-render.png` and the wordmark SVGs.

## 4. Printing notes given to the owner

- **Material:** PETG is recommended for bleach (sodium hypochlorite) exposure. PLA is fine for short contact if rinsed and dried.
  Leaking through is very unlikely, because the 2 mm web prints fully solid. PLA cannot be heat-sterilized (it softens around 55–60 °C).
  If using PETG, print the slider test in PETG too, and consider PLA as the support interface.
- **Supports:** on each body the face toward the plate has its slots open to the plate, so its rail heads need supports.
  Expect light support marks on that face's rails; clean them carefully.
- **Textured PEI:** no glue needed. The bottom face comes out matte and pebbled, which also gives the slider tops some grip.
- **Three colours (V13):** the side lettering adds colour changes on about 59 middle layers (about 90 extra swaps), so roughly 1.5–2.5 h extra and 40–80 g of purge.
  Turning on "Flush into objects' infill" helps. V12 (two colours) avoids this.
- **A1 fit:** the 4-body pinwheel covers about 183 × 183 mm on the 256 × 256 mm bed, with the prime tower in the centre gap.

## 5. Open items / next steps

1. Owner prints the **slider test** → adjust the click and retention if needed (see §3 fixes). Rail changes must keep the bump pitch and lip geometry in step with the slider.
2. Optionally **switch the files to PETG** profiles (offered, not done).
3. ~~Rename the leftover "Tooth Hugger" internal names~~ Done 2026-12-10: all print files, the template, the scripts and file names now say Gutta Caddy. The only remaining trace is the side lettering moulded into the original V3 body mesh in `originals/` (an input only; stage 2 replaces it).
4. Logo: the user approved the bag-U wordmark (V12/V13). The tooth graphic is gone.
5. Before selling: a USPTO trademark search on "Gutta Caddy", and a domain. The flyer placeholders still need filling.
6. Ideas offered but not taken: grip ribs on the slider top, colour-coded sliders per canal, a wider scale range than 18–25 mm (not confirmed whether needed).

## 6. Owner's preferences (how they like to work)

- Wants **mock-ups or previews before** branding changes go into files, and a few options to choose from.
- Gives short, iterative feedback ("closer", "slimmer", "move the T over"). Make exactly the change asked and keep everything else.
- Prefers keeping the footprint small and every feature functional. Asked for nothing to be "taken too far".
- Wants a **test print before** any full print.

## 7. Rebuilding from source

Everything is reproducible from the two original files. `source/rebuild.sh` rebuilds V13 exactly (verified 2026-12-10: rebuilt 3MF is identical to `print_files/` entry for entry).

```
sh source/rebuild.sh                          # work folder = $HOME
GC_HOME=/tmp/gc-build sh source/rebuild.sh    # or pick one
# installs: trimesh "manifold3d<4" shapely rtree scipy matplotlib pillow (manifold3d 4.x changed offset() and breaks stage 2)
```

Pipeline (all scripts read the work folder from `GC_HOME`, default your home folder; rebuild.sh sets it):
1. `build.py`, stage 1 on the original V3 mesh: raise the rail mechanism 1.3 mm (vertex move), shorten the wells, move the labels (boolean cut/fill).
   Run with `NORINSE=1`. Output is copied to `s1_*.npy`.
2. `stage2.py`, stage 2:
   - 0: fill the perimeter ring
   - 1: x-scale the scale/rail bands ×0.875
   - 2: remove 2 × 2.33 mm of thickness
   - 3: per-face width close
   - 3b: rail/slider slimming map `g()`
   - 3c: narrow and lengthen the wells, then close the 2 mm band (`WS`, `WEXT`, `BAND`)
   - 3d: move the labels out
   - 4: new shell
   - 5: side branding, which collects the white and orange inserts
   - 6: rinse channels + raised RINSE
   - 7: slot chamfers and fillets
   - 8: cone ramps
   - then trim to the shell, and move the white inserts the same way.

   Writes `navy_*`, `white_*` and `orange_*` .npy files.
3. `make_slider.py`: the V7 slider (same `g()` map as the rail, x × 0.875).
4. `pack13.py`: writes the 3-filament 3MF using the V12 3MF in `source/templates/` as the container.
   It extends every per-filament setting to 3 and sets the flush matrix and the pinwheel layout. `pack7.py` holds the shared 3MF helpers; its full run also builds the slider and test 3MFs.
5. `make_test_piece.py`: cut the one-colour slider test from the current body.
6. `render3d.py`: ray-traced mock-ups. Args: camera direction, mm per pixel, output, and optional u and v windows.
   It rotates the scene so the rays are vertical; angled rays exhaust memory in trimesh.
   `viz2.py` makes flat top views of both faces.

Coordinate notes: object coordinates are centred on the body. Z = ±5.87 are the two faces; +z is maxillary. The mandibular face reads flipped about X (y → −y).
The bodies in the 3MF have the component z offset 5.87; the flipped instances sit at z = 11.74.
`source/meshes/` holds the final V13 meshes as numpy arrays, so renders can be made without rebuilding.
