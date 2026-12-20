# LG-01-3D-02 review: left knee (round 3) and left thigh armour (round 8)

Independent visual review, 2026-12-20. Compared against the LG-01 assembled, armour and structure sheets (allowing for the known drawing errors and the sheet's ~1.68× horizontal stretch), the turnaround v3, the style sheet guide, and the 2026-12-20 thigh sizes in `design/proportions.md`.

## What I looked at

- Provided evidence: `models/leg-3d02/output/knee/round-3/` (comparison, front, side, back, hero, exploded, exploded-comparison, mounts, joint, side-comparison, travel) and `models/leg-3d02/output/detail/round-8/` (outer, inner, rear, fix-returns, fix-wedge).
- My own headless EEVEE renders of `leg-3d02.blend` in this folder. Tracing references were hidden. I forced square pixels: the file is saved with `pixel_aspect_y = 1.396`, and a naive render stretches it.
  - `sheet-ortho.jpg`: front, outer, back and inner orthographic views at true proportions.
  - `sheet-34.jpg`: four three-quarter views.
  - `sheet-knee.jpg`: a floor-level player view and two knee three-quarter views.
  - `sheet-detail.jpg`: lower rear corners and a view from above.
- Measured envelope: the thigh armour is 2.15 m wide (X −1.15 to +1.00) and 2.00 m deep, which matches the proportions table. The knee is 1.62 m across the guards, with the axle at Z 5.10. The shield is 0.80 m wide and spans Z 4.48 to 5.72.

## Scores (1–5)

Scale: 3 means recognisable but visibly different; 5 means the same intent at game viewing distance.

### Knee

| Part | Silhouette / proportion | Plate breakup | Colour | Detail density / placement | Signature details | Construction | Rendering | **Part** |
|---|---|---|---|---|---|---|---|---|
| LG-300 shield + LG-310 bracket | 4 | 4 | 4 | 4 | 4 | 4 | 4 | **4** |
| Joint: fork LG-110, axle LG-140, bearings LG-130/135, cap LG-150 | 3 | 4 | 4 | 3 | 3 | 5 | 4 | **3.5** |
| Bearing covers LG-330 | 3 | — | 4 | 3 | 3 | 4 | 3 | **3** |
| Side guards LG-320 / LG-325 + rings | 2 | 2 | 4 | 3 | 2 | 3 | 4 | **2.5** |
| Mounts and hardware (H24090, washers, cylinder brackets) | 4 | — | 4 | 4 | — | 4 | 4 | **4** |
| **Knee whole** | **3** | **3** | **4** | **3.5** | **3** | **4** | **4** | **3.5** |

### Thigh armour

| Part | Silhouette / proportion | Plate breakup | Colour | Detail density / placement | Signature details | Construction | Rendering | **Part** |
|---|---|---|---|---|---|---|---|---|
| LG-200 front plate | 4 | 4 | 4 | 4 | 4 | 4 | 4 | **4** |
| LG-210 outer side plate | 4 | 4 | 4 | 4 | 4 | 4 | 4 | **4** |
| LG-215 inner side plate | 4 | 4 | 4 | 4 | 4 | 3.5 | 4 | **4** |
| LG-220 / LG-225 rear covers | 4 | 4 | 4 | 4 | 4 | 3.5 | 4 | **4** |
| Brackets LG-260-A/B + fasteners | — | — | 4 | 4 | — | 4 | 4 | **4** |
| **Thigh whole** | **4** | **4** | **4** | **4** | **4** | **4** | **4** | **4** |

**Family:** yes. The knee and thigh read as one family with each other and with the turnaround. They share:

- warm off-white faceted plates with chamfers
- gunmetal frame showing in the gaps
- ochre kept to edges and corners: the shield face, the top tab, the grab rail and the wedge
- hex bolts in recessed wells and short red caution bars

At turnaround distance the knee shows the expected ochre kneecap between dark side drums.

## Findings, ordered by visual impact

### 1. Knee side guards LG-320/325 are thin flat slabs (score 2)

- **Difference:** on both LG-01 sheets each guard is a chunky, faceted white shell wrapped around the rear and side of the bearing. On the armour sheet the dark bearing cap sits inside the guard's cut-out, and the guard is about as tall as the drum housing, with chamfered returns and a dark backing block.
- **Model:** each guard is a flat plate about 0.11 m thick and 0.8 m tall, standing behind the drum on a separate dark ring.
  - In the front and back orthographic views it shows only as a thin white stick at each side (`sheet-ortho.jpg`, views 1 and 3; `knee/round-3/back.png`).
  - In the side view it reads as a small white tag (`side-comparison.jpg`, centre).
  - In the exploded comparison it is visibly the least like the sheet: a slab plus a ring, against a faceted shell (`exploded-comparison.jpg`).
- **Fix:**
  - Rebuild each guard as a faceted shell about 0.25–0.30 m deep, with a C-shaped cut-out that follows the drum radius, so the guard wraps the rear and side of the bearing.
  - Chamfer its outer face in two or three facets, like the shield's cheeks.
  - Extend the top so it tucks under the thigh's lower edge.
  - Add a dark backing block behind it.
  - Keep the locating tabs and captive screws: that construction is good.

### 2. Bearing stack reads as a spool or pulley, not a drum (joint 3.5, covers 3)

- **Difference:** in the front and floor views the bearing stack shows as several stacked, flanged discs. The outermost cover LG-330 is a wide thin disc of larger diameter that overhangs the drum (`knee/round-3/front.png`; `sheet-knee.jpg`, left; `travel.jpg`). The sheet and turnaround show one smooth, solid dark drum with a slightly recessed plain cap.
- **Cover face:** busy, with a bolt ring, three concentric steps and heavy silver chipping. At game distance the chipping turns into speckle noise. The style guide asks for subtle wear, and the chipping here is heavier than on the white plates.
- **Fix:**
  - Merge the visible flanges into one continuous drum profile, with at most one shallow step.
  - Bring the cover diameter flush with the drum or just inside it.
  - Simplify the cap face to one inset ring and a hex centre.
  - Cut the edge-chipping mask on dark metal by about half.

### 3. Knee mass is airy compared with the dark knee block on the sheet (knee silhouette 3)

- **Difference:** in the side view the sheet fills the space between the thigh hem, the drum and the shield with dark gunmetal housing. The model is open there:
  - The shield floats about 0.3 m forward of the drum on thin black bracket arms (`side.png`, `side-comparison.jpg`).
  - Background shows through around the fork.
- **Partly expected:** the shin is not present, so some of the openness will close up.
- **Fix:** add a dark filler or back plate behind the shield, joined to LG-310, so the bracket arms are hidden from the side. Alternatively, move the shield about 100–150 mm closer to the drum if the flex clearance allows. The 120° travel render suggests there is room.

### 4. Shield proportion and colour framing (score 4)

- **Proportion:** close to the sheet. The ochre/white split and the taper read correctly.
- **Small differences:**
  - The sheet's ochre face is a trapezoid inset in a white frame that runs around the bottom too. The model's ochre runs to the bottom edge.
  - The sheet's shield leans forward at the bottom (wedge profile). The model's shield is nearly vertical with a top chamfer.
- **Fix (optional):**
  - Add a white lower lip of about 80–100 mm below the ochre.
  - Tilt the face about 8–10° so the lower edge leads.

### 5. Thigh rear covers: profile fin is mostly fixed; small residuals (score 4)

- **Resolved:**
  - In true-scale outer and inner orthographic views the rear covers now sit inside the side-plate silhouette. They no longer read as separate fins (`sheet-ortho.jpg`, views 2 and 4; `fix-returns.jpg`).
  - The rear view matches the sheet well: two rear plates with horizontal slots either side of the dark cable-guard spine.
- **Residuals:**
  - **Locating nub:** at mid-height (the facet break, about Z 7.2) a small locating nub still sticks out of the profile on both outer and inner sides (`detail/round-8/outer.png`, right edge; `inner.png`, left edge; `sheet-ortho.jpg`).
  - **Gap in three-quarter rear views:** a deep black gap still separates each cover from its side plate, so the covers read slightly as hanging slats (`sheet-34.jpg`, views 3 and 4).
- **Fix:**
  - Trim the nub back inside the plate surface.
  - Narrow the cover-to-side-plate shadow gap to the standard panel-line width (about 25–40 mm), or step the side plate's rear edge under the cover so no background shows through.

### 6. Lower ochre wedge: resolved

- The wedge now faces outboard. It shows in the side views as on the armour sheet (`fix-wedge.jpg`; `sheet-ortho.jpg`, view 2; `sheet-detail.jpg`, centre).
- It is slightly small and reads a little like a decal across the chamfer break. That is acceptable.

### 7. New small geometry artefacts at the lower returns (minor regression)

- **Outer:** a thin dark spike or notch next to the wedge where the lower return meets the rear seam (`sheet-detail.jpg`, centre).
- **Inner:** a diagonal crack-like line and stepped slivers on the inner lower return (`fix-wedge.jpg`, "Inner / After"; `fix-returns.jpg`, "Inner / After" bottom; `sheet-detail.jpg`, left).
- Neither is visible at game distance, but both show in close inspection.
- **Fix:** clean up the overlapping return faces on LG-210/215 near the rear seam.

### 8. Open-top thigh shell visible from above (minor, possibly moot)

- From the gantry or above, the thigh armour is an open shell with thin top edges and the frame inside (`sheet-detail.jpg`, right; `detail/round-8/rear.png`).
- The hip guards cover the front down to Z 7.85, but the rear and inner tops may still show.
- **Fix:** check against the hip model. If the tops are visible, add a top return of about 80–120 mm or a gunmetal closing plate.

### 9. Added thigh details not on the sheet

- The outer "01" hatch with ochre grab rail, and the caution latch on the front plate, are not on the LG-01 sheet.
- Both follow the style guide and stay within the ochre budget, so I don't penalise them.

## Verdicts

- **Knee: not ready yet.** Fix first:
  1. Rebuild the LG-320/325 guards as faceted shells wrapped around the bearing.
  2. Simplify the bearing stack and covers into one solid drum with less chipping.
  3. Close up the side view behind the shield.

  The shield, the fork and the articulation are game-ready.
- **Thigh: ready for the game.** Both targeted issues are resolved: the rear covers no longer read as fins in profile, and the wedge faces outboard. Remaining polish: trim the mid-height cover nub, tighten the rear-cover shadow gaps, and clean the small lower-return artefacts.

**Knee whole:** silhouette 3 · plate breakup 3 · colour 4 · detail 3.5 · signature 3 · construction 4 · rendering 4 → **3.5**

**Thigh whole:** silhouette 4 · plate breakup 4 · colour 4 · detail 4 · signature 4 · construction 4 · rendering 4 → **4**
