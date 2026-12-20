# Independent visual review: LG-01-3D-02 left calf armour (look-first, round 2)

Reviewer: a fresh agent standing in for the designer. I didn't open NOTES.md, src/, work/, briefs or logs, and didn't use the packed trace masks.

**What I looked at**
- Evidence: `output/calf-armour/round-2/*` and the GLB `leg-3d02-calf-armour.glb`.
  - The GLB matches the snapshot: 63 meshes, 171,612 triangles, bounds X ±1.003, Y −1.770…+0.620, Z 1.65–4.60.
  - It uses K.* materials only.
- References: LG-01 sheets v3 and their known errors, turnaround v3 and its style guide, the kit README, `shin-and-calf.md` and `build-design.md` (Q6, R2), the holder doc's approved look items, the components CSVs, and `knee/review-r4.md`.
- Renders: my own headless EEVEE renders of `snapshot.blend`, all in this folder.
  - Square pixels forced. The scene was 260×863 at 1.0 aspect when I opened it.
  - Neutral grey world, a sun and three area lights.
  - Scripts are in `tools/`.

**Measured in the snapshot**
- **Envelope:** 2.00 m wide at Z3.1–4.0 and 2.39 m deep. Both match the 2026-12-20 proportions (about 2.00 and 2.40).
- **Lowest band:** inside the ankle-guard table at every station I sliced, e.g. half-width 0.387 at Z1.651 against ≤ 0.401, and 0.747 at Z2.05 against 0.75.
- **Rear:** LG-420 reaches Y −1.739 and LG-430 reaches **Y −1.770**, 20 mm past the coarse Y −1.75 that the workshop settled on (R2).
- **Mesh:** every calf mesh is closed and manifold, with flat shading and no modifiers.
- **Visible colour share on the calf armour:** flat-emission ID renders from 10 views (4 orthographic, 4 three-quarter, floor, gantry).
  - Ochre is **10.0%** overall, 7.2–11.4% per view, so inside 7–12%.
  - Ivory 79%, K.Frame 4.7%, K.Gap 4.9%.
  - The stand-in bronze nozzle lining (context) adds 10–16% warm orange in rear views.
- **Pad window (LG-410-L):** I cast rays along +X.
  - The aperture is Y −0.16…+0.16, Z 2.66–2.94. It frames the X −0.800 pad face (Y ±0.14, Z 2.69–2.91) with the Ø0.10 bore visible.
  - LG-415-L is uncut. This matches Q6.
