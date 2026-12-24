# Hip rear armour (Astra 14La), round 1: independent visual review

2026-12-21 · Reviewer: fresh Opus agent, standing in for the designer ·
Asset: `models/hip-pv01/output/hip-pv01-armour-rear.glb` (commit 0e78b38) ·
Renders from `snapshot.blend` only (headless Cycles, square pixels). The front guards
are excluded; they are under rework in 13Lb.

**Verdict: accept for the look demo at 4.** The three skirts, the ochre corners, the
slots and the caps match the sheets. The rear corner window has the approved
composition: the ochre PV-521 corner, the gunmetal horn end above the housing dome
under the cap, then PV-510. Every keep-out zone stays clear, and the skirts clear the
thigh across the full motion cone. One visible mismatch is worth fixing cheaply. Each
panel's four bolts sit in a 2×2 cluster at mid-height (the crossbeam lands), so they
read as dominoes or eyes. The sheet frames every panel with four corner bolts.

| Silhouette | Part breakup | Colour | Detail density | Engineering | Game asset |
| :-: | :-: | :-: | :-: | :-: | :-: |
| 4 | 4 | 4 | 4 | 4 | 4 |

## Evidence

Run evidence (in the repo): [back](round-1/back.png), [side](round-1/side.png),
[horn window](round-1/horn-window.png), [hero](round-1/hero.png),
[cap](round-1/cap-eye.png), [cover off](round-1/cover-off.png),
[exploded](round-1/exploded.png).

Reviewer renders (temporary, in
`/private/tmp/claude-501/s/291210374913/scratchpad/reviews/hip-14La/`):
- **Comparisons:** `cmp_back.jpg` (sheet beside the orthographic model at uniform
  magnification; the sheet is stretched 1.16× horizontally), `cmp_rear34.jpg`
  (approved page 1a beside the model), `cmp_window.jpg` (page 1c beside the model).
- **Views:** `r_back`, `r_side`, `r_rear34`, `r_window`, `r_window_low`, `r_caps`,
  `r_junction`, and `r_side_back10` (right thigh at −10°).

Outline check (whole snapshot without `ko_*`, hip band Z 7.85–11.25). IoU: sheet
back .694, side .526; turnaround back .729, side .506. The run's .843/.717 used a
narrower selection. In this band the absent waist bands count as misses. The skirt
outline in the back overlay nearly coincides with the sheet.

## Rear corner window and horn

- **Composition:** it matches pages 1a and 1c. Looking aft, the side skirt ends at
  X 1.62 and the outer plate starts at X 1.84. In between you see the horn end, under
  the cap's ochre band and above the housing dome.
- **Beam:** the stand-in `ctx_PV-100` is still **2.70 m (X ±1.35)**. Separate
  stand-in horn boxes, `ctx_PV-100_horn_L/R` (X ±1.35..±1.80, Y −0.80..−0.47,
  Z 9.57–9.83), extend it to 3.60 m. So the window shows a horn as approved.
