# FA-02 foot shells, part 1: independent visual review, round 1

2026-12-21. A fresh reviewer who did not see the brief, notes, source or logs.

**Scope:** FA-300/301 sole carriers, six FA-302/303/304 grip pads, FA-402 heel cover and FA-401-L upper plate, with their hardware. The toe cap and guards come in the next run, and the LG-01 internals are a stand-in, so neither is scored.

**Evidence:** I rendered my own views from the snapshot `snapshot.blend` (headless EEVEE, square pixels). The files are `r_*.png` beside this review, in `/private/tmp/claude-501/s/291210374913/scratchpad/reviews/foot-09La/`. I also read the run's `output/shells/round-1/*.png` and the GLB header.

**References:** `fa02-assembled.jpg`, `fa02-armor.jpg`, the look deltas in the images README, `turnaround-v3.jpg`, the kit mechanical board and README, `dimensions.md` (FA-02 table and shell rules), `build-design.md` and `leg-holder-and-gantry-grip.md`.

## Scores

| Silhouette | Part breakup | Colour placement | Detail density | Engineering credibility | Game-asset quality |
| :-: | :-: | :-: | :-: | :-: | :-: |
| **3** | **4** | **4** | **3** | **4** | **4** |

**Verdict: fixes first.** The sole system is good enough to accept now. Silhouette and detail density score 3, and the cause is the upper plate plus one missing look delta on the heel cover.

## 1. Silhouette: 3

**What works**

- The sole reads as the continuous dark plinth the look deltas ask for (`r_side_outer.png`, `r_rear.png`).
- The heel cover is compact (Y−900…−500, Z200…600) and is not a copy of the front plate. Its chamfered top corners give the faceted rear read of the turnaround's back view.
- The envelopes match the table: plate X±730, Y−500…1210, top at Z700; carriers and pads within 1 mm of their tabled extents.

**The difference**

- **Upper plate is a flat lid.** In `r_side_outer.png` and `r_side_outer_ctx.png` it is a flat-topped lid with vertical skirts. Both FA-02 sheets and the turnaround side view show the instep as a raised, faceted wedge: a crease along the top, sloped side facets, and a nose that steps down toward the toe cap.
- **Large dark band on the side.** The skirt stops at Z467. In context, about 260 mm of dark rail shows between the skirt and the carrier along the whole plate length (`r_side_outer_ctx.png`, `r_q_rear_inner_ctx.png`). The whole foot reads as a white lid on a dark box. On the sheets, the shells come down almost to the plinth.
- **No U-notch in the heel cover.** The look deltas ask for a U-notch in the heel cover's top edge where the shin passes. The top edge is straight (`r_rear.png`, `r_heel_close.png`).

The flat Z700 top and the 20 mm skin are set by the tables, so part of this is spec-bound. However, the rule is "shape from the traced views, size from the tables", and facets inside the envelope are allowed.

**Fix**

1. **Heel cover:** cut a centred U-notch into the rear top edge, about 400 wide × 100–120 deep, with chamfered corners. The red bar stays below it. This is required.
2. **Upper plate facets:** stay inside X±730 / Z≤700.
   - Turn the top-to-skirt edges into sloped facet bands about 120–150 mm wide.
   - Add a shallow crease or ridge along the solid front field (Y550…1210).
   - Step the front edge down toward Y1210, so the plate leads into the toe cap instead of ending as a slab.
3. **Skirt depth:** forward of the guard zone (about Y870…1210), lower the skirt toward the carrier, around Z240–300, where the rail's outboard features allow it. Shells may cover the jaw faces, because they go on after the jaws open.
   - Check the clearance to the rail's outboard details first (the LG-01 rail reaches X±715).
   - If the skirt can't go lower, record it as an open design question rather than forcing it.

## 2. Part breakup: 4

Counts match the spec exactly: 2 carriers, 6 pads, 24 FA-305 sleeves, 24 H-24120 pad bolts and 10 H-24070 carrier bolts (6 rear + 4 forefoot). Each pad gets 4 bolts.

Each shell has:

- 4 × S-12050 screws;
- 4 × W-12 washers;
- 4 × FA-405 collars;
- two locating tabs on the inside face, visible in `r_front.png`.

Pad pairs are interchangeable copies, and FA-401-L is handed by its outer actuator relief (`r_top.png`).

The plate geometry follows the resolved list:

- the rear-open notch is X±590 back to Y550;
- the relief cuts right through at X−620…−450, Y550…870, open into the notch;
- there are three edge relief slots per side.

**Below 5:** the pad tread runs fore-aft (`underside.jpg`), while the armour sheet's ribs read transverse. Transverse ribs would also grip better in the walking direction. This is optional.

## 3. Colour placement: 4

What's right:

- ivory shells;
- the ochre band across the heel cover's lower rear face, wrapping only onto the corner chamfers;
- the red caution bar centred above the band;
- gunmetal carriers and a rubber plinth;
- no ochre on the upper plate.

