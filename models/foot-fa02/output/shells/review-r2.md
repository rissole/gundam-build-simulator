# FA-02 foot shells, part 2: independent visual review, round 2

2026-12-21. A fresh reviewer who did not see the brief, notes, source or logs.

**Scope:** FA-400 toe cap, FA-403-L inner and FA-404-L outer ankle guards, and their captive hardware (4 × S-12050, W-12 and FA-405 each). They are judged together with part 1 (soles, heel cover, upper plate), which `review-r1.md` already covers. Its findings are not repeated here, except where the toe or guards conflict with them. The LG-01 internals and calf are stand-ins and are not scored.

**Evidence:** I rendered my own views from `snapshot-09Lb.blend` (headless EEVEE, square pixels, 1600 × 1200). They are the `r_*.png` files beside this review in `/private/tmp/claude-501/s/291210374913/scratchpad/reviews/foot-09Lb/`. I also ran these checks in Blender:

- an ankle sweep over pitch ±20° and roll ±10°, about C = (0, 0, 1000), against the stand-in calf;
- a forefoot sweep of 0…30° about H;
- removal sweeps: guards ±X to 900 mm, toe cap +Z, in 20 mm steps;
- seam and penetration checks.

I also read the run's `round-2/*.png`, `triangles.csv` and the GLB header. Ref crops `ref_*.png` are in the same folder.

**References:**

- `fa02-assembled.jpg` and `fa02-armor.jpg`;
- the README's resolved list and look deltas;
- `turnaround-v3.jpg` and `three-quarter-v3.jpg`;
- the kit README and mechanical board;
- `dimensions.md`: the FA-02 shell table, attachment axes and model-settled clearances.

## Scores

| Silhouette (whole foot) | Toe cap and guard shape | Part breakup | Colour placement | Detail density | Engineering credibility | Game-asset quality |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **3** | **3** | **4** | **4** | **3** | **3** | **4** |

**Verdict: fixes first.** The toe cap and guards are correctly counted, sized, bolted and coloured, and they come off cleanly sideways. The guards' shape is the main problem:

- **Inward front returns.** Each guard carries a 400 mm inward front return that the sheets, the turnaround and the spec's "both ends open" rule don't have. It is also the feature that limits shin clearance.
- **Rounded outline.** The outline is a rounded D, not the crisp faceted tablet of the references.

The toe cap is a correct but plain flat-topped box.

## 1. Silhouette, whole foot: 3

**What works**

- The envelopes match the table:
  - toe cap X±730, Y1500…2460, Z200…600;
  - guards X710…730 walls, Y−730…950, Z600…1600.
- The toe roof falls from Z600 to Z520 into a chisel nose at Y2460. The plan corners are chamfered inward, as specified (`r_toe_q.png`).
- The 290 mm hinge channel between plate and toe stays open, and the toe sits on its own plinth. The side profile now reads as heel block, ankle mass and toe block (`r_side_outer.png`, `r_side_inner.png`).
- Each guard window (Y0/Z1000) frames the pitch-pin cap, as the look delta asks (`r_side_outer.png`).

**The difference**

- **Guards read as clamshells.** Each guard is a broad D: a long, almost arched top made of many short facets (`r_og_out.png`). The FA-02 sheets show tall, pointed hexagonal tablets with straight facets. The turnaround shows small angular tablets beside a dark hub (`ref_side_lowleg.png`, `ref_34_feet.png`). The 1680 mm length and the bolt sites at Y−600/+700 (Z720) and ±500 (Z1450) force a broad guard, so part of this is spec-bound. The rounded outline is not spec-bound.
- **Inward front returns.** A sloped flange runs 400 mm inward from each wall, X311…710, Y≈635…950, Z≈690…1485 (`r_ig_front.png`, `r_ig_in_q.png`). From the front the guard pair reads as two inward paddles beside the ankle (`r_front.png`, `r_front_ctx.png`). In the three-quarter view each reads as a hook-shaped notch (`r_q_front_outer.png`). The sheets and the turnaround have nothing like it. It also half-closes the front end that `dimensions.md` says must stay OPEN.
- **Toe cap is a box.** The roof is one flat plane with vertical side walls (`r_toe_q.png`, `r_toe_close.png`). The armour sheet shows a raised spine with sloped side facets. The turnaround three-quarter view shows a faceted roof that steps down to the ochre nose. Together with the flat upper plate (r1 §1), the foot reads as stacked lids, not as a rising faceted wedge.

