# Calibrated tracing and outline checks

Use [the tracing scene preview](baseline/tracing.jpg) to see the placement. Start a review with the [leg](baseline/leg/summary.jpg), [thigh](baseline/thigh/summary.jpg), [foot](baseline/foot/summary.jpg) or [turnaround](baseline/robot/summary.jpg) comparison. All results use fixed sheet coordinates. There is no alignment search against the candidate.

**Preserve the joint centres and [proportions](../../design/proportions.md).** Trace the shape, then check the sizes independently. For example, the LG‑01 front drawing makes the calf wider than the thigh. Peak spans in the armour bands are 2,111 and 2,047 mm on the sheet, 1,649 and 1,802 mm on LG‑01‑3D‑01, and 2,000 and 2,150 mm in the table. A closer trace could make a correctly sized model worse.

## Run from the repository root

Blender 5.2.3 runs in background mode. The checker uses Python 3, Pillow, NumPy and SciPy. It falls back to the local environment below when imports fail. To recreate that environment on another checkout, run

```sh
ref=models/reference
python3 -m venv "$ref/work/env"
"$ref/work/env/bin/python" -m pip install Pillow numpy scipy
```

### Trace

```sh
ref=models/reference
scene=models/leg-lg01/output/leg-lg01.blend
blender --background "$scene" --python-exit-code 1 --python "$ref/src/trace_setup.py" -- \
  --views leg_front leg_side leg_back --output "$ref/work/leg-lg01-trace.blend"
blender --background "$ref/work/leg-lg01-trace.blend" --python-exit-code 1 \
  --python "$ref/src/preview.py"
```

Setup saves a separate scene, by default `work/<source>-trace.blend`. It packs the crops as front-facing image empties behind the geometry with 65% opacity. The matching orthographic cameras and empties live under `presentation/Tracing references`, excluded by LG‑01's selected-mesh exporter and hidden from production renders. For other exporters exclude that collection explicitly. The custom property alone cannot control arbitrary exporters.

The first view sets the camera, resolution and pixel aspect. For an exact crop when switching, import `trace_setup` from this folder's `src` in Blender Python and call `trace_setup.activate(bpy.context.scene, bpy.data.objects["Ortho leg_side"])`. Blender keeps render aspect on the scene. Orthographic axis views also work for tracing. Use wireframe or X-ray, trace a closed profile in two views, extrude through the part along each sightline and intersect the solids. Check width, depth and joint clearance before adding bevels.

The preview verifies the origin and all four crop corners through each camera within 0.01 pixel. Pass `-- --check-only` to the preview script to run just that test on any setup. Image empties are viewport-only. The screenshot-style render uses temporary textured planes at the front and side empties' transforms and a metre grid. It never saves those meshes to the scene.

### Measure

Use `--band knee` for the left knee on the LG-01 and turnaround elevations.
This selects Z 4.60–5.90 m, from the old calf armour boundary to the lower
edge of the scored thigh. Include fitted neighbours and use `--left-leg` on
the turnaround. The same fixed calibration applies. The turnaround draws the
knees above the 5.10 m datum, so upper calf mass contributes to this score.
Do not recentre the masks on the candidate.

```sh
ref=models/reference
scene=models/leg-lg01/output/leg-lg01.blend
python3 "$ref/src/outline_check.py" --blend "$scene" \
  --views leg_side leg_front leg_back --out "$ref/work/leg"
python3 "$ref/src/outline_check.py" --blend "$scene" --collection thigh --glob 'LG-*' \
  --views leg_front leg_side --z 5.9 9.3 --out "$ref/work/thigh-parts"
python3 "$ref/src/outline_check.py" --blend "$scene" \
  --collection actuators --collection ankle --collection electrical --collection foot-armor \
  --collection foot-frame --collection foot-hardware --collection forefoot --collection soles \
  --views foot_side foot_front foot_back foot_top --out "$ref/work/foot"
```

All scene meshes are included by default, including hidden meshes. Repeated collection names form a union including descendants. The case-sensitive object name glob narrows it. Repeat `--exclude-glob` to omit helpers. The foot example includes 745 meshes, including 516 fasteners and washers missed by `FA-*`. The saved thigh baseline uses the whole assembled scene restricted to Z 5.9–9.3 m. Use comparable selections and poses between runs. A Z range limits what is measured, so missing neighbours inside the band still count. For an isolated hip, arms and guards on the full-figure sheet can dominate the error.

Use `--blender PATH` to override `/opt/homebrew/bin/blender`. The worker copies evaluated mesh geometry into a temporary scene and renders opaque silhouettes with Cycles, ignoring source materials. Realize instances and convert curves first. Camera padding grows to retain overhangs without moving the origin. A clipped raster, excessive overshoot or empty selection raises an error.

