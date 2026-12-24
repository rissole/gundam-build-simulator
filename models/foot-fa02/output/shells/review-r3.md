# FA-02 foot armour, whole set: independent visual review, round 3

2026-12-21. A fresh reviewer who did not see the brief, notes, source or logs.

**Scope:** all five FA-02 shells and their hardware, after Astra run 09Lc (commit 1b96656):

- FA-400 toe cap, FA-401-L upper plate, FA-402 heel cover;
- FA-403-L / FA-404-L guards;
- the sole carriers and pads, for the round-1 carrier fix.

The LG-01 internals and calf are stand-ins and are not scored.

**Evidence:** I rendered my own views headless from `models/foot-fa02/foot-fa02.blend` (EEVEE, square pixels, 1600 × 1200). They are the `r_*.png` files beside this review in `/private/tmp/claude-501/s/291210374913/scratchpad/reviews/foot-09Lc/`. I also re-ran my round-2 checks in Blender (ankle sweep, forefoot sweep, removal sweeps, seam, envelope and normals), and read `round-3/*.png`, `triangles.csv` and the GLB header.

**References:** the same as rounds 1 and 2: FA-02 sheets, look deltas and resolved list, turnaround v3, three-quarter v3, kit board and README, and `dimensions.md`.

## Scores

| Silhouette (whole foot) | Shell shape | Part breakup | Colour placement | Detail density | Engineering credibility | Game-asset quality |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **4** | **4** | **4** | **4** | **4** | **4** | **4** |

**Verdict: accept for the look demo at 4.** Every round-1 and round-2 fix landed, or landed well enough to read correctly. The foot now reads as a faceted armour set:

- a heel block with a notch, bar and band;
- an upper plate with a stepped nose and a front fender;
- crisp hexagonal guards with framed windows;
- a faceted toe whose roof rises to meet the plate's nose.

All the clearances I measured are positive. The remaining items are polish (list at the end) and none blocks the demo. The guards are still broad and the plate still sits high over a dark rail band along the guard zone. Both are set by the tables and the bolt sites, not by the modelling.

## Round-2 fixes (toe cap and guards)

| # | Fix | Result |
| - | --- | --- |
| 1 | Delete the 400 mm inward returns | **Landed.** The guard walls are plain; the innermost geometry is the collars and lands at X672. Minimum ankle clearance over pitch ±20° / roll ±10° is now 78.6 mm (was 35.7), at pitch −20° with roll ±10° against the stand-in calf side shells. This agrees with the run's 77.43 mm. |
| 2 | Straight-facet outline | **Landed.** Crown, near-vertical rear edge with a top-rear chamfer, and a long straight front slope (`r_side_outer.png`, `r_guard_close.png`). The bolt sites and the window at Y0/Z1000 are unchanged. A small front nub reaches Y980, 30 mm past the tabled 950. |
| 3 | Perimeter facet band, dark window reveal | **Landed.** The window has a dark reveal and now frames the pitch hub, as the look delta asks. The perimeter facets read softly, along the front slope and rear edge. |
| 4 | Faceted toe roof as one wedge with the plate | **Landed.** There is a centre crease with side facets, and the roof rises from Z548 at the nose to Z619 at Y1500. It meets the plate's stepped nose (about Z620 at Y1210), so plate and toe now read as one rising line. The ridge is 19 mm above the tabled Z600 at Y1500. The roof also overhangs the full-width side walls by about 140 mm (walls start at Y1639), which reads as a small visor lip in side view (`r_toe_side.png`). |
| 5 | Slashes become kit slots or panel lines; nose ticks removed | **Landed.** The guards have panel lines on their facet breaks, each toe side has a clipped-corner slot, and the ticks are gone. |
| 6 | Toe fit and lift | **Landed.** The toe's +Z lift is clear over 900 mm in 20 mm steps (round 2: contact for 240 mm). Forefoot rotation clears the plate by ≥134 mm through 0–30°. |
| 7 | Detail on guards and toe | **Landed.** Panel lines, reveals and slots, with exactly 4 wells per shell. |
| 8 | Face normals on flat faces | **Landed on the guards and toe.** Large-face bend is now ≤5.6° on the guards and ≤3.3° on the toe, and the guard faces no longer show wedges. **Not landed on the plate and heel**: the plate is bent up to 25.8° over 79% of its large-face area, the heel up to 33°. |
| 9 | Plate edge under the guards | **Landed.** The guard/plate seam is 4.3 mm with no overlap, and there is no visible wedge gap (`r_side_outer.png`, `r_guard_close.png`). |

## Round-1 fixes (soles, heel, upper plate)

