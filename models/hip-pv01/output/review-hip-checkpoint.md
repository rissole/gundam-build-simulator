# Hip look checkpoint: whole-hip review

2026-12-21 · Reviewer: the same independent Opus agent as the front and rear reviews
([front r1](armour-front/review-r1.md), [front r2](armour-front/review-r2.md),
[rear r1](armour-rear/review-r1.md)).
- **Covers:** front armour (13Lb), rear skirts with corner bolts (14Lc), both waist
  bands (14Lb), with the thighs (3d02) and the PV-01 stand-ins.
- **Renders:** from the `hip-whole/snapshot.blend` only (headless Cycles, square
  pixels).
- **Ignored:** the four PV-511 lug bolts, which another pass is flipping.
- **Leg:** the snapshot carries the thighs only (Z 5.73–8.51). Knee and calf are not
  in it.

**Verdict for the look demo: fixes first, one cheap required fix.** All the armour,
bands included, is at 4. The whole hip is held at 3 by one problem: **the waist shows
daylight.** You can see straight through it at four places:
- **Band gap:** front and back, through the 0.16 m gap between the bands (the
  lean-relief slot, Z 10.70–10.86).
- **Side windows:** across both PV-552 windows, which line up, so you see out the far
  side.
- **From above and behind:** into the open fixed band.

The cause is the sparse waist stand-ins inside thin-walled bands. Neither the bands'
shape nor their motion is at fault.

| Silhouette | Part breakup | Colour | Detail density | Engineering | Game asset | Whole-hip read with the leg |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 4 | 4 | 4 | 4 | 4 | 4 | **3** |

## Checks

**Outline IoU** (whole snapshot without `ko_*`, Z 7.85–11.25). Against the sheet:
front .839, side .721, back .828, the same as the run. Against the turnaround: front
.867, side .714, back .863. The band zone now scores, which is why these sit well
above the earlier rounds.

**Rear corner bolts (14Lc):** they match the sheet. There are four counterbored bolts
at the corners of every skirt panel, on stand-off mounts from the crossbeam
(`ctx_so_64xx`). The side skirts gained 0.30 m returns. One small difference: the
outer pair on each side skirt sits in the ochre bevel, where the sheet puts them on
the ivory (`w_corner`).

**Waist windows:**
- **PV-540 front** (X ±0.15, Z 10.44–10.67): it reads well. It has a framed recess,
  the yaw-lock T-handle (PV-303) inside, and a dark bearing behind (`w_win540`).
- **PV-552-L/-R sides** (Y ±0.28, Z 10.80–11.22): the frames are right and the lean
  pin (PV-313) and coupling (PV-404) show. But rays at Z 11.0 and 11.15 pass clean
  through the hip and out the other window. The window shows sky (`w_win552`).
- **PV-404 hand access:** 30 mm short and unnotched (run-reported). It is still open.

**Band motion** (moving band swept through yaw ±25° and lean ±10°):
- **Fixed band:** 50 mm clear at neutral, 21 mm at ±10° lean. The lean relief works.
- **Everything else:** skirts ≥ 0.27 m, caps ≥ 0.32 m, guards and knuckles ≥ 0.38 m,
  PV-505 ≥ 0.38 m.

**Removal:** I confirmed the run's result with fit_check. Rear armour plus both bands:
85/85 paths with skirts and caps first, 85/85 solids closed, 100 contacts seated, 0
interfering.

**Cylinders' place:** I placed six copies of `hip-pv01-cylinder-lod1.glb` at the spec
eye centres, in memory only (`c_low34`, `c_side`, `c_rear34`). Their imported
materials render with magenta/teal tints; that is my import, not the asset.
- **Where they sit:** the hip-side eyes are at Z 8.60, just above the thigh top. The
  bodies run down inside the thigh shells.
- **Armour clearance:** at neutral every cartridge is at least 0.25 m from all hip
  armour.
- **What it means for the look:** they don't fill the visible gap between the hip
  armour (Z 8.95–9.00) and the thigh. That gap is where the sheet draws its dark
  knuckles. With the stand-ins it shows grey housing domes and flat black rings. The
  real PV-110 housings and their descending clevises (structure run) have to supply
  that dark mass.

## Scores

**Silhouette 4.** Front and back match the sheet closely: guards, central plate,
outer plates, skirts, caps, and band heights 10.40–11.25. Compared with the sheet
(`cmp_low34`, `cmp_front`), the bands read as thin trays rather than its heavy
chamfered blocks, and the hip–thigh gap is wider than the drawing (decided geometry).

**Part breakup 4.** The two four-panel bands (PV-540/541/542-L/-R and
PV-550/551/552-L/-R) follow the armour sheet. The skirts, caps, guards and plates are
as accepted. Fasteners are individual and captive where specified.

**Colour 4.** The bands are gunmetal and carry no ochre, as drawn. Ivory and ochre on
the armour follow the three sheet views.

**Detail density 4.** The band faces carry bolts and framed windows, which is about
the sheet's level. The armour below is richer, which suits a lower-priority dark
band.

**Engineering 4.** Lean relief, band sweep, removal order, fit and keep-outs all
pass. Two items are open: PV-404 access (30 mm short), and the PV-511 bolt flip,
which is in progress.

**Game asset 4.** The rear and bands GLB is 85 instances and 48,906 triangles. The
band panels are lean, 1.4–1.7k each. The front is 55,978. The whole hip armour comes
to about 105k triangles.

**Whole-hip read with the leg 3.**
- **What works:** the guard hems overlap the thigh fronts, and the skirts sit above
  the thigh rear with the corner bolts reading.
- **Daylight:** the waist reads as two hollow trays with daylight showing (above).
- **Plates on top:** the stand-in cradle plate and two `ctx_spreader` plates stick
  out at Z 11.30–11.38 (to Y −1.10 and |X| 1.32), like loose plates on top.
- **Gap below:** the 0.5 m gap above the thighs is grey and black stand-in, not dark
  mechanism.

## Fixes

1. **Required for the demo:** stop the waist showing daylight. Either bulk the dark
   waist stand-ins (yoke, cradle, bearing housing) out to their real envelopes, or add
   a dark liner that rides with the yoke behind the band gap and both PV-552 windows.
   Check it against `ko_band_sweep`.
2. Hide the `ctx_spreader_L/R` plates and the bare cradle plate in look-demo views,
   or cut them back inside the band outline.
3. PV-404: notch the PV-552 window head 30 mm, or lower the coupling 30 mm when the
   waist mechanism is modelled. Record the choice in the spec.
4. Structure run: the real PV-110 housings and clevises must fill Z 8.6–9.0 with dark
   mechanism (the sheet's knuckles). The cylinders themselves won't.
5. Optional: give both bands 80–100 mm perimeter chamfers and 45° corners in plan,
   inside 2.20 × 1.60, for the sheet's heavy band read.
6. Optional: move the side skirts' outer corner bolts about 0.1 m inboard onto the
   ivory.

Reviewer renders (temporary, in
`/private/tmp/claude-501/s/291210374913/scratchpad/reviews/hip-whole/`):
- **Comparisons:** `cmp_front.jpg`, `cmp_back.jpg`, `cmp_low34.jpg` (sheet beside the
  model).
- **Views:** `w_front`, `w_side`, `w_back`, `w_low34`, `w_rear34`, `w_leg34`,
  `w_leg_side`, `w_win540`, `w_win552`, `w_corner`.
- **With cylinders placed:** `c_low34`, `c_side`, `c_rear34`.