## Coordinate and calibration record

[views.json](views.json) records source sheet pixels from the upper left, crop edges, horizontal origin, fitted zero row, observed ground, scale, landmarks, cautions and residuals. Pixel centres are at half-integers. The leg and foot use the [left leg frame](../leg-lg01/MODELING_NOTES.md), in metres from the ground under the ankle, +X inner, +Y forward, +Z up. Robot views use ground midway between ankles and +X robot right. Add (−1.10, 0, 0) to place the left leg. Mirror X for the right leg before placing at +1.10. Keep the two coordinate frames in separate runs. For a leg-local scene, use `--left-leg --views robot_front robot_side robot_back --z 5.9 9.3`. This translates the evaluated copy to X −1.10 m. Front and back score X −2.80…0 m to leave out the opposite leg and outlying fists. Side scores the full depth. Guards and other overlapping parts remain in the mask. The checker finds edges before applying the window, so the centreline creates no artificial boundary.

Use the unequal sheet scales for tracing and [outline overlays](baseline/thigh/summary.jpg) only. For side-by-sides, render the model with square pixels and equal scales in both directions. Show the original art alongside it with uniform magnification, as in the [thigh comparisons](../leg-3d02/output/silhouette-r2/comparison.jpg).

| View | Camera looks along | Image right | Image up |
| --- | --- | --- | --- |
| Front | −Y | −X | +Z |
| Back | +Y | +X | +Z |
| Side, toe right | −X | +Y | +Z |
| Top, toe right | −Z | +Y | −X |

No image flip is applied. The side orientation follows the drawn toe even where exterior details suggest the opposite side. No three-quarter perspectives enter the calibration.

### Leg envelope revision • 2026-12-20

Only the three LG-01 horizontal fits changed. The turnaround front and back use pauldrons, chest, waist and fixed hip. The side uses chest with and without the pack and foot length. None uses a thigh or calf target. The joint fits, crop origins and source pixel masks are unchanged. H/V measures the remaining horizontal stretch of a metre on the sheet.

| View | Old H → new H (px/m) | V (px/m) | H/V | RMS error H / V (mm) |
| --- | ---: | ---: | ---: | ---: |
| leg_side | 101.22 → 93.24 | 78.17 | 1.193 | 111 / 378 |
| leg_front | 130.97 → 108.95 | 78.05 | 1.396 | 180 / 405 |
| leg_back | 129.91 → 108.06 | 78.29 | 1.380 | 70 / 400 |
| foot_side | 176.49 → 176.49 | 199.72 | 0.884 | 146 / 68 |
| foot_front | 193.15 → 193.15 | 230.17 | 0.839 | 22 / 66 |
| foot_back | 188.36 → 188.36 | 223.60 | 0.842 | 11 / 63 |
| foot_top | 196.13 → 196.13 | 140.41 | 1.397 | 216 / 18 |
| robot_front | 60.58 → 60.58 | 53.22 | 1.138 | 208 / 402 |
| robot_side | 68.61 → 68.61 | 53.56 | 1.281 | 196 / 400 |
| robot_back | 60.09 → 60.09 | 53.22 | 1.129 | 226 / 402 |

The error estimate is the root mean square of landmark discrepancies along each axis in metres converted to mm, with a two-pixel picking floor. Horizontal checks include full-span discrepancies and point offsets. Vertical checks use the listed rows and additional point heights. The JSON includes maxima. These numbers describe internal disagreement, including approximate or hidden landmarks. They are not confidence intervals. The foot back width has only the picking floor because its single span determines the scale.

- **[LG‑01](../../design/legs/images/README.md)** uses a least-squares line through hip, knee and ankle at 9.20, 5.10 and 1.00 m. The sole falls 755–811 mm below fitted zero. The joint rows alone agree within about 22 mm. Horizontal scale fits maximum thigh and calf spans together through zero. Front and back use widths of 2.15 and 2.00 m, side uses depths of 2.00 and 2.40 m including the calf thrusters. The front leaders still print the older dimensions. Their 200 and 208 px spans would give 93 and 104 px/m at the new widths. They miss the widest edges and serve only as residual checks. The placeholder foot below Z 1.45 is hatched. The knee cylinders must run to the shin, and the drawing cannot locate the three lug carriers, lifting pads or guard interfaces reliably.
- **[FA‑02](../../design/legs/foot-and-ankle/images/README.md)** is unapproved. The sole anchors Z and the 1.60 guard and 1.00 pivot jointly determine scale. The crossbar estimates the pivot in front and back. Use the visible 3.36 length or 1.46 width, checking printed arrows where available. Side and plan use the 0.90 heel offset. The apparent side flange is 250 mm forward of this axis. The plan hinge gap is about 360 mm too far forward. The heel resembles the front cover, and guard, drive, seam and roof details drift. Use the mechanism specifications for fasteners, rails, axle and joint stacks. The exploded drawings are outside this comparison.
- **[Turnaround](../../design/visual-design/turnaround/README.md)** uses the complete crest-to-ground height and a joint fit of horizontal envelope spans. Shoulder, helmet, waist, hip, knee and ankle landmarks check the fit. Fixed hip edges are estimates under the guards. Keep the joint datums even when the art moves them.