- **Keep-outs:** the skirts are 5 mm and the caps 20 mm outside the window zone. The
  gantry nose and head zone is 61 mm from the skirt and 90 mm from the cap. The cap
  is 32 mm from the horn (the doc's design value is 0.02 m).
- **Weaker than the approved page (stand-in, not armour):** the horn is a 12-triangle
  box with no bevels, in the same dark material as the cap and housing. On page 1c it
  is a lighter, bevelled box with notches on its hook faces. In the model it shows,
  but it doesn't stand out.
- **Extra ochre accent:** the cap's ochre band adds an ochre line above the horn that
  page 1a doesn't have. It follows the armour sheet, so keep it.

## Scores

**Silhouette 4.** Back: the three-panel skirt, the panel seams, the bevelled outer
corners and the 8.95–10.45 m height match the sheet. In the rear three-quarter view
the massing matches page 1a. Side: the skirt is a 0.10 m slab standing 0.40 m behind
the outer plate. The turnaround's side view suggests a deeper skirt that wraps the
corner. The waist band and housings will frame it later.

**Part breakup 4.** PV-520 and PV-521-L/-R come straight aft. Each skirt has four
captive S-24090 bolts with W-24 washers. The side skirts are in their own merge
groups (hip-L/R) as cylinder service covers. PV-530-L/-R each have four bolts into
the housing crown. The exploded view is clean, and the 20 rear bolts fit the 40-bolt
allocation.

**Colour 4.** The ivory skirts carry 45° ochre bevels on the outer corners, as the
sheet draws. The centre panel has two dark slots and no ochre. The gunmetal caps have
an ochre lower band (armour sheet). It is consistent with the kit materials.

**Detail density 4.** The surface vocabulary matches the plain sheet: counterbored
bolts with washers, edge chamfers with wear, and slots. The one miss is the bolt
layout: 2×2 clusters at mid-height instead of four corner bolts per panel
(`cmp_back`).

**Engineering 4.**
- **Fixings:** the skirts bolt into crossbeam lands at Y −0.80..−0.90 and the caps
  into crown columns (Z 9.85–10.30). Both are proposed interfaces the frame run must
  honour.
- **Keep-outs:** all clear. Fixed band 0.10 m, band sweep 0.25 m, rig clamps 0.07 m,
  lifting eyes ≥ 0.056 m, bolt tool tubes ≥ 0.074 m.
- **Thigh sweep** (forward +15/−10°, splay +15/−6°, twist ±10°, 16° cone):
  - Neutral skirt clearance is 0.444 m. It falls to 0.281 m at −10° and is worst at
    **0.212 m** (−10° / −6° / −10° twist).
  - The caps stay at least 1.11 m clear.
  - The spec says "backward swing moves it forward too". That is wrong in direction:
    backward swing brings the thigh's rear top up toward the skirt, though the margin
    is ample.
- **Minor:** each 1.5 m panel hangs on a bolt line only 0.26 m tall. Corner fixings
  would also stop flutter.

**Game asset 4.** I re-imported the GLB: 45 instances, 7 unique meshes, 32,018
triangles and five shared kit materials. It embeds no textures. The bolts are
instanced. The flat skirt panels run 4.5–5.5k triangles each and could be lighter.
The two mirrored caps are separate meshes (4,794 and 4,800 triangles).

## Armour's fault vs stand-in

**The armour's fault:** the bolt layout and the thin side read of the skirts.

**Caused by the stand-in, or by later runs:**
- **Waist bands:** not modelled yet, so there is empty space above the skirts.
- **Gap under the skirts:** in the 0.44 m between the skirt bottom (8.95) and the
  thigh top (8.51), the grey socket-housing cylinders and flat ring flanges show. The
  sheet draws a similar gap with dark joint knuckles in it.
- **Side view:** the land bosses float in the gap between the outer plate and the
  skirt.
- **Horn:** it is a plain box (see above).

**Thigh junction:** at neutral it reads like the sheet: the skirt bottom sits above
the thigh with a dark gap between. In motion the skirts never come within 0.21 m of
the thigh.

## Fixes (none below 4; recommended)

1. Skirts: move each panel's four captive M24 to the corners (~0.08 m in), as the
   sheet draws.
2. To carry them, add four short stand-off lands per panel on PV-100 (up to Z ≈10.30,
   down to Z ≈9.10), proposed like the cap columns. Note them for the frame run.
3. If the beam must carry them as now, use one row of four at Z 9.70 spread to the
   panel edges, not 2×2 clusters.
4. Optional: add a 0.20 m forward return to the side skirts along the ochre corner,
   at |X| ≤ 1.62 so the window stays clear, so the side reads as a box.
5. Frame run: bevel the horn end and give its jaw faces lighter worn steel, so it
   separates from the cap and dome as on page 1c.
6. Spec (pelvis-and-waist, rear skirt line): backward swing reduces skirt clearance
   (0.444 → 0.281 m at −10°; worst 0.212 m). Correct the wording.
7. Optional: about halve the skirt panels' triangle counts.