## 2. Toe cap and guard shape: 3

Same causes as §1, scored per part:

- **Toe cap (3):** correct envelope and chisel, but no roof facets. It also has two small notches in the roof's rear corners, whose purpose isn't evident.
- **Guards (3):** a flat 20 mm slab with no edge facet. In the exploded view and `guard_off.jpg` it reads as cut sheet, not armour. The spec asks for 60…120 mm visual edge facets formed in the outline, and the kit Return profile shows how (80 chamfer, 155 return). The inward returns and the near-arc top are the main shape departures.

## 3. Part breakup: 4

- Exactly five shells overall. The guards are separate parts, inner and outer, and handed: only the outer one carries the K.Frame service grille.
- Each new shell has 4 S-12050 screws, 4 W-12 washers and 4 FA-405 collars, a total of 39 new objects (126 → 165).
- The guard screws sit on the four tabled lateral axes; the toe screws at X±560, Y1630/2310 on vertical axes.
- Collars and two tabs are visible on the guard's inner face (`guard_off.jpg`).

**Below 5:** the inward returns add a fold the part list doesn't describe. Otherwise the breakup matches the spec.

## 4. Colour placement: 4

What's right:

- the ochre toe band, wrapping the nose, its corner chamfers and a roughly 150 mm strip of the roof;
- a dark panel line at the ochre/ivory break;
- plain ivory guards with no ochre edge trim;
- no ochre on the guards or the plate.

This follows the look deltas. Together with the heel band it gives the turnaround's front and back read (`r_front.png`, `r_q_rear_outer.png`).

**Minor**

- **Ochre covers nearly the whole nose front.** The turnaround's front shows ochre as the lower band of the nose, with an ivory sloped facet above it (`ref_34_feet.png`). It's acceptable as is. If the toe roof gets facets (fix 4), let the top nose facet go ivory.
- **Thin black diagonal slashes** sit on both guards (two each) and on both toe-cap sides. This is the same device r1 flagged on the heel wings. They read as decals or scratches, not kit Slot recesses or 25 mm Panel lines, and they aren't in the turnaround.
- **Tiny black triangular ticks** sit on the nose's upper corner chamfers (`r_front.png`, `r_toe_close.png`). They look like stray K.Gap slivers.
- **Window reveal.** It is an ivory cut edge. A dark reveal would make it frame the hub the way the turnaround's dark round hub reads.

## 5. Detail density: 3

**Toe cap:** 4 wells, 1 panel line at the paint break, 1 slash per side. The roof field, about 1460 × 900, is bare.

**Guards:** each is about 1.4 m² of exposed face, the largest visible surfaces on the foot. Each has 4 wells and 2 slashes; the outer guard adds one grille (`r_og_out.png`). There are no facet breaks or panel lines on the face.

The turnaround shows these plates with seam lines along their facets and short slot recesses. Combined with r1's sparse plate, the foot's whole ivory surface is under-detailed against a sole that holds most of the triangles: the 5 shells total about 16.9k, the sole parts about 50k.

## 6. Engineering credibility: 3

**Credible**

- **Guard fixings:** four captive M12 per guard on the tabled lateral axes, (Y,Z) = (−600, 720), (700, 720), (−500, 1450), (500, 1450). Each has a washer under the head and a collar on the inside. The receivers meet the FA-103 cradle; the bosses seat about 2 mm into it, which reads as contact.
- **Guard/plate seam:** 4.2 mm clearance with no overlap. The guard walls stand above the plate, as the resolved list requires.
- **Removal:** both guards withdraw ±X for 900 mm with no contact.
- **Ankle motion:** clear at every pitch/roll corner. The minimum is 35.7 mm at pitch +20° with roll ±10°, against the stand-in shin plate (`r_pitch20_roll10.png`).
- **Forefoot:** clear of the plate by ≥147 mm through 0…30°.