To rebuild the [masks](masks/) and calibration, run `models/reference/work/env/bin/python models/reference/src/calibrate.py`. Inspect each binary PNG against its green fill and red boundary in `*_overlay.png`. The `*_trace.png` files preserve the original crops. The extractor rejects blue ink, erases leaders and shadow regions, bridges known interruptions, closes small leaks, keeps the main connected component and fills enclosed holes. Very fine projections, pale edges and open slots a few pixels wide can be lost. Recheck the hand-picked coordinates if any source changes.

## Reading a report

Each output directory has a `report.json`, full-size overlays and a one-page `summary.jpg`. Red is the sheet, cyan is the model. Hatching marks excluded regions. Cautions remain scored. The full ROI includes even the hatched area. Use `without_exclusions` for the additional LG‑01 comparison above the placeholder foot.

- **IoU** divides intersecting foreground pixels by their union. One means identical filled silhouettes. The checker thresholds render alpha at 50% and fills enclosed holes on both sides.
- **Distances** sample the inner four-neighbour boundary before restricting it to the ROI. Both sets of samples stay inside the range, without adding artificial cut edges. Each point finds its nearest opposing boundary pixel using independent mm-per-pixel scales. The mean, 95th percentile and maximum are directional. Look at both. Missing contours give null distances, and empty unions give null IoU.
- **Bands** use the largest outermost span of any row in each 0.25 m interval, clipped to the requested half-open Z range. Side reports depth. A plan has no observable Z, so `foot_top` uses Y stations and X widths and rejects `--z`. Run an elevation alongside it for heights. Component envelopes are maximum sizes, indexed by band midpoint. Leg extents follow LG‑01 armour stations. Hip and waist ranges are approximate lookup regions. A full figure can span two legs, arms or overlapping components. Compare a component limit only with the corresponding isolated span. The thigh and calf taper towards 1,550 and 1,500 mm respectively. The design gives no universal taper curve.

## Proposed review thresholds

The baseline columns use the revised calibration. The proposed thresholds remain the original review targets, so the narrower LG-01 scene now falls below several of them. Keep the IoU floor and larger directional p95 together. Inspect any failure against the cautions and envelope table. These values do not establish mechanism clearance, assembly or user approval. Whole-mannequin thresholds do not apply to an isolated leg on the turnaround.

| Comparison | Baseline IoU | Worst p95 mm | Proposed IoU ≥ | Proposed p95 ≤ mm |
| --- | ---: | ---: | ---: | ---: |
| [Leg](baseline/leg/report.json) side, above foot | .703 | 490 | .71 | 540 |
| Leg front, above foot | .796 | 430 | .84 | 360 |
| Leg back, above foot | .792 | 411 | .86 | 360 |
| [Thigh](baseline/thigh/report.json) side | .778 | 444 | .82 | 440 |
| Thigh front | .808 | 446 | .82 | 380 |
| Thigh back | .794 | 420 | .85 | 380 |
| [Foot](baseline/foot/report.json) side | .745 | 404 | .73 | 420 |
| Foot front | .736 | 235 | .72 | 250 |
| Foot back | .736 | 221 | .72 | 240 |
| Foot top | .892 | 229 | .88 | 240 |
| [Mannequin](baseline/robot/report.json) front | .785 | 559 | .77 | 580 |
| Mannequin side | .793 | 484 | .78 | 510 |
| Mannequin back | .791 | 556 | .78 | 580 |

Raw whole-leg IoU including the placeholder is .615 side, .731 front and .729 back. The [10% wider copy](baseline/wide/summary.jpg) gives .615, .779 and .785. X scaling leaves the side projection unchanged. Above the foot the wider front and back score .848 and .855. The [sensitivity check](baseline/sensitivity.json) now expects both raw width scores to improve by over .01 because the original model is narrower than the revised envelopes. It also records the unchanged input hash. The [identity check](baseline/identity/report.json) gives IoU 1 and all distances zero on all ten masks.

Run `sh models/reference/src/baseline.sh` to refresh the evidence. The script checks mesh counts, identity, X sensitivity and the input checksum. It saves the scaled parent and tracing setup only under ignored `work/`. The optional [mannequin](../silhouette-mannequin/README.md) baseline uses the existing local scene without its person and scale markers. That scene is ignored by Git, so the script leaves those reports alone if it is absent.
