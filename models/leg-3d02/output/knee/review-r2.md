# Independent visual review: LG-01-3D-02 left knee (round 5) and left thigh armour (round 10)

Reviewer: fresh agent standing in for the designer. I didn't read NOTES.md, src/, work/, earlier reviews or logs.

**What I looked at**
- References: LG-01 assembled, armour and structure sheets (v3), plus the README's known drawing errors. Turnaround, three-quarter and style sheet (v3). Legs table in `design/proportions.md`.
- Evidence: `models/leg-3d02/output/knee/round-5/*` and `models/leg-3d02/output/detail/round-10/*`.
- My own headless renders of `leg-3d02.blend` (EEVEE, square pixels, neutral grey world, sun plus two area lights). They are in this folder: `r_knee_front_outer.png`, `r_knee_outer.png`, `r_knee_rear_outer.png`, `r_knee_inner_front.png`, `r_guard_close.png`, `r_thigh_34.png`, `r_thigh_rear34.png`, `r_thigh_top.png`, `r_low_hangar.png` and `crop_dashes.png`.

**Measured in the .blend**
- Thigh armour: X −1.15…+1.00 (2.15 m), Y ±1.0 (2.0 m), Z 5.73–8.54.
- Knee assembly: 1.66 m wide.
- Kneecap LG-300: 0.80 W × 0.57 D × 1.24 H.
- Guards LG-320/325: 0.34 × 0.66 × 1.09, about 1.9k faces, manifold.

All of these agree with the proportions table (thigh max 2.15 × 2.00, mostly outward). They also agree with the sheet once its anisotropy is removed: the cap is about 0.72–0.85 m wide and about 1.26 m tall on the sheet.

---

## Knee

### LG-300 kneecap and LG-310 bracket

| Criterion | Score | Evidence |
|---|---|---|
| Silhouette/proportions | 4 | Inverted-trapezoid "coffin" cap with ivory side returns, sized as drawn. It projects about 0.3 m ahead of the thigh front in side view; the concept has it about flush to slightly proud. |
| Plate breakup | 4 | Ochre front face with an ivory chamfer surround matches sheet and turnaround. The face is nearly one flat plane with only a faint mid fold. The concept cap is visibly faceted, with an upper plane, a lower plane and a recessed tip. |
| Colour placement | 4 | Right place and proportion. The ochre renders tan/peach: #C88A4A–#CF9658 sampled in neutral light, against style #D4861D. That is slightly desaturated but acceptable. |
| Detail density/placement | 4 | Four corner bolts and a small lamp/latch at the tip. Restrained and correct for a kneecap. |
| Signature details | 4 | Reads as THE ochre knee from the turnaround at every distance (`r_low_hangar.png`, `r_thigh_34.png`). |
| Construction credibility | 4 | Real thickness and side returns. The bracket is visible behind it and there is a clear shadow gap to the thigh. |
| Rendering quality | 4 | Clean. |

**Optional polish, not blocking:** sharpen the horizontal facet break across the ochre face, about 40% down, so the upper and lower planes read as on the sheet.

### LG-320-L / LG-325-L side (bearing) guards

| Criterion | Score | Evidence |
|---|---|---|
| Silhouette/proportions | **2** | The sheet and turnaround side views show a neat, tall, faceted plate behind and beside the drum with straight chamfered edges. Round 5's guard is a C-shaped clamp around the bearing cover. Its top and bottom "horns" have lumpy, crushed-looking outlines (`side.png`, `guards.jpg` bottom row, `r_guard_close.png`, `exploded.png`, `mounts.jpg`). Round 3's plain rectangular guard (`guards.jpg` top row) was closer to the concept. |
| Plate breakup | **2** | There are no clear plate faces or edge chamfers. The surface breaks into many small random facets. |
| Colour placement | 4 | Ivory plate over gunmetal, correct. |
| Detail density/placement | 3 | Two bolts per guard, and well placed. But the lumpy geometry reads as damage rather than detail. |
| Signature details | **2** | From the side the knee is drum plus guard plus kneecap. The guard is half of that read, and here it looks broken. |
| Construction credibility | **2** | The locating tabs and retained screws are sensible (`mounts.jpg`). But the part doesn't read as a stamped or machined armour plate: no constant wall, irregular returns, horns that look like crumpled sheet. |
| Rendering quality | **2** | Shading across the random facets looks like a failed remesh/decimate or a boolean gone wrong. It's visible at gameplay distance (`r_knee_rear_outer.png`, `r_thigh_34.png`). |

