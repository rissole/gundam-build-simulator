# Independent visual review: LG-01-3D-02 left knee (round 8) and thigh armour (round 12)

Reviewer: a fresh agent standing in for the designer. I didn't open NOTES.md, src/, work/, briefs or logs. I used review-r3 only for what had been asked, and scored independently.

**What I looked at**
- Evidence: `output/knee/round-8/*` and `output/detail/round-12/*`, plus the GLBs `leg-3d02-knee.glb` and `leg-3d02-thigh-armour.glb`.
- References: as in r3 (LG-01 sheets v3, turnaround v3, kit finish contract), plus `design/legs/knee.md` and `design/legs/thigh-and-hip.md`.
- My own headless EEVEE renders of `snapshot.blend` only, with square pixels, a neutral grey world, a sun and two area lights. They are in this folder.
- **Knee flex:** I rotated the shin-side parts about the axle (X axis at Z 5.10) to 0°, 45° and 75°. The collars and covers stay on the fork. The stand-in LG-340 cylinders are swung rigidly, so ignore their length mismatch.
- **Hip cylinders:** I placed three copies of `models/hip-pv01/output/hip-pv01-cylinder.glb`, re-materialled plain gunmetal, at the neutral eye pairs from thigh-and-hip.md:
  - upper eyes R.78 at Z 8.6; lower eyes at (−.339,+.339,7.4), (+.464,+.124,7.4), (−.124,−.464,7.4);
  - eye distance 1.3225 in each case, matching the documented neutral 1.323.
  - That shows where each relief sits. I did **not** re-run the hip sweep.
- **Diff against round 11:** I pixel-diffed my r3 renders of round 11 against identical cameras on the snapshot (`m_diff.jpg`). Only the knee collars and the thigh top rims changed.

**Measured in the snapshot**
- **LG-320-L guard:** X −0.821…−0.696, Y −0.610…+0.388, Z 4.70–5.56. It now wraps the LG-330 cover (Y ±0.307).
- **Thigh changes:**
  - Changed plates: LG-200 (13,789 faces), LG-210 (12,731), LG-215 (6,204; inner extent X 0.492 → 0.607) and LG-225 (6,037; rear extent Y −0.987 → −1.051).
  - LG-220 is unchanged.
  - All plates are still closed and manifold.
- **GLB triangles:** knee 88,708; thigh 129,000 (LG-200 28,630; LG-210 26,662). `output/triangles.csv` and `knee/export.json` still report the old totals (86,108; shells 105,758).

---

## Scores

| | Silhouette | Guard read 0/45/75° | Part breakup | Colour | Detail density | Engineering | Game asset |
|---|---|---|---|---|---|---|---|
| **Knee (r8)** | 4 | **4** | 4 | 4 | 4 | 4 | 4 |
| **Thigh (r12)** | 4 | — | **3** | 4 | 4 | **3** | 3 (note only) |

### Knee: accept

- **Guard read, 4.** The r3 fix is done as asked.
  - Each LG-320/325 is now a faceted ivory collar: an eight-sided outline with the bolted rear lobe kept, chamfered edges and a visible return.
  - The LG-330 cover sits recessed in a round opening (`round-8/cover.png`, `guard_close.png`, `guard_graze.png`).
  - In side view it reads as the armour sheet's guard around a recessed cap, while keeping the assembled sheet's plate behind the drum (`m_side_flex.jpg`).
  - It is fork-mounted, so it reads identically at 0°, 45° and 75°. The kneecap swings clear beneath it, with no visible clash at any angle (`m_34_flex.jpg`, `m_rear_flex.jpg`).
  - Its face is one flat plane, where the sheet's guard has a slight wedge. That is acceptable.
  - Edge-on from the front and back it now shows real thickness rather than a card (`m_knee_views.jpg`).
- **Everything else is unchanged from r6 and still holds:** kneecap facet break, proud hex boss, ochre/ivory/gunmetal placement, and credible mounts.
- **Game asset, 4.** 88,708 triangles, of which the collars are 4,800 each.
- **Note, unchanged from r3:** the knee width at the collars is X ±0.821, beyond knee.md's X0.670 guard note and the old ±0.80 cradle bound. Add it to the cradle revision list.