This matches the look deltas and the turnaround's back view (`r_rear.png`, `heel_rear.jpg`).

**Minor fixes**

- **Wells straddle the paint line.** The two lower heel wells sit on the ochre/ivory boundary, and the ochre is clipped around each well rim (`r_heel_close.png`). Lower the band's top edge below the wells, or raise the wells, so each well sits in one colour.
- **Ochre on the inside face.** The band is also painted on the heel cover's inner face (`r_front.png`). Make the inside face ivory or primer; paint on a hidden face is wrong and catches the eye when the cover is exploded.
- **Dark rhombus inset on the plate's outer skirt** (`r_side_outer.png`). It is not in the turnaround, and it reads as the hatch-like detail the resolved list forbids ("no hatch on the upper plate"). Remove it, or replace it with a kit panel line or slot.
- **Diagonal black slash on each heel side wing.** It is not in the turnaround. Drop it, or make it a real kit panel line.

## 4. Detail density: 3

**Good**

- **Pads:** the densest and best parts. They have tread grooves interrupted around raised bosses, counterbored corner bolts and two chamfered oblong twist-lock bores each (`r_bore_close.png`, `pad_off.jpg`).
- **Heel cover:** adequate, with chamfers, 4 wells, the bar and the band.

**The difference**

- **Upper plate is sparse.** It is the largest exposed surface in this run, about 1460 × 1710, and carries only 4 wells, 2 long dark slots, 2 small red tick marks and the rhombus (`r_plate_close.png`, `r_plate_rear_notch.png`). The front field is one flat plane. The 20 mm edges read as sheet metal, not armour.
- **Exposed triangles are skewed.** The two exposed shells have 13.2k triangles between them (plate 6.9k, heel 6.3k with hardware), against 54.7k on the sole parts. The turnaround's shells show seam lines, short slot recesses and facet breaks at this scale.

**Fix**

- Add 2–3 kit Panel line runs across the front field and one along each skirt. These can be the crease lines from §1.
- Add one or two kit Slot recesses on the skirt where the rhombus was.
- Give the visible edges a kit Return or chamfer profile, so the 20 mm skin reads thicker without growing the envelope.
- Keep exactly 4 wells per shell.

## 5. Engineering credibility: 4

**Credible**

- **Pad bolts:** M24 × 120 heads sit in pad counterbores, with washer then sleeve (Z64…140), and thread up through the carrier.
- **Carrier bolts:** M24 × 70 heads sit in carrier counterbores under the pads, which matches "carrier bolts sit under the pads". They stand ≈38 mm proud, into the rail floor.
- **Captive screws:** the stacks are correct. The plate screw head sits on its washer at Z691, with the collar on the inside face. The heel cover is the same along Y.
- **Twist-lock bores:** two per pad, as the holder doc requests. They have lead-in chamfers and sit on bosses clear of the tread and the corner bolts, so a pallet twist lock has a solid land.
- **Spigots and hang lips** are present, and the relief cuts are honest through-cuts.

**Below 5:** the skirt-to-rail relationship in §1 (open band, clearance unverified), and the paint across the wells.

## 6. Game-asset quality: 4

- **Budget:** 126 objects and 67,874 triangles, within budget.
- **Instancing:** the GLB instances well, with 126 nodes on 14 meshes.
- **Kit contract:** it uses only kit materials (K.Frame / Gap / Rubber / Ivory / Red / Ochre / Steel). Every mesh carries COLOR_0 and TEXCOORD_0.

**The difference**

- **Shading artefacts on the carrier tops.** Diagonal light and dark wedges fan out from the bolt bosses on both carrier top faces (`r_q_front_outer.png`, `r_plate_rear_notch.png`, `mount_close.jpg`). These are smoothing artefacts from long triangles. Fix the normals with sharp edges or weighted normals on the flat faces, or re-triangulate around the bosses. Carriers are hidden when assembled but exposed during the S9 build.
- **Budget skew.** As noted in §4, triangles are skewed toward the sole. Moving 2–4k triangles into the upper plate's facets costs nothing overall.

## Fix list for round 2, in priority order

1. **Heel cover:** add the U-notch in the top edge (look delta).
2. **Upper plate silhouette:** add facet bands, a crease and a stepped nose inside the Z700 envelope. Lower the skirt forward of the guards if the rail clearance allows; otherwise record it as an open question.
3. **Upper plate surface:** remove the rhombus, add kit panel lines and slots, and an edge return.
4. **Carriers:** fix the top-face shading wedges.
5. **Paint:**
   - keep the heel's lower wells out of the band edge;
   - no ochre on the inside face;
   - drop or justify the slash on the heel side wings.
6. **Optional:** run the pad tread ribs transverse.

The sole system (carriers, pads, sleeves, bolts, twist-lock bores) needs no rework, apart from fix 4.