- **See-through check:** magenta world, 7 views × 3 states (as-is; LG-440 cradle hidden, as in the game's closed state; all stand-ins hidden).
  - With the thrusters present, no background shows through the calf armour. The enclosed hits are the foot context and the stand-in beam eye.
  - The one exception is a floor-level rear view with the knee and thigh removed: the annulus around the upper bell opens to the calf's open top (`h_low_r_a/b_holes.jpg`). The knee and thigh close it when present (`c_floor_up_full.png`).

---

## Scores

| Silhouette | Part breakup | Colour | Detail density | Engineering | Whole-leg read | Game asset |
|---|---|---|---|---|---|---|
| **3** (side 2, front 4, back 4) | 4 | **3** | 4 | 4 | **3** | 3 (note only) |

### Silhouette, 3

**Front and back hold.** The bounding-box-fitted overlays on the sheet show the coffin taper, shoulder chamfers and lower chamfer in the right places (`m_fit_fb.jpg`). This agrees with the run's 0.93 IoU.

**The side miss is real, not a trace artefact** (`m_fit_side.jpg`: the sheet and turnaround with the model outline fitted to each calf's box, then the model side). The run's IoU is against a trace stretched about 1.4× horizontally to the proportions, and the sheet's absolute registration is off (its calf sits about 0.7 m further forward of the joints than a 2.40 m calf allows), so don't chase the number. The shape differences are these three:

1. **Bells hidden.**
   - Both references show two dark bell barrels with bronze lips, projecting about a quarter of the calf depth behind a shorter shroud. That is the style guide's signature calf detail.
   - Here LG-420's side walls run the full depth to Y −1.74, past the bell tips at Y −1.63. The side reads as one slab.
   - In profile the tilted aperture rims make a sawtooth, with LG-430 poking out as a stub between them (`o_calf_outer.png`, `c_side_rear_edge.png`).
2. **Flat top.**
   - Both references cut a large front-top chamfer facet on the side shells and step the top-rear corner of the shroud, so the calf reads as a faceted coffin.
   - The model's top is a flat cut at Z 4.6. The side shells' thin top-rear "ears" stand above the shroud lid like card (`c_shroud_top.png`, `c_top_rear.png`).
3. **Small front-lower chamfer.** The front only steps in from Y 0.60 to 0.46. That is acceptable and lower priority.

### Part breakup, 4

The parts follow the armor sheet: LG-400 front plate (slots, placard), LG-410/415 shells (rail, hatch, window), LG-420 shroud with two apertures, LG-430 bridge, and LG-460 hatches on LG-461 pins.

The seams are clean and the hatch reads as a separate bolted part. The weak points are the top-rear ears and the bridge reading as a bolted-on bracket rather than an armoured bridge inside the bay.

### Colour, 3

- **Share is on target.** Ochre is 10.0%.
- **Placement is off the reference language.**
  - Long painted bands run down the front and rear edges of the side shells. They end in "C" notches, have ivory rectangle knock-outs beside the front slots, and finish in diagonal flicks that cross the lower chamfer break (`o_calf_outer.png`, `c_slot_graze.png`). They read as livery decals.
  - The sheet and the accepted thigh use small ochre tabs, edge strips and parts.
- **The rear bay is ivory.**
  - Both references put the bells in a **gunmetal framed recess**. Here they sit in round cut-outs in a flat ivory face.
  - Together with the stand-in bronze filling the mouths, the back reads as speaker cones (`c_bridge.png`, `o_calf_back.png`).
  - Gunmetal (frame plus gap) is only about 10% of the visible calf.
- **The pad window is framed in ochre.** The approved look (holder doc, look change 2) is "framed like the existing dark recess slots", and the thigh's LG-210 notch is dark/ivory. The ochre band also wraps into the window's inner wall (`c_window_graze.png`).
- **Inner faces are ivory.** The shells' inner faces are ivory and visible from the gantry through the open top (`o_calf_top.png`). That's polish, not a fix.

### Detail density, 4

- Clipped-corner hatches with recessed rims, four bolts, a flush latch with a red tab, and an external hinge on a pinned LG-461.
- Bolted ochre rails on shoes with M24 heads.
- M36 heads in wells, gunmetal slots, a red placard, caution bars on the lid edge, and the pad window.
- The plain lower facets and the front plate match the sheet's restraint. Wear on the rails and hatch rims is on the heavy side of the style guide, but acceptable.

### Engineering, 4

- Hatches, hinge pins with keepers, rail shoes and plate bolting all read as manufactured.
- The pad window sits where Q6 says, and it is open with no flap. The nose has 20–30 mm of margin around the pad.
- Only the outer shell is cut.
- Notes, none blocking:
  - The window frame colour and the ochre bleed (under Colour).
  - The bell annulus opens to the calf top; the knee and thigh cover it.
  - LG-430 at Y −1.770.

### Whole-leg read, 3

- **What holds:**
  - Same materials, wells, slots and placards as the knee and thigh.
  - The masses are right: the calf (2.0 m) sits under a 2.15 m thigh, heavy as in the turnaround (`m_leg_ortho.jpg`, `m_floor.jpg`).
- **What doesn't:**
  - Under the faceted, layered thigh, the calf reads as a flat-topped box.
  - Its rear doesn't read as thrusters from the floor or the gantry (`p_floor_ro.png`, `p_gantry_ri.png`).
  - Its ochre is louder and more stripe-like than the thigh's tabs.
- Fixes 1–4 below address all of these.

### Game asset, 3: note only, don't block

- 171,612 triangles, the heaviest leg piece (knee 88,708; thigh 129,000, already flagged).
- The shells carry most of it: LG-420 34k, LG-410 33k, LG-415 26k, LG-400 20k. Each bolt head is 504.
- The geometry itself is clean: closed, manifold and flat-shaded. The GLB matches the snapshot.

## Fixes

1. LG-420: step the rear face forward to about Y −1.30 around both apertures, so each bell barrel shows at least 0.3 m behind it in side view. Keep the 920 mm apertures, the 12° tilt, and everything inside Y −1.75.
2. LG-420: line each aperture as a gunmetal framed recess (K.Frame walls, K.Gap floor, chamfered ivory lip), as in the style guide's "framed rear recess".
3. LG-430: seat it inside that recess, flush with or behind the rims, so it no longer shows as a stub in side view. It is at Y −1.770 now.
4. LG-400/410/415: add the references' front-top chamfer, from about Z 4.2 at the front edge up to the Z 4.6 top. Give LG-420 a stepped top-rear corner, and trim the LG-410/415 top-rear ears to the shroud line.
5. LG-410-L pad window: frame it in gunmetal like the dark recess slots (the approved look; this also matches the thigh notch). Stop the ochre band from running into the window wall.
6. Ochre: keep the rails. Make the side-shell bands edge strips that end on facet or part edges, with no "C" notches, knock-outs or flicks across the chamfer break. Re-measure and stay within 7–12% (it is 10.0% now).
7. Note, not blocking: reduce to about 80–90k triangles by limited-dissolving the coplanar skin and keeping cut geometry local to each insert. Refresh `triangles.csv`.

## Verdict

**Fixes first.** Front, back, engineering and detail are at the look-demo bar. The side silhouette and the rear bay miss the calf's signature reads, the bells and the framed recess, which both references agree on. Fixes 1–6 are local to LG-420, LG-430 and the shell tops and paint. Fix 7 waits for the triangle pass.

Renders (this folder):
- Comparisons: `m_fit_side.jpg`, `m_fit_fb.jpg`, `ov_side.jpg`, `m_leg_ortho.jpg`.
- Orthographic: `o_leg_*`, `o_calf_*` (front, back, inner, outer, top, bottom).
- Three-quarter: `m_calf_34.jpg`, `p_*`, `m_floor.jpg`.
- Close-ups: `c_window*`, `c_hatch_*`, `c_rail`, `c_bridge`, `c_nozzles_low`, `c_top_*`, `c_shroud_top`, `c_side_rear_edge`, `c_slot_graze`, `c_ankle_*`, `c_floor_up_full`.
- See-through: `h_*` (`_a` as-is, `_b` cradle hidden, `_c` stand-ins hidden; `_holes.jpg` marks enclosed background in green), `m_holes*.jpg`.
- Colour-ID renders: `tools/cs_*.png`.