### Thigh: fixes first (small, local)

There are three reliefs at the top rim, one per hip cylinder (`m_relief.jpg`, top row with the cylinders, bottom row without):

1. **Outer-front (LG-210/LG-200 top, by the ochre tab): reads as designed.** A chamfered dip with a raised wing behind it and a return along the rim. It is consistent with the plate language.
2. **Inner-rear (LG-225 and the LG-215 rear corner): reads as a cut or tear.**
   - A diagonal black slit opens into the top inner corner of LG-225, next to an outward-flared horn (`slit.png`, `crop_ir.png`, `m_lip2.jpg`).
   - LG-220 on the outer side has no such slit (`m_slit_outer.jpg`), so it came with this relief.
   - The LG-215/LG-225 rim also grew a thin brim. It overhangs the side silhouette at the rear top in both side views; it wasn't there in round 11 (`m_lip.jpg`). From the inner rear it looks like curled sheet.
   - The LG-215/LG-225 seam on the inner rear now tapers into a long dark wedge (`slit_side.png`). Every other seam has a constant width; check it's intended.
3. **Inner-front (LG-200 inner top corner): reads as a dent.**
   - A broad V-dip folds down into the front-inner facet.
   - Its non-planar triangles are smooth-shaded (all faces smooth plus WeightedNormal), so the shading blotches like pressed-in sheet rather than a crisp chamfer (`dent.png`, `dent_graze.png`, `c_top_inner.png`).
   - The bolt well just inboard of it is empty: a white octagon with no head.

Scores:
- **Silhouette, 4.** Unchanged except the rear-top brim, which is small and sits above where the hip skirt will cover. At the workshop bench and from the gantry it will be seen, though.
- **Part breakup, 3.** Two of the three reliefs break the clean-facet family, the same failure type as the r5 guards, at smaller scale.
- **Engineering, 3.** The channels exist and the cylinders sit clear of them at neutral (my renders). The run reports a 14/14 sweep at a 21.9 mm minimum, which I didn't re-check. But a slit through the wall and a flared brim don't read as manufactured plate.
- **Colour, detail, 4.** As in r11.
- **Game asset, 3. Note only; don't block.**
  - 129,000 triangles; the five shells are about 109k, LG-200 and LG-210 about 27–29k each.
  - The later triangle pass should limited-dissolve the coplanar skin and keep cut geometry local to each insert. Target about 60–70k for the set.
  - Refresh the stale `triangles.csv` and `export.json` with that pass or before.

## Fixes (thigh only)

1. LG-225 inner-rear relief: close the diagonal slit, drop the outward flare, and make the relief one planar chamfered facet with a constant 60–80 mm return, as on the outer-front relief.
2. LG-215/LG-225 rear-top rim: trim the brim back inside the side silhouette, and either make the LG-215/225 seam a constant width or confirm the taper is intended.
3. LG-200 inner-front scallop: make the V-dip facets planar and mark the crease edges sharp (flat-shaded) so it reads as a chamfer. Put a head back in the empty well beside it, or remove the well.
4. Re-run the 14-position hip sweep afterwards; keep ≥ 20 mm.

## Verdict

| Part | Verdict |
|---|---|
| Knee (r8), including the collars | **Accept for the look demo** |
| Thigh armour (r12) | **Fixes first:** inner-rear and inner-front reliefs (fixes 1–4). The outer-front relief and everything from r11 stay. Triangles are noted for the later pass, not blocking. |

Renders (this folder):
- Knee: `m_side_flex.jpg`, `m_34_flex.jpg`, `m_rear_flex.jpg`, `m_knee_views.jpg`, `m_guard.jpg`, `guard_*.png`.
- Thigh: `m_thigh.jpg`, `m_thigh_hip.jpg`, `m_thigh_ortho.jpg`, `m_top.jpg`, `m_ctop.jpg`, `m_relief.jpg`, `m_lip.jpg`, `m_lip2.jpg`, `m_slit.jpg`, `m_slit_outer.jpg`, `m_dent.jpg`, `m_diff.jpg`.
- `hip/` holds the renders with the hip cylinders in place.
- `render.py` is the render script.