| # | Fix | Result |
| - | --- | --- |
| 1 | Heel U-notch | **Landed.** The notch is centred and chamfered, about 430 wide × 75 deep (`r_heel_close.png`, `r_heel_top.png`). That's a little shallower than the 100–120 asked, but it reads. |
| 2 | Plate facets, crease, stepped nose; skirt lowered forward | **Landed.** Edge facets, two top panel lines and a stepped-down nose. The skirt now drops to Z256 over Y941–1210 (`r_plate_only_side.png`). **New defect:** an 18 mm through-slit runs up that fender at Y1136–1154, from Z256 to about Z675. It splits off a thin front strip that reads detached (`r_plate_front.png`, `r_plate_only_side.png`). |
| 3 | Rhombus removed; panel lines and slots; edge return | **Landed.** The rhombus is gone, replaced by a clipped slot and a stepped panel line on each skirt. |
| 4 | Carrier shading wedges | **Mostly landed.** Bent large-face area dropped from 84% to 20%. Faint streaks remain round the forefoot-carrier bosses (`r_carriers_q.png`). |
| 5 | Paint: wells clear of the band, inside face ivory, no wing slash | **Landed.** All 4 heel wells sit in ivory, the inside face is ivory (`r_heel_inside.png`), and the side wings are plain. **New defect:** a dotted diagonal wear streak runs from the bar's right end to the lower-right well and reads as a scratch (`r_heel_close.png`). |
| 6 | Transverse tread (optional) | **Landed.** The pad ribs now run across the foot (`r_underside.png`). |

## Scores in brief

1. **Silhouette: 4.** The whole profile now steps heel → guard mass → plate nose → toe, with crisp guard facets (`r_side_outer.png`, `r_q_front_outer.png`). It is still below 5 because of the spec-bound items above.
2. **Shell shape: 4.** All five shells are deliberate and faceted. Below 5 because of the fender slit, the toe visor lip and two small envelope breaches.
3. **Part breakup: 4.** Five shells, each with 4 S-12050, 4 W-12, 4 FA-405 and two tabs (165 objects). One regression: the outer guard lost its service grille and is now a mirror twin of the inner guard. The spec asks for "outer service details" on FA-404.
4. **Colour placement: 4.** Toe ochre band, heel band with the red bar above, plain guards, no ochre on guards or plate. Below 5:
   - the wear streak on the heel;
   - a heavy edge-wear mask on the new sharp edges: dashed rows of specks on the toe-nose chamfer, a chipped plate front edge (`r_toe_close.png`, `r_plate_front.png`);
   - the heel band is now a roughly 60 mm trim stripe, forced by keeping the wells at Z300 out of it. The turnaround's band is wider.
5. **Detail density: 4.** The ivory now carries slots, panel lines on the facet breaks, reveals and the notch. That is sparse but deliberate, as the spec asks.
6. **Engineering credibility: 4.** Measured:
   - ankle sweep ≥78.6 mm;
   - guard ±X and toe +Z removals clear;
   - heel −Y removal clear;
   - seams 4.3 mm (guard/plate) and 36.8 mm (guard/heel).

   The plate's +Z lift still touches the LG-01 pitch actuator stand-in and both FA-208 pin caps. This is unchanged from round 1, and the rear-rail contact from round 1 is gone. The run records these as stand-in items for the structure runs. One is spec-level, not stand-in: the caps reach X595, but the rear-open notch is X±590.
7. **Game-asset quality: 4.**
   - **Budget:** 165 nodes, 17 meshes, 87,832 triangles.
   - **Kit contract:** kit materials only. Every primitive carries POSITION, NORMAL, COLOR_0 and TEXCOORD_0.
   - **Below 5:** the plate and heel normals.

## Polish list, not blocking the demo (at most 8 lines for a brief)

1. Plate fender: close the 18 mm through-slit at Y1136–1154 (Z256–675). If it is a clearance, pocket it from the inside so the outer face stays whole.
2. Heel: remove the dotted diagonal wear streak between the red bar and the lower-right well.
3. Normals: give the plate and heel large flat faces face normals, as was done for the guards and toe (plate now ≤26°, heel ≤33°).
4. Envelope: trim the toe ridge to Z600 at Y1500 (now 619) and the guard front nub to Y950 (now 980), or record the table change.
5. Outer guard: restore one outer service detail (kit Vent or Service) so FA-404 differs from FA-403, per spec.
6. Edge wear: lighten the edge-wear mask on new sharp edges. The toe-nose chamfer shows dashed speck rows and the plate front edge is heavily chipped.
7. Structure-run note, not a shell change: the FA-208 pitch caps reach X595 against the plate notch at X±590. Resolve it in the structure run or the table.