- **Difference:** the outline and surface of both guards look crumpled. The shape doesn't match the drawn plate.
- **Where:** upper and lower lobes of LG-320-L (outer) and LG-325-L (inner), above and below the bearing cover. The inner one is just as bad (`r_knee_inner_front.png`).
- **Fix:**
  1. Rebuild both guards as clean low-poly faceted plates: a 6–8 sided outline, a constant 60–100 mm chamfer and a constant wall with a visible return.
  2. Cut a circular relief for the LG-330 cover, or seat the cover on the plate as in the armour sheet.
  3. Keep the round-5 mounting tabs and screws.
  4. If a C shape is needed for flex clearance, make the horns straight chamfered segments, not freeform.

  Round 3's guard is a better starting point than round 5's.

### LG-330 bearing covers

| Criterion | Score | Evidence |
|---|---|---|
| Silhouette | 4 | Large round gunmetal covers at the axle ends, as in the side views. |
| Plate breakup | 4 | Outer ring, inner disc and hex boss. |
| Colour | 4 | Gunmetal. |
| Detail | 4 | Bolt circle and hex boss. Close-up `cap.png` shows inner retained screws. |
| Signature | 4 | The concept's axle nut is a raised hex. The model's hex is a shallow engraved outline and reads as a chevron at grazing angles (`r_knee_inner_front.png`, `r_knee_rear_outer.png`). This is minor. |
| Construction | 4 | Credible. |
| Rendering | 4 | Clean. |

**Optional:** raise the hex as a proud boss about 40–60 mm high.

### Joint, fork, stops, mounts, knee cylinders (LG-340/345/346) and hardware

| Criterion | Score | Evidence |
|---|---|---|
| Silhouette | 4 | The rear view matches the sheet's back view: two cylinders flanking a central drum. The cylinders run thigh to shin, per the known drawing error, which is correct. |
| Plate breakup | 4 | Blocky fork plates with bolted lugs; the vents on the fork read well. |
| Colour | 3 | The concept shows polished chrome rods with dark barrels (back view, structure close-up). The model's rods are matte pale blue-grey, plastic-looking (`r_knee_rear_outer.png`, `back.png`). |
| Detail | 4 | Rod eyes, clevises, retained bolts and hose runs. Proportionate. |
| Signature | 4 | Present. |
| Construction | 4 | Mounts, pins and clevises are credible. In flex the cap rides with the shin and clears (`flex.png`). |
| Rendering | 3 | The rods look like plastic. |

- **Difference:** rod finish.
- **Where:** LG-340 rods.
- **Fix:** use a polished steel/chrome material on the rods (metallic about 1, roughness about 0.15–0.25). Keep the barrels gunmetal.

### Knee: whole

| Silhouette | Breakup | Colour | Detail | Signature | Construction | Rendering |
|---|---|---|---|---|---|---|
| 3 | 3 | 4 | 4 | 3 | 3 | 3 |

- Front and rear read well against the concept: ochre cap, flanking drums, cylinders behind.
- The side view, the knee's most characteristic view in the turnaround, is undermined by the crumpled guards. That alone pulls silhouette, breakup, signature, construction and rendering to 3.
- Rebuilding the guards and changing the rod material would lift the whole knee to 4 across the board.

---

## Thigh armour (LG-200 front, LG-210-L outer, LG-215-L inner, LG-220-L / LG-225-L rear covers)