**The difference**

- **The returns set the ankle clearance.** At pitch +20° the closest points are the tops of the inward returns, at (±348…432, 635, 1468…1485). The walls alone clear by 76.8 mm (pitch +20°, roll ±10°) and 197.5 mm (pitch +20°, roll 0); the returns cut that to 35.7 and 46.4. That margin is against a stand-in calf that will change.
- **Toe cap fit.** At rest, the nose's inner skin sits on the FA-104-A/B rail ends and the FA-105 front at Y2440, overlapping by up to about 9 mm. The roof underside also dips into the rail tops toward the front. In the +Z lift sweep the cap still touches the rails, the FA-105 and the nut plates for the first 220–240 mm, so the removal path is not demonstrably clear.

## 7. Game-asset quality: 4

- **Budget:** 165 objects and 84,652 triangles on 17 meshes, with the hardware instanced. Toe 2,960, guards 2,852 and 3,064 triangles.
- **Kit contract:** kit materials only. Every primitive carries POSITION, NORMAL, COLOR_0 and TEXCOORD_0.

**Below 5: bent custom normals.** All three new shells have custom split normals. About 60% of their corners deviate more than 5° from the face normal, up to about 35°. On the large flat guard faces and the toe roof this shows as soft diagonal light and dark wedges running from the corners and wells (`r_og_out.png`, `r_ig_in_q.png`, `r_toe_q.png`). It is the same family of artefact r1 found on the carriers.

## Conflicts with the r1 fixes

- **Plate edge facets (r1 fix 2)** would open a visible wedge under the guard walls. The guards sit on the plate's top edge at Z≈700 along Y−500…870 with only 4.2 mm clearance. Either keep the plate's edge square under the guard footprint, or drop the guard's lower edge to follow the new facet with about 5 mm clearance.
- **Lower skirt forward of Y870 (r1 fix 3):** no conflict, because the guards stay above the plate there.
- **Heel U-notch:** no conflict. The guards clear the heel cover by 56.6 mm.

## Fix list for round 3, at most 10 lines for the brief

1. Guards: delete the 400 mm inward front returns (X311–710). At most keep a kit Return of 155 mm or less. This reopens the front end and lifts shin clearance from 36 to 77 mm at pitch +20°, roll ±10°.
2. Guards: redraw the outline as 6–7 straight facets: a near-vertical rear edge, a peaked crown at about Y−150…+150 / Z1600, and a long straight front slope. No near-arc. Keep the 4 bolt sites and the 400 × 360 window at Y0/Z1000.
3. Guards: add a 60–120 mm chamfer facet band round the outer-face perimeter (kit Return profile), and a dark K.Gap reveal in the window so it frames the hub.
4. Toe cap: facet the roof, with a centre crease and sloped side facets 120–150 mm wide stepping down to the nose. Match r1's plate facets so plate and toe read as one rising wedge.
5. Toe and guards: replace the thin black diagonal slashes with kit Slot recesses (92 × 460) or 25 mm Panel lines. Remove the small black ticks on the nose's corner chamfers.
6. Toe fit: give at least 5 mm clearance between the nose and roof underside and the FA-104 rail tops and ends and the FA-105 front (now coincident at Y2440, with up to 9 mm overlap). Then re-check that the +Z lift is clear.
7. Detail: give each guard 1–2 panel lines along its facet breaks, and each toe side one slot. Keep exactly 4 wells per shell. Take the triangles from the sole budget if needed.
8. Normals: give flat faces their face normals (weighted normals, keep sharp), and soften only the narrow chamfer facets. This removes the gradient wedges on the guards and the toe roof.
9. Coordinate with r1 fix 2: under the guard footprint (Y−500…870), keep the plate edge square, or lower the guard's bottom edge to follow the plate facet with a 5 mm gap. No visible wedge.
