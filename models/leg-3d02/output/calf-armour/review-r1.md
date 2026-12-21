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

---

# Re-review (r2): calf round 3 (Astra 05Lb, d4e7565) and thigh round 13 (8bd457e)

Same reviewer and same rules: I didn't open NOTES, src, work, briefs or logs.

**Method**
- I rendered a copy of `models/leg-3d02/leg-3d02.blend` at HEAD headless, with square pixels and the same lights and scripts as r1.
- Renders are in `/private/tmp/claude-501/s/291210374913/scratchpad/reviews/calf-r2/`.
- The calf GLB (165,890 triangles, Y −1.403…+0.620) and the thigh GLB (130,792 triangles, 99 meshes) match the blend.

## Calf (round 3)

**Measured**
- **LG-420:** its rear face now sits at Y −1.253. The bells (context, tips at Y −1.631) project about 0.38 m out of one tall gunmetal recess with a chamfered ivory lip.
- **LG-430:** Y −1.245…−1.170, inside the recess, centred between the bells at Z 3.26–3.50. All armour is inside Y −1.403, well clear of Y −1.75.
- **Front-top chamfer:** the front recedes from Y 0.60 at Z 4.2 to 0.23 at Z 4.59.
- **Lowest band:** unchanged and inside the ankle-guard table.
- **Pad window:** unchanged aperture (Y ±0.16, Z 2.66–2.94). It is now framed in gunmetal, and the ochre no longer enters it.
- **Visible colour share:** ochre **10.5%** overall (8.3–13.5% per view; the back view alone is 13.5%). Gunmetal (frame plus gap) is 12.3%, up from about 10%. The stand-in bronze adds 11–17% in rear views.
- **See-through:** no background shows through the calf armour in the closed state. As before, the bell annulus shows the open top only with the knee and thigh removed.

**Side silhouette, now 4.** The bounding-box fit on the sheet and the turnaround (`m_fit_side.jpg`, calf plus bells) shows the two-bell rear profile with the notch between, the front-top chamfer and the lower chamfers. The remaining difference is the stand-in bell shape: a flared trumpet where the references draw a cylindrical barrel. That is LG-450, not the armour.

| | Silhouette | Part breakup | Colour | Detail density | Engineering | Whole-leg read | Game asset |
|---|---|---|---|---|---|---|---|
| r1 | 3 | 4 | 3 | 4 | 4 | 3 | 3 (note) |
| **r2** | **4** | 4 | **4** | 4 | 4 | **4** | 3 (note only) |

- **Silhouette, 4.** The side miss is fixed. Front and back are unchanged and still match.
- **Part breakup, 4.**
  - The bay is now a framed recess, and the bridge reads as an armoured bridge inside it (`m_rear.jpg`).
  - The top-rear shell edges now read as the chamfered tops of the shells.
- **Colour, 4.**
  - The rails stay ochre. The bands are now edge strips on the shell edges and the lower chamfer, with no "C" notches or knock-outs. The window is gunmetal. The dark bay matches both references.
  - Polish only: a lone ochre rectangle on each lower side shell sits mid-face rather than on an edge. It stands in for the sheet's small seam tab.
- **Detail, 4.** As in r1, plus the recess lip, the caution bars and the bell clamps.
- **Engineering, 4.**
  - Hatches, pins, rails and bolting are unchanged. The pad window is per Q6.
  - Note: the bridge centre is now Z 3.379, which is correct between the bells. `shin-and-calf.md` still says Z 3.305 from the LG-01 model, so the spec should follow.
- **Whole-leg read, 4.**
  - From the floor and the gantry the calf now reads as the thruster calf of the turnaround (`m_floor.jpg`, `m_leg_ortho.jpg`).
  - The front-top chamfer eases the knee transition.
  - Its ochre is now close to the thigh's in strength.
- **Game asset, 3 (note only, not blocking).** 165,890 triangles. Clean geometry: closed, manifold, flat-shaded.

**Calf verdict: accept for the look demo.**

## Thigh (round 13): hip-cylinder reliefs

See `m_relief.jpg`, `m_relief2.jpg`, `m_zoom.jpg`, `m_thigh_top*.jpg` and `m_thigh_ortho.jpg`.

1. **Inner-rear (LG-225 / LG-215): reads as designed.**
   - The diagonal slit is gone. The relief is a planar chamfer facet with a constant return and a small raised wing at the corner, the same language as the outer-front relief.
   - The brim is gone: the rear-top profile is clean in both side views, and LG-225's rear extent is back to Y −0.987.
   - The LG-215/225 seam measures 0.029–0.059 m between Z 6.2 and 8.4, matching LG-210/220 on the outer side to within 3 mm. Its taper is by design.
   - Only the top 50 mm opens further (0.103 m against 0.070 m outer), at the relief. That is acceptable.
2. **Inner-front (LG-200): reads as designed.**
   - The V-dip facets are planar with crisp, flat-shaded creases. There is no blotching.
   - It is a large scallop but reads as a deliberate chamfered saddle.
   - The "empty" well beside it does have a head (S-36140__001). The well is cut along +Y through an angled facet, so from the inner-front quarter the head hides and the well reads empty (`zz_wells2.png`). That is polish.
3. **Outer-front: unchanged, still good.**

I didn't re-run the hip sweep. The commit reports 14/14 at a 21.9 mm minimum.

| | Silhouette | Part breakup | Colour | Detail density | Engineering | Game asset |
|---|---|---|---|---|---|---|
| **Thigh r13** | 4 | **4** | 4 | 4 | **4** | 3 (note only) |

**Thigh verdict: accept for the look demo.**

## Whole leg

**Accept for the look demo:** knee r8 (accepted), thigh r13 and calf round 3 together.

The open item is the triangle pass. The armour totals about 385k: thigh 130,792, knee 88,708, calf 165,890.

## Remaining fix lines (none blocking)

1. Triangle pass: limited-dissolve coplanar skin and keep cuts local to each insert. Targets: thigh about 60–70k, calf about 80–90k. Refresh `triangles.csv`.
2. `shin-and-calf.md`: record the bridge at Z 3.379, between the bells, and the shroud rear face at Y −1.253 with about 0.38 m of bell exposed.
3. Calf polish: move the lone ochre rectangle on each lower side shell onto the panel seam as a small tab, or drop it. Keep 7–12%.
4. Thigh polish: re-cut the well beside the LG-200 inner-front relief normal to its facet, or tilt its bolt to match, so the head shows from the inner-front quarter.