| Criterion | Score | Evidence |
|---|---|---|
| Silhouette/proportions | 4 | The outline check against the sheet scores IoU 0.887/0.883/0.884 (front/side/back), with deliberate outward widening per the 2026-12-20 table. Hexagonal front, taper to the knee and heavy mass match the turnaround thigh. In side view the top is cut flat about 0.65 m below the ball centre and is open; the sheet chamfers the top in toward the ball. That is acceptable only because the hip skirt covers it (see construction). |
| Plate breakup | 4 | The five plates match the armour sheet one for one. The rear covers flank the dark central channel as in the back view. The front plate lacks the sheet's inset border panel line (the raised inner field on LG-200), so the front reads slightly blank at mid-distance. |
| Colour placement | **3** | The ochre is undersized. The armour/assembled sheets give LG-210 a chunky ochre chamfer block at the top-front corner, about 0.5 m, plus a sliver at the lower rear seam. The model has a small bent tab about 0.3 m long and a small triangle (`r_thigh_34.png`, `side.png`). The ivory renders near neutral (#BDB8B4 against the turnaround's warm #AB9D92 and style #D2C8BC), so it reads cool/white beside the reference. |
| Detail density/placement | 4 | Dark slots on the front and outer faces, a caution plate with latch, the "01" hatch with ochre grab rail, rear-cover slots and small bolt groups. Matches the style guide's spacing. |
| Signature details | 4 | Slots, caution bar and red stencil marks all present and correctly placed. |
| Construction credibility | **3** | Plates have thickness, returns and shadow gaps. Three problems: (a) the open top shows thin raw wall edges, and the inner/rear plates stick up unevenly above the others (`r_thigh_top.png`, `rear.png`, `side.png` top right); (b) a square notch cut through the bottom rear of LG-210, with a grey block behind it (the grip/socket), reads as a missing chunk of armour (`rear.png`, `r_thigh_rear34.png`); (c) a raw black box at the bottom of the outer side breaks the plate edge in side view (`side.png`, `hero.png`). Some bolt wells render empty, white with no bolt head (`socket.png`, `crop_dashes.png`). |
| Rendering quality | **3** | Facet edges and panel lines on LG-200's upper chamfers render as broken dashed dark lines, like stitching, rather than continuous 25 mm panel lines or edge wear (`crop_dashes.png`, `hero.png`, `r_thigh_top.png`). The ivory surface reads slightly papery and flat. |

Fixes for every score below 4:
- **Colour:**
  1. Enlarge the LG-210 top-front ochre corner to a real chamfered corner cap, about 0.45–0.6 m along the edge, as drawn.
  2. Keep the lower-rear sliver.
  3. Warm the ivory base towards #D2C8BC (more red/yellow, less blue).
  4. Don't add ochre anywhere else; the turnaround's front thigh is plain.
- **Construction:**
  1. Close or tidy the top. Bring all five plates to one consistent top line, or add a chamfer and return so no raw single wall shows from the gantry.
  2. Trim the stray inner-plate flap.
  3. Make the LG-210 grip socket a framed, flush, recessed pocket with a gunmetal liner and chamfered lip, not an open notch through the plate.
  4. Shroud or recess the black side box.
  5. Put bolt heads in every bolt well.
- **Rendering:** fix the dashed seam lines, either by making the panel-line geometry continuous or by fixing the edge-wear mask or z-fighting causing the breaks. Add the inset border line on LG-200.

### Thigh: whole

| Silhouette | Breakup | Colour | Detail | Signature | Construction | Rendering |
|---|---|---|---|---|---|---|
| 4 | 4 | 3 | 4 | 4 | 3 | 3 |

---

## Family read with the turnaround

- **Thigh:** yes. It reads as the turnaround's thigh: palette, large chamfered ivory facets, dark slots, red caution bars, gunmetal gaps.
- **Kneecap, bearing covers and joint:** yes. They match the ochre-knee / gunmetal-drum language.
- **Side guards:** no. They break the family. Every other plate is crisp and faceted, while these look crumpled.
- **Colour drift:** the ivory runs cooler and the ochre slightly tan compared with the reference, so next to the turnaround the leg looks a little bleached.

## Verdicts

| Part | Verdict |
|---|---|
| LG-300 kneecap + LG-310 bracket | **Ready for the game** (optional facet polish) |
| LG-320-L / LG-325-L side guards | **Fixes first:** rebuild as clean faceted plates |
| LG-330 bearing covers | **Ready** (optional raised hex boss) |
| Joint, fork, stops, mounts, cylinders, hardware | **Ready**, after a small material fix to chrome rods |
| Knee as a whole | **Fixes first** (guards) |
| Thigh armour as a whole | **Fixes first** (small): top edge tidy, LG-210 notch → framed pocket, dashed seam lines, larger ochre corner, warmer ivory, bolt heads in all wells |
