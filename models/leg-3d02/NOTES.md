# LG-01-3D-02 · Left knee and thigh armour

Look demo 0d, run 1 · 2026-12-20 · Blender 5.2.3 LTS, background only

[Editable scene](leg-3d02.blend) · [Knee GLB](output/leg-3d02-knee.glb) · [Thigh GLB](output/leg-3d02-thigh-armour.glb) · [Hero](output/knee/round-3/hero.png) · [Three views](output/knee/round-3/comparison.jpg) · [Exploded comparison](output/knee/round-3/exploded-comparison.jpg) · [Mounts](output/knee/round-3/mounts.jpg) · [Travel](output/knee/round-3/travel.jpg)

## Knee · Round 3

The guards now span **1.626 m** across the 1.559 m thigh end. The hinge stays on the leg axis at Z 5.10 m. **The provisional 0–120° sweep clears the armour with the drive removed.** The inherited cylinders reach their retracted length near 40°. Resolve the drive geometry in the cylinder run before treating this as powered travel.

### Shape and finish

[Front](output/knee/round-3/front-comparison.jpg) · [Side](output/knee/round-3/side-comparison.jpg) · [Back](output/knee/round-3/back-comparison.jpg) · [Joint](output/knee/round-3/joint.png) · [Bare fork](output/knee/round-3/fork.png) · [Retainer](output/knee/round-3/cap.png)

The saved scene is the source. Each external shape starts with two closed outlines in the packed calibrated LG-01 views. I extruded each profile 4 m along its sightline, kept the exact Boolean intersection and retained the mesh and its `crop_outlines_px` in the file. Each armour object's `trace_mesh` points to its blank. LG-300 and LG-330 use front and side. The trailing blades of LG-320-L and LG-325-L use back and side. I refolded the shield around its ridge, rounded the cover stack about the axle and extended the fork seats into the guard returns. The bearing and flange stack follows the [knee interfaces](../../design/legs/knee.md).

The two sheets give different answers for width. At the drawn hinge row the calibrated front masks span about 1.35 m on LG-01 and 1.60 m on the turnaround. I used the turnaround and the width of the finished thigh to set the stance, keeping the stepped hubs from LG-01. The old guard limit was X ±0.670 m. The new outer rims reach ±0.813 m. Transport pads and workshop clearance need a separate fit check.

I appended Well M24, Bolt M24, Washer M24, Bolt M12, Washer M12, Bearing and Axle cap from [the approved kit](../kit/kit.blend). The fork bolts have longer shanks. The retaining screws have recessed hex sockets. The stepped bearing face and axle drive use reprofiled kit details. Knee materials are K.Ivory, K.Ochre, K.Frame, K.Gap, K.Steel, K.Rubber and K.Bronze. [finish(mesh)](../kit/src/finish.py) supplies the linear COLOR_0 masks and Detail UV0 for the existing shader. Fixed features such as lips, face plugs and ribs are part of their parent mesh. Some closed shells overlap within one manufactured part.

### Parts and seats

Dimensions below are in mm unless marked. Leg-local axes are +X inward, +Y forward and +Z up. The pivot is (0, 0, 5.10) m along X. For the full figure translate the left leg by −1.10 m in X.

| Part | Qty | Detail and interface | Triangles each |
| --- | ---: | --- | ---: |
| LG-110-L | 1 | Detachable fork, relieved cheeks, Ø210 bores, stepped side bosses and integral guard lugs. The 680 × 600 × 40 flange meets LG-120 at Z 5.920 m. | 34,120 |
| LG-H24100 / W-24 | 4 pairs | M24×100 down through the spar at X ±250 and Y ±200. The isolated joint shows these at their spar seats. | 240 / 160 |
| LG-130 | 2 | Bronze-lined journal rings Ø298/204 × 120 at X ±210 in the upper shin barrel. | 5,120 |
| LG-135 | 2 | Thrust faces Ø360/204 × 75 at X ±317.5, leaving 5 to each fork cheek. | 3,072 |
| LG-140 | 1 | Ø200 journal across X ±500, outboard shoulder and drive. The inboard end steps down to Ø198 so it can pass through both bearings. | 4,344 |
| LG-150 | 1 | Ø300 × 35 inboard retaining cap with raised steel rim. | 1,796 |
| H-12050 / W-12 | 2 pairs | M12×50 at Z 5.10 m ±74 mm with 2.5 mm washers. | 280 / 160 |
| LG-300 | 1 | 802 wide, Z 4.480–5.717 m. Folded ochre nose, ivory facets, four front wells, relieved back, twin ribs and recessed lower strike. | 13,732 |
| LG-310 | 1 | Ribbed bridge with open webs and two keyed crossbars. Root plate bears on the upper shin at Y 326, X ±163, Z 4.550 and 4.718 m. | 3,664 |
| LG-320-L / LG-325-L | 1 each | Outer and inner blades with folded rear edges and annular keepers. Their aft edges reach Y −715 and −692 respectively. | 10,900 |
| LG-330 | 2 | Recessed face, seal, race and plug. Ø420 pilot enters a Ø424 seat. The guard lip captures the cover shoulder at absolute X 759. Face sits about 19 behind the lip. | 13,932 |

**Provisional allocations** add 24 instances to the 25 [listed parts](../../design/legs/leg-components.csv). The fork itself provides the guard receivers. The bracket is the existing LG-310. All new hardware uses the thigh's proposed families and the existing washer size.

| Part and instances | Qty | Use | Triangles each |
| --- | ---: | --- | ---: |
| LG-H24090-A__009–016 | 8 | Captive M24×90, two on each guard and four on the shield | 432 |
| LG-H24090__017–020 | 4 | Plain M24×90 at the LG-310 root | 240 |
| W-24__029–040 | 12 | 4 mm washers for the two rows above | 160 |

### Mounting and removal

Work with the neutral leg supported and clear on both sides. The pull distances assume the other leg is out of the way. All three closures use two 44 × 58 locating tabs projecting 30 into 48 × 62 sockets 35 deep. Their captive screws engage 32 beyond the sleeve. The model uses clearance bores and smooth shanks. Threads, tightening tools and load capacity remain open.

1. Support each closure, back the captive screws out 34 and leave the washers seated. The collars stay inside the sleeves. Draw LG-300 forward (+Y), LG-320-L outboard (−X) and LG-325-L inboard (+X). Each clears the thigh and the neutral cylinder envelopes independently. The [mounting study](output/knee/round-3/mounts.jpg) shows 430 of outer guard withdrawal.
2. After its guard comes off, pull each LG-330 straight off on that same side. For axle access, remove the two inboard H-12050 screws, W-12 washers and LG-150 along +X. Support the shin and pull LG-140 along −X.
3. To take off LG-310 after the shield, extract each root screw 110 forward, then sideways toward its own side. Repeat for the washers. A long straight pull strikes the upper crossbar at about 430. Pull the bare bracket forward.
4. Reverse the paths for fitting. Insert the axle from outboard. Seat both covers before fitting the guards. Align each closure on its keys before tightening.

The [fit audit](src/knee_fit.py) checked closed edges and winding, 18 screw and washer pairs, and 49 contact pairs that separated on a 0.1 mm lift. It sampled 223 distances through 1.2 m on each full pull, with separate checks for screw release and the two-stage bracket hardware path. No sampled crossings remained. The [report](output/knee/fit.json) includes the distances and contact pairs.

### Provisional flex and limits

[0°, 60°, 120°](output/knee/round-3/travel.jpg) · [Limit view](output/knee/round-3/flex.png) · [Clearance report](output/knee/fit.json)

LG-300 and LG-310 rotate with the shin about −X. The covers, guards and fork stay on the thigh. The audit bounds each moving triangle at the midpoint of an interval by the maximum vertex radius times half the angular span in radians. It subdivides unresolved intervals and compares surface separation with the remaining motion bound. Endpoint distances use vertex-to-face and edge-to-edge minima on the evaluated meshes, including attached hardware. All tested armour pairs clear throughout the provisional range.

| Closest surfaces, mm | 0° | 120° |
| --- | ---: | ---: |
| Shield to thigh armour | **238.68** | 1,151.64 |
| Guards and covers to thigh armour | 260.09 | **260.09** |
| Shield to guards and covers | 385.78 | 385.84 |
| Bracket to thigh armour | 392.92 | 901.12 |
| Bracket to guards and covers | 526.91 | 476.00 |
| Shield and bracket to fork, axle and retainer | 203.85 | 203.75 |
| Upper shin stub to fork | 80.00 | 80.00 |
| Guards and covers to LG-340/345/346 | 29.68 | Drive removed |

The two unchanged LG-01 drives and their mounts remain as neutral context. The [specified eyes](../../design/legs/knee.md) are 2,100.48 mm apart at rest, 1,650.54 at 40°, 1,636.73 at 41° and 467.73 at 120°. The 1,650 mm retracted length rules out 120° with that arrangement. The flex studies omit the drives and mounts. LG-100-L is a partial upper barrel and receiver only. Full shin, calf, cylinder motion, eye hardware and loaded travel remain for later work.

### Outline and visible differences

[Knee LG-01](output/knee/round-3/outlines/leg/report.json) · [LG-01 overlays](output/knee/round-3/outlines/leg/summary.jpg) · [Knee turnaround](output/knee/round-3/outlines/robot/report.json) · [Turnaround overlays](output/knee/round-3/outlines/robot/summary.jpg) · [Thigh LG-01](output/detail/round-8/outlines/leg/report.json) · [Thigh turnaround](output/detail/round-8/outlines/robot/report.json)

Both bands use the same 161 installed meshes, including the 13 context objects. The [knee band](../reference/README.md) covers Z 4.60–5.90 m and the thigh covers 5.90–9.30 m. The larger directional p95 is shown in mm. All six thigh IoUs increased. The front and rear p95 errors grew by 0.52–7.98 mm, while both profiles improved. All three LG-01 thigh views still meet both proposed thresholds.

| View | Knee IoU | Knee p95 | Thigh IoU 7 → 8 | Thigh p95 8 |
| --- | ---: | ---: | ---: | ---: |
| LG-01 front | .829553 | 301.43 | .882680 → .884322 | 300.44 |
| LG-01 side | .912358 | 374.76 | .870714 → .882214 | 315.52 |
| LG-01 back | .841726 | 277.31 | .877933 → .879197 | 277.89 |
| Turnaround front | .729959 | 776.89 | .809297 → .814254 | 655.00 |
| Turnaround side | .677296 | 803.74 | .728882 → .739713 | 613.96 |
| Turnaround back | .705567 | 833.09 | .797684 → .802627 | 660.33 |

The viewing boards use square pixels at 400 px/m, scale each drawing uniformly by its vertical calibration and align the drawn hinge for inspection. The scored masks retain their original calibration and world coordinates. The turnaround hinge falls 28–29 px above the fixed datum, roughly 0.53 m. That brings calf armour into its scored region. LG-01 also exaggerates horizontal spans relative to height. The shield appears slimmer than the raw drawing, the front hubs project beyond the calibrated LG-01 contour, and the open space above and below the hinge exposes more frame. The missing shin shell is particularly visible from behind. The cylinders terminate on the shin as specified.

[First study](output/knee/round-1/iteration.jpg) · [Second study](output/knee/round-2/iteration.jpg) · [Final comparison](output/knee/round-3/comparison.jpg). The first study exposed a malformed guard bevel. The final studies show the restored blade outlines, recessed hub detail, keyed mounts and shield travel. These are modelling checks. Independent review and in-game inspection remain open.

### Export and verification

[Knee inventory](output/knee/triangles.csv) · [Thigh inventory](output/detail/triangles.csv) · [Knee checksums](output/knee/SHA256SUMS) · [Thigh checksums](output/detail/SHA256SUMS)

| Merge group | Instances | Triangles |
| --- | ---: | ---: |
| knee_joint | 19 | 59,124 |
| knee_armour_shell | 21 | 68,132 |
| knee_armour_brackets | 9 | 5,264 |
| **Knee** | **49** | **132,520** |
| thigh_armour_shell | 61 | 103,456 |
| thigh_armour_brackets | 38 | 20,072 |
| **Thigh** | **99** | **123,528** |
| **Both exports** | **148** | **256,048** |

Each collection exports separately, Y-up, one node per physical instance with matching name and `instance_id`. The CSVs give the count and owner of every instance. Keep `rigid_body` as a second batching boundary inside each knee merge group so the shin can turn. Vector extras use Blender coordinates and convert to glTF as (x, z, −y). The [export audit](src/detail_export.py) reads back the nodes, extras, kit materials, normals, UV0, COLOR_0 and triangle counts. The four existing W-24 fork washers carry `provisional=false`. Correcting their flags after rendering left the binary geometry buffers of both exports identical.

From this directory, run the commands below to check the scene and rebuild the exports. The [knee rig](src/knee_render.py) uses `SHOTS`, `CAPTURE_DIR` and `SPP`. Final Cycles views use 12 samples, with 10 for the fork, retainer and travel sequence. [Comparison boards](src/knee_boards.py) take round number 3. The [knee](src/knee_outline.py) and [thigh](src/detail_outline.py) outline scripts create fresh evidence directories and refuse to overwrite a recorded run.

```sh
b=/opt/homebrew/bin/blender
"$b" --background leg-3d02.blend --python-exit-code 1 -P src/knee_fit.py -- work/knee/fit.json
"$b" --background leg-3d02.blend --python-exit-code 1 -P src/detail_fit.py
"$b" --background leg-3d02.blend --python-exit-code 1 -P src/detail_export.py -- --knee
"$b" --background leg-3d02.blend --python-exit-code 1 -P src/detail_export.py
```

## Thigh · Round 8

[Rear seams](output/detail/round-8/fix-returns.jpg) · [Lower wedge](output/detail/round-8/fix-wedge.jpg) · [Rear three-quarter](output/detail/round-8/rear.png) · [Outer](output/detail/round-8/outer.png) · [Inner](output/detail/round-8/inner.png) · [Fit](output/detail/fit.json)

LG-220-L and LG-225-L turn in from Z 8.102 m, about 40 mm by the crown. Rolled shoulders follow the cheek slopes. The ivory bevels continue down over the drive triangles with one main kink and an open rear service channel. LG-210-L carries the single tapered side-facing ochre wedge at Z 6.10–6.35 m. LG-225-L stays plain. The front outriggers are LG-260-A (outer) and LG-260-B (inner), including fastener ownership.

The [profile scan](output/detail/round-8/reveal.json) measured 229 rows per side. Median dark returns are 24 mm outer and 25 mm inner, with 19–31 mm between the 10th and 90th percentiles. The lips and kink still vary from 6 to 45 mm. The [rear scan](output/detail/round-8/ray-scan.json) found zero misses in 1,377,119 rays. Both front seams retain a 23 mm median. All five plates cleared 92 sampled withdrawals apiece with the knee installed. Spare beyond the R80 hip corridors is 53.56 / 115.54 / 53.09 mm for LG-240 / 242 / 244. The first fell from 85.28 mm. Neutral cylinder clearance remains 107.49 mm outer and 27.33 mm inner.

---

## Stage 2 · Fix round 2 · Independent review 2 · Round 7

[Editable scene](leg-3d02.blend) · [Thigh GLB](output/leg-3d02-thigh-armour.glb) · [Comparison board](output/detail/round-7/comparison.jpg) · [Exploded plates](output/detail/round-7/exploded.png) · [Hangar view](output/detail/round-7/hero.png) · [Mounts](output/detail/round-7/mounts.jpg) · [Checksums](output/detail/SHA256SUMS)

Round 7 is the baseline for the two profile fixes above. The [second review](output/detail/review-r2.md) judged round 6. Its seven findings correspond to the seven comparisons below. The inventory and removal sequence in the stage 2 record still apply.

### 1 · Rear cover joints

[Before and after](output/detail/round-7/fix-1-returns.jpg) · [Outer profile](output/detail/round-7/outer.png) · [Inner profile](output/detail/round-7/inner.png)

LG-220-L and LG-225-L each carry an 18 mm dark return stepped inward and folded forward behind the cheek. At the diagonal cutaway, a tapered backing web on the cheek closes the last stretch to the lower bevel. It leaves sideways with the cheek, keeping both rear covers free to travel straight aft. The centre service channel stays open. Both bright-background profiles show a continuous dark joint. It widens near the top corner and over the drive relief.

The [ray scan](src/detail_rear_scan.py) tests each cheek and its own cover alone, from X ±2 m to the centre plane. It sweeps the rear joint on a 1 mm grid in Y and Z. At Z 7.00 m all 15 rays at Y −844 through −830 mm missed both pairs in [round 6](output/detail/round-7/ray-scan-before.json). All hit in [round 7](output/detail/round-7/ray-scan.json). The scan runs from the bevel to the trailing corner of each cheek and stops at the aft silhouette on each row.

| Pair | Z range, mm | Round 6 misses | Round 7 misses / rays |
| --- | --- | ---: | ---: |
| LG-210-L and LG-220-L | 6062–8353 | 84,587 | 0 / 687,452 |
| LG-215-L and LG-225-L | 6062–8351 | 86,173 | 0 / 686,144 |

### 2 · Brow and shoulders

[Before and after](output/detail/round-7/fix-2-shoulders.jpg) · [Front](output/detail/round-7/front.png) · [Side](output/detail/round-7/side.png)

Raised the main change of plane beside both joints from Z 7.68 to about 7.82 m. It now falls toward the front inserts at 7.63 m and the rear corners at 7.59 m. The upper bend is at 8.16 m. The central brow rises to 8.51 m with short bevels dropping to 8.35 m at the shoulders. The angled planes show in the neutral views without an engraved boundary. The front laps retain a median 23 mm reveal and passed the existing daylight check.

### 3 · LG-200 face

[Before and after](output/detail/round-7/fix-3-strips.jpg). Raised the paired gunmetal strips from 15 to 42 mm along the local depth axis and widened their bevels from 8 to 14 mm with steel along the long edges. Removed the fine groove above the upper bolt pair. A shallow change of plane remains visible there.

### 4 · LG-210-L corner and hatch

[Before and after](output/detail/round-7/fix-4-corner.jpg) · [Service field](output/detail/round-7/service.png) · [Grip](output/detail/round-7/grip.png)

The ochre shoe crosses the leading bevel and bends down the shoulder to expose its short end. Changed the narrow insert beside the hatch to kit grey. Fitted the rim to the new plane while retaining the hatch seating plane, four fasteners, latch, stencil, numeral and recessed grab rail. The grip centre has 93.4 mm behind it. Projected ochre measures 1.39% outer, 0.02% inner, 0.38% front, 1.06% rear and 1.17% front three-quarter on the 10 mm grid.

### 5 · LG-215-L inset

[Before and after](output/detail/round-7/fix-5-inset.jpg). The inset now leans aft about 106 mm over 638 mm of height, following the taper. The inner plate keeps its plain field and both mounting pairs.

### 6 · Rear slot ledges and tip marks

[Before and after](output/detail/round-7/fix-6-ledges.jpg) · [Rear](output/detail/round-7/back.png)

Added a projecting lip with a recessed underside above each slot. Both catch a light edge with a shadow beneath. Reduced the two red bars to about 47% of their former linear size. The single lower ochre wedge stays on LG-220-L.

### 7 · Bracket uprights

[Before and after](output/detail/round-7/fix-7-stays.jpg) · [Plates removed](output/detail/round-7/stays.png)

Deepened the long cheek stays from 55 × 48 to 70 × 82 mm and the rear stays from 66 × 56 to 75 × 86 mm through the braced span. The feet, sockets, screw axes and removal order are unchanged. This is a visual support revision. Structural capacity remains untested.

### Mechanical checks and export

[Fit report](output/detail/fit.json) · [Triangle inventory](output/detail/triangles.csv) · [Socket](output/detail/round-7/socket.png) · [Release](output/detail/round-7/release.png) · [Captive heads](output/detail/round-7/face.png)

- The envelope measures 2.1486 × 1.9995 m, with a 1.5591 m width at Z 6.00 m and 202.15 mm between mirrored thighs. Depth changed by +0.17 mm. Spare beyond the finite R80 hip corridors measures 85.28 / 115.54 / 39.49 mm for LG-240 / 242 / 244. LG-340 clearance remains 107.49 mm outer and 27.33 mm inner.
- The [fit audit](src/detail_fit.py) checked winding and closed edges, all 44 washer pairs, 99 detected bearing contacts, 59 mm retraction and 92 withdrawal distances per plate through 1.2 m. No sampled crossings. The swept bounds cleared all three hip corridors. Maximum deviation over 196 control quads was 0.002 mm. The returns and webs overlap their own skins as fixed manufacturing details.
- The [export audit](src/detail_export.py) verified 99 identities, kit materials, normals, UV0, COLOR_0 and triangle counts in the GLB. Shell and hardware total 102,480 triangles, brackets and hardware 20,072, combined 122,552. Compared with round 6, all 88 fastener and washer meshes, axes, seats and owners match, as do the nine context meshes. The two front bracket meshes differ by less than 0.001 mm from reseating at mesh precision.

### Outline and presentation review

[LG-01 summary](output/detail/round-7/outlines/leg/summary.jpg) · [LG-01 report](output/detail/round-7/outlines/leg/report.json) · [Turnaround summary](output/detail/round-7/outlines/robot/summary.jpg) · [Turnaround report](output/detail/round-7/outlines/robot/report.json)

| Z 5.90–9.30 m, 108 meshes | Round 6 IoU | Round 7 IoU | Round 7 worst p95, mm |
| --- | ---: | ---: | ---: |
| LG-01 front | .882346 | .882680 | 298.53 |
| LG-01 side | .874430 | .870714 | 333.20 |
| LG-01 back | .877046 | .877933 | 277.37 |
| Turnaround front | .805768 | .809297 | 652.34 |
| Turnaround side | .732491 | .728882 | 615.33 |
| Turnaround back | .795139 | .797684 | 652.35 |

Side overlap fell by 0.37 percentage points on LG-01 and 0.36 on the turnaround. Front and back improved in both comparisons. All LG-01 views pass both [thigh thresholds](../reference/README.md). The exposed neck and absent neighbouring guards still dominate the outline differences.

I inspected the comparison board, exploded view, seven strips, both profiles, service and grip studies, mount views, hero and both outline summaries. The shoulder slopes are clearest in the flat side views. The front strip bevels catch more light in the hangar view. Both rear slots retain their dark openings and the withdrawn cover exposes its tab and captive pair. The dark return is broader at the crown than the front seam.

Round 7 uses full-size 16-sample headless Cycles renders. The [rig](src/detail_render.py) and [boards](src/detail_boards.py) use the same `CAPTURE_DIR`. The [strip tool](src/detail_strips.py) takes `7` and the directory of matching `inner` and `stays` renders from the unchanged round 6 scene. Other before views come from the round 6 boards. Recheck the rear laps from this directory with the command below. Use an output path in `work/` to preserve the recorded evidence.

```sh
/opt/homebrew/bin/blender --background leg-3d02.blend --python-exit-code 1 -P src/detail_rear_scan.py -- work/rear-scan.json
```

The checks cover the neutral pilot and the stated withdrawal sequence. Articulation, two-leg servicing, inherited frame conflicts, independent judgement and hangar approval remain open.

---

## Stage 2 fix · Independent review 1 · Rounds 5–6

[Editable scene](leg-3d02.blend) · [Thigh GLB](output/leg-3d02-thigh-armour.glb) · [Comparison board](output/detail/round-6/comparison.jpg) · [Exploded plates](output/detail/round-6/exploded.png) · [Hero](output/detail/round-6/hero.png) · [Mounts](output/detail/round-6/mounts.jpg) · [Checksums](output/detail/SHA256SUMS)

Round 6 was the input to review 2. The [independent review](output/detail/review-r1.md) covers round 4. The stage 2 record below this section describes that earlier model. The removal order and inventory assignments are unchanged.

### Changes against the [armour sheet](../../design/legs/images/lg01-armor-v3.jpg)

| Before and after | Change |
| --- | --- |
| [1 · Ochre](output/detail/round-6/fix-1-ochre.jpg) | Restored ivory shoulders, crowns and tips. LG-210-L carries a small raised corner pad and the grip. LG-220-L carries the only lower wedge, clear of the tip well. Ochre in the thigh export projects to 1.23% outer, 0.02% inner, 0.36% front, 0.85% rear and 1.02% front three-quarter on a 10 mm grid. The whole-robot target applies across all components. |
| [2 · Plate surfaces](output/detail/round-6/fix-2-faces.jpg) | Rebuilt the five face layouts as planar quad strips with distinct ridges, nominal 60–120 mm main chamfers and small edge breaks. The LG-200 shield has a clipped border rising to both shoulder breaks. The upper planes climb to the shared crest at each side joint. Kept both gunmetal inserts, the warning, latch and kit wear. Flat broad faces and weighted normals on the edge detail control the highlights. |
| [3 · Joints](output/detail/round-6/fix-3-joints.jpg) | Extended the dark returns from hem to crown behind the LG-200 splits. Side rays at 1 mm intervals across each joint, every 10 mm in height from 5.76 to 8.50 m, found no daylight. The visible dark strip measures 23 mm median on both sides, 21–23 mm outer and 18–23 mm inner including the turns. |
| [4 · Rear covers](output/detail/round-6/fix-4-covers.jpg) | Opened the channel diagonally below Z6.61 m. Both covers have clipped tips and upper corners, a 22 mm step above the paired slots and backing on the cheeks. Kept the central guard exposed. |
| [5 · Rail](output/detail/round-6/fix-5-rail.jpg) | Replaced the marker with the [kit grip](output/detail/round-6/grip.png) on two feet in a recessed tray. Used half-size sections and extended the straight span to put the shoes 496 mm apart. The centre ray measures about 93 mm behind the grip. Shifted the [service field](output/detail/round-6/service.png) 27 mm forward to seat the tray on the flat. Retained four hexes, flush latch, stencil and unit number. |
| [6 · Inner cheek](output/detail/round-6/fix-6-inner.jpg) | Moved the long insert 237 mm aft towards the return. Removed the second unit number and red block. Retained both pairs of mounting screws and both keys. |
| [7 · Bolt groups](output/detail/round-6/fix-7-wells.jpg) | Checked the five outlines separately. Added small shoulder and low wing wells to LG-200, staggering the existing lower ties along the slope. Both cheeks gain a rear crown well and a leading toe well. Each rear cover gains a well near the upper channel corner and one at the foot. These 12 fixed kit M24 wells and the rail hardware belong to the plates. The deeper captive mounting pairs still clear the drives. |

The scene retains the traces, folded meshes and five new unlinked control meshes, named by the plates’ `quad_cage` properties. The [fit audit](src/detail_fit.py) measured at most 0.002 mm deviation from the face planes on 184 control quads. Cutouts, lips, returns and kit fittings are in the finished meshes. Chamfer widths vary at mitres and clipped ends. The nominal 32 mm wall and separate overlapping manufacturing details remain modelling conventions.

### Fit and delivery

[Fit report](output/detail/fit.json) · [Triangles by instance](output/detail/triangles.csv) · [LG-01 outlines](output/detail/round-6/outlines/leg/summary.jpg) and [report](output/detail/round-6/outlines/leg/report.json) · [Turnaround outlines](output/detail/round-6/outlines/robot/summary.jpg) and [report](output/detail/round-6/outlines/robot/report.json)

- The five plates span 2.1486 × 1.9994 m. The width at Z6.00 m is 1.5591 m. Two mirrored thighs leave 202.15 mm between them.
- Spare beyond the finite R80 hip corridors is 81.78 / 108.72 / 39.49 mm for LG-240 / 242 / 244. LG-340 clears by 107.49 mm outer and 27.33 mm inner. The inherited conflicts inside the frame remain outside this repair.
- The audit checked closed edges, winding, 44 washer pairs, 98 detected bearing contacts, 59 mm screw release, 92 withdrawal samples per plate through 1.2 m and swept bounds against the hip corridors. No sampled crossings. Two hatch washers (W-24__014 and W-24__016) missed the exact-contact test by 0.00012 mm at their seats, within mesh coordinate precision. This covers the neutral pose and the removal order below. Joint travel and two-leg servicing remain open.
- The [export audit](src/detail_export.py) read back all 99 identities and checked kit materials, normals, UV0 and COLOR_0. Shell and hardware total 102,084 triangles, brackets and hardware 20,072, combined 122,156. The five plates in number order use 26,518 / 25,340 / 11,350 / 11,168 / 11,132 triangles.

| Z5.90–9.30 m, 108 meshes | Round 4 IoU | Round 6 IoU | Round 6 worst p95, mm |
| --- | ---: | ---: | ---: |
| LG-01 front | .886831 | .882346 | 347.38 |
| LG-01 side | .878972 | .874430 | 297.09 |
| LG-01 back | .881245 | .877046 | 322.70 |
| Turnaround front | .804132 | .805768 | 687.66 |
| Turnaround side | .735166 | .732491 | 627.28 |
| Turnaround back | .791432 | .795139 | 714.21 |

LG-01 overlap fell 0.42–0.45 percentage points. All three views clear both [thigh thresholds](../reference/README.md). The largest differences still surround the exposed neck and missing neighbouring guards. The turnaround scores include these neighbours inside the scoring window.

### Inspection record

[Round 5](output/detail/round-5/comparison.jpg) showed the lower wedge crossing a well and the shield border fading into the wing. Round 6 separates the wedge from the well, steepens the shield border, limits cavity shading across broad ivory faces and moves the rail tray off the aft fold.

I inspected the final comparison, exploded view, seven strips, both outline summaries, service and mount close-ups and the hero. The shield border is subtle under broad front light and clearer under the oblique hangar lighting. The dark return runs to the ends of both front joints. The aft edge of each cheek still separates visibly from the rear cover in side view, particularly at the drive cutaway. The [outer view](output/detail/round-6/outer.png) shows the different grip and rub pad profiles. The [socket](output/detail/round-6/socket.png), [release](output/detail/round-6/release.png) and [face](output/detail/round-6/face.png) studies show the two upper seats, projecting key, retracted heads and retained wear at 360 mm withdrawal. Fresh independent judgement and hangar approval are pending.

The before/after strips use the unchanged round 4 boards and two matching views rendered from a copy of the original round 4 scene. Round 5 images are JPEGs up to 1600 px wide at quality 85. Round 6 uses full-size 16-sample Cycles renders. The [render rig](src/detail_render.py) and [boards](src/detail_boards.py) share the optional `CAPTURE_DIR`. [Strip layout](src/detail_strips.py) takes a new round number and the directory containing the round 4 outer and grip captures. The [outline check](src/detail_outline.py) writes a fresh numbered directory. The fit, export and checksum commands below apply to the current delivery.

---

## Stage 2 · Removable thigh armour · Round 4 history

[Editable scene](leg-3d02.blend) · [Y-up GLB](output/leg-3d02-thigh-armour.glb) · [Comparison board](output/detail/round-4/comparison.jpg) · [Hangar view](output/detail/round-4/hero.png) · [Mounting study](output/detail/round-4/mounts.jpg) · [Fit report](output/detail/fit.json) · [Per-instance triangles](output/detail/triangles.csv) · [Hashes](output/detail/SHA256SUMS)

### Construction and finish

The Blender scene is the source. I kept the revision-2 traces, folded control meshes and leg-local datums. The finished objects incorporate the evaluated 32 mm walls, folded returns, broken edges, actual openings, fitted inserts, inner stiffeners, socket bosses and weighted normals. The recessed cheek laps back the long seams. Parts of the frame remain visible between the rear covers. Fixed manufacturing details share the plate mesh. Some of these solids intentionally overlap, as in the kit. The meshes are for assembly and rendering, not single fused fabrication solids.

I appended assets and materials from [kit v2](../kit/README.md). **Well M36** supplies the mounting lips, seats and hardware. **Well M24**, **Bolt M24** and **Washer M24** supply the smaller groups. I shortened the straight portions of **Hatch** around its four wells and moved the latch with the door edge. A second copy of the paddle and cup sits horizontally in the front plate. **Slot** supplied the dark blind pockets and liners, with elongated rub pads on the vertical ones. **Panel line** supplied the recessed channels. **Bar**, **Caution** and **Unit** supplied the paint marks.

All 99 export meshes use the kit's K.Ivory, K.Frame, K.Ochre, K.Gap, K.Grey, K.Steel or K.Red. I ran [finish(mesh)](../kit/src/finish.py) after the edits for the linear COLOR_0 corner masks and dominant-axis Detail UV0. The Blender texture is packed. Bind the existing [kit shader](../../game/workshop/scripts/robot_kit_finish.gdshader) and shared [surface.png](../kit/textures/surface.png) in the game. An ordinary glTF viewer can show the masks as colour. The [export check](src/detail_export.py) reads back the binary, including node names, extras, attributes, mask ranges and triangle counts.

### Plates and removal

These are proposed connections for the breakdown. Dimensions below are in mm. Work on a supported neutral left leg with access on both sides. +X is inward, +Y forward, +Z up. A straight 1.2 m inward pull requires the other leg out of the way. The 201.30 mm neutral gap between thighs is insufficient for that procedure after docking.

| Plate | External detail | Bracket and withdrawal | Triangles |
| --- | --- | --- | ---: |
| LG-200 | Faceted shoulders, dark sloping inserts, lower bar, flush latch and two small corner pairs | LG-260-A and LG-260-B, +Y independently | 21,436 |
| LG-210-L | Clipped ochre crown insert, dark stile, recessed service field, latch, caution stencil and grey 01 | LG-265-L, −X with LG-200 and LG-220-L off | 18,740 |
| LG-215-L | Matching crown, long recessed insert, grey 01 and short bar | LG-266-L, +X with LG-200 and LG-225-L off | 8,738 |
| LG-220-L | Wider rear cover, upper and lower pairs, horizontal slot, channel seam and ochre lower corner | LG-270-L, −Y independently | 8,486 |
| LG-225-L | Narrower rear cover with its own bolt spacing, slot, seam and ochre tip | LG-271-L, −Y independently | 8,488 |

Support the plate. Back its four M36 screws out 59 mm, leaving the washers on the well seats. The heads pull clear of the wells while the internal collars stay behind the sleeve shoulders. From the washer seat the shank extends 135 mm, spanning 78 mm of boss and 57 mm of receiver. The release leaves 2 mm clear. Pull straight until both 58 × 44 tabs clear their 62 × 48 sockets. The tabs project 58 mm into pockets 66 mm deep. Continue along the same axis. Leave the smaller screws with the manufactured plate. Reverse the sequence to fit, engaging the keys before tightening. The front wrap and corresponding rear cover close over each cheek's returns.

[LG-220-L part-removed](output/detail/round-4/mounts.jpg) shows the [receiver](output/detail/round-4/socket.png), [key and bosses](output/detail/round-4/release.png) and [retracted heads](output/detail/round-4/face.png) at a 360 mm withdrawal. The exploded display clocks the parts towards the camera separately from these paths.

### Provisional inventory and batching

| Number | Left pilot quantity | Function | Triangles each |
| --- | ---: | --- | ---: |
| LG-260-A / LG-260-B | 1 each | Mirrored front outriggers, four fixing pairs each | 1,684 |
| LG-265-L / LG-266-L | 1 each | Outer / inner cheek stays, two fixing pairs each | 2,636 |
| LG-270-L / LG-271-L | 1 each | Outer / inner rear stays, two fixing pairs each | 2,516 |
| LG-H36140 / W-36 | 20 pairs | Captive M36×140 and 5 mm washer | 432 / 160 |
| LG-H24090-A / W-24 | 8 pairs | Captive M24×90 and 4 mm washer, four front rib ties and four field screws | 432 / 160 |
| LG-H24090 / W-24 | 16 pairs | Plain M24×90 and 4 mm washer at the spar feet | 240 / 160 |

Reserve LG-265-R, LG-266-R, LG-270-R and LG-271-R for the mirrored right leg. Both front variants fit on the same leg. Keep the existing W-24 family for all 24 identical washers. The 94 additions carry provisional=true. The original five IDs are unchanged. Confirm LG-200 interchangeability before authoring the other leg because the traced wrap is asymmetric.

The six brackets bolt to the retained spar rails through their 46 mm feet. I bored the 16 fixing positions in the local LG-120 context copy and kept its original mesh datablock. The kit finish on that copy gives the visible frame the same metal. No rail, carrier, service block, guard or joint datum moved. The source LG-01 scene is untouched. The nine context meshes and presentation rig stay outside the export.

| Merge group | Instances | Triangles |
| --- | ---: | ---: |
| thigh_armour_shell | 5 plates + 28 screws + 28 washers | 82,464 |
| thigh_armour_brackets | 6 brackets + 16 screws + 16 washers | 20,072 |
| **Total** | **99** | **102,536** |

Each node is named for its instance. The [CSV](output/detail/triangles.csv) maps every hardware instance to its owner. Extra vector properties such as the washer seat, screw axis and withdrawal are leg-local Blender coordinates. Convert those separately with (x, z, −y) for Y-up. Keep physical identities through batching and restore them before separating a closure.

### Checks

[Fit audit](src/detail_fit.py) verified the five CSV identities, closed and consistently wound edges, positive aggregate volumes, 44 paired washer planes and axes, shank depths and the spar pilot axes. All 100 detected inter-object contacts were bearing pairs that separated on a 0.1 mm lift. The test sampled each main screw's retraction and each plate with its hardware at 92 distances through 1.2 m. No sampled crossings with remaining inventory or context. Swept triangle bounds cleared the three finite R80 hip corridors throughout each straight pull.

The finished span is **2.1495 × 2.0000 m**. Neutral spare beyond R80 remains **50.91 / 102.02 / 23.80 mm** at LG-240 / 242 / 244. The two LG-340 gaps remain **93.76 mm outer and 15.89 mm inner**. Inherited axis obstructions in LG-120, LG-250 and LG-230 remain for the spar run. The checks exclude moving joint sweeps, wrench envelopes, structural loads, threads, operating the integral latches, two-leg servicing and gameplay.

[LG-01 outlines](output/detail/round-4/outlines/leg/summary.jpg) · [Leg report](output/detail/round-4/outlines/leg/report.json) · [Turnaround outlines](output/detail/round-4/outlines/robot/summary.jpg) · [Robot report](output/detail/round-4/outlines/robot/report.json)

The calibrated Z5.90–9.30 m checks include 99 inventory and nine context objects. The turnaround uses the same left-leg offset and scoring window as revision 2. Both side differences amount to one pixel in the overlap counts. All worst directional p95 distances match revision 2.

| View | Revision 2 IoU | Stage 2 IoU | Worst p95, mm |
| --- | ---: | ---: | ---: |
| LG-01 front | .886831 | .886831 | 347.24 |
| LG-01 side | .878948 | .878972 | 333.77 |
| LG-01 back | .881245 | .881245 | 323.25 |
| Turnaround front | .804132 | .804132 | 688.82 |
| Turnaround side | .735196 | .735166 | 626.84 |
| Turnaround back | .791432 | .791432 | 714.95 |

### Render review

[Round 1](output/detail/round-1/comparison.jpg) established the detail layout. [Round 2](output/detail/round-2/comparison.jpg) separated the red bar and latch and added corner wells. [Round 3](output/detail/round-3/comparison.jpg) aligned those wells to the facets and moved the hatch stencil clear of the latch. [Round 4](output/detail/round-4/comparison.jpg) recessed the cheek inserts to recover the outline and gave the ochre crown a bevel and shadow line.

The [front](output/detail/round-4/front.png), [side](output/detail/round-4/side.png) and [back](output/detail/round-4/back.png) use square pixels at 288 px/m. Both source sheets retain their drawn proportions. The calibrated side looks towards −X and sees the inner cheek. See the [outer service field](output/detail/round-4/service.png) and [exploded comparison](output/detail/round-4/exploded.png) for LG-210-L. The [hero](output/detail/round-4/hero.png) uses a temporary warm key, cool fill, 1.10 m rails and 300 mm ladder pitch at actual scale.

I inspected the four boards, the final service field, mounting close-ups, hero and both outline summaries. The oblique view separates the front rub pad from the smaller insert beside the hatch. The rear service channel reads darker than the art. The bare neck and open knee remain more exposed than the drawings. The lower screw rows sit higher on the rear covers to keep the stays away from the drives. A 10 mm first-hit grid over the export measures ochre at 9.7% outer, 9.1% inner and 7.9% front three-quarter. Front and back are lighter at 5.6% and 4.7%, keeping the broad centre faces ivory. This is a Blender pilot. Independent judgement, hangar shader comparison and player approval remain open.

### Recheck from this directory

The saved scene is authoritative. The earlier stage-1 commands and hashes below describe historical scenes. The export and fit scripts refresh their own derived files. The outline script refuses to overwrite a recorded round. The completed calls used round 4 and 16 Cycles samples.

```sh
mkdir -p work/detail
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/work/detail"
b=/opt/homebrew/bin/blender
p=../reference/work/env/bin/python
shasum -a 256 -c output/detail/SHA256SUMS
"$b" --background leg-3d02.blend --python-exit-code 1 -P src/detail_fit.py
"$b" --background leg-3d02.blend --python-exit-code 1 -P src/detail_export.py
```

[Render rig](src/detail_render.py) · [Board layout](src/detail_boards.py) · [Outline invocation](src/detail_outline.py)

---

## Stage 1 · Trace and fit history

## Revision 2 · Wider thigh and rear covers · 2026-12-20

[Editable scene](leg-3d02.blend) · [True-proportion board](output/silhouette-r2/comparison.jpg) · [LG-01 outlines](output/silhouette-r2/round-1/leg/summary.jpg) · [Turnaround outlines](output/silhouette-r2/round-1/robot/summary.jpg) · [Neutral fit](output/silhouette-r2/fit.json) · [Hashes](output/silhouette-r2/SHA256SUMS)

### Geometry

The five shells reach **2.1495 m wide × 2.0000 m deep**. The lowest 300 mm span 1.5616 m. Leg-local X runs from −1.1501 to +0.9994 m. At robot X −1.10, the inner face stays 100.65 mm from centre, leaving **201.30 mm** between mirrored thighs in neutral. The outer face reaches robot X −2.2501 m.

[Trace](src/trace.py) updated the packed references' transforms and the three cameras to the [new calibration](../reference/README.md). The projection check passed for each crop. Each plate retains its two traced outlines and their exact extruded intersection as a mesh with a fake user. [Fold](src/fold.py) took sections through these solids and edited the five existing skins. The part names, properties, transforms, wall and edge modifiers remain in place. The nine evaluated context meshes and joint datums match the prior scene, including the inherited LG-110 transport-pad mask. No surface detail was added.

The [back view](output/silhouette-r2/back.png) and [exploded comparison](output/silhouette-r2/exploded.png) show the new split. At Z7.68 the outer LG-220-L and inner LG-225-L cover **594 and 541 mm** across X on the control mesh, including corner folds. Their broad rear facets measure 496 and 443 mm. They flank a 481 mm service opening. The cheeks turn only around the corners, with recessed tongues behind the covers. The lower edges draw away from both drive lines. The cover tips narrow to 334 and 255 mm at Z6.06.

These are the extents of the five evaluated shells within each slab, including triangle cuts at both ends. The thin first and last slabs capture the tips. The outline reports separately measure projected row widths with context.

| Z band (m) | Width (m) | Depth (m) |
| --- | ---: | ---: |
| 5.720–5.750 | 1.4527 | 0.3410 |
| 5.750–6.000 | 1.5537 | 1.0231 |
| 6.000–6.250 | 1.6638 | 1.6152 |
| 6.250–6.500 | 1.7703 | 1.6897 |
| 6.500–6.750 | 1.8581 | 1.7588 |
| 6.750–7.000 | 1.9364 | 1.8236 |
| 7.000–7.250 | 2.0147 | 1.8885 |
| 7.250–7.500 | 2.0931 | 1.9533 |
| 7.500–7.750 | 2.1495 | 2.0000 |
| 7.750–8.000 | 2.1283 | 1.9812 |
| 8.000–8.250 | 2.0528 | 1.9139 |
| 8.250–8.500 | 1.8734 | 1.8131 |
| 8.500–8.518 | 1.4046 | 1.5949 |

### Neutral fit

[Fit checks](src/fit.py) found five closed, consistently wound shells with positive volumes and no detected self-intersections, plate crossings or contact with the retained structure. The minimum plate gap is 30.39 mm between LG-215-L and LG-225-L. The nearest non-drive structure is LG-250, 65.20 mm behind LG-200. The fork clears by 81.42 mm. Minimum LG-340 clearances are **93.76 mm outer and 15.89 mm inner**, both at the side plates. The rear covers clear those drives by 99.96 and 97.79 mm.

The armour clears all three finite R80 mm hip corridors from Z7.40 to Z8.60. The inherited internals still obstruct all three axes. Keep these conflicts for the spar and carriers run.

| Carrier | Spare outside R80 | Nearest plate | Inherited axis obstructions |
| --- | ---: | --- | --- |
| LG-240 | 50.91 mm | LG-210-L | LG-120 spar fittings |
| LG-242 | 102.02 mm | LG-200 | LG-120 spar fittings and LG-250 service block |
| LG-244 | 23.80 mm | LG-225-L | LG-230 cable guard |

The [fit report](output/silhouette-r2/fit.json) records eye coordinates and intersection points. Joint travel, guard and socket motion, installation access and the omitted hardware remain unverified.

### Outline round 1 and visual inspection

[LG-01 report](output/silhouette-r2/round-1/leg/report.json) · [Turnaround report](output/silhouette-r2/round-1/robot/report.json) · [Recalibrated LG-01 baseline](../reference/baseline/thigh/report.json)

Both checks use all 14 meshes over Z5.90–9.30 m. The turnaround uses the left leg at robot X −1.10 m. Front and back use a fixed X −2.80…0 m window to exclude the other leg and outlying fists. Side includes the full depth. Overlapping guards, hands and missing neighbours inside the window still count. The table gives the worse of the two directional p95 distances.

| View | IoU | p95 (mm) | LG-01 baseline IoU / p95 (mm) |
| --- | ---: | ---: | ---: |
| [leg_front](output/silhouette-r2/round-1/leg/leg_front_overlay.png) | 0.886831 | 347.24 | 0.807510 / 445.56 |
| [leg_side](output/silhouette-r2/round-1/leg/leg_side_overlay.png) | 0.878948 | 333.77 | 0.777517 / 443.85 |
| [leg_back](output/silhouette-r2/round-1/leg/leg_back_overlay.png) | 0.881245 | 323.25 | 0.794177 / 419.72 |
| [robot_front](output/silhouette-r2/round-1/robot/robot_front_overlay.png) | 0.804132 | 688.82 | — |
| [robot_side](output/silhouette-r2/round-1/robot/robot_side_overlay.png) | 0.735196 | 626.84 | — |
| [robot_back](output/silhouette-r2/round-1/robot/robot_back_overlay.png) | 0.791432 | 714.95 | — |

All three LG-01 views clear the existing proposed thigh thresholds. The full-mannequin thresholds do not apply to the isolated leg. The turnaround overlays follow the taper closely through the middle of the thigh. The biggest differences are around the bare ball and neck where the drawing includes guards and hands. Extending armour into that space would misrepresent the joint. Stopped after one round.

I inspected the [front](output/silhouette-r2/front.png), [side](output/silhouette-r2/side.png), [back](output/silhouette-r2/back.png) and exploded comparisons and both outline summaries. The front knee opening remains centred on the fork. The side still shows some drive below the rear corner. The rear covers expose the central guard. The 0.9 m ball reads round in each elevation. The boards show the drawings as drawn, at the same vertical scale as the square-pixel model (288 px/m, Z5.35–9.85 m). Only the separate scoring overlays project the model at unequal sheet scales. These are modelling observations. Independent review and user approval remain open.

### Rechecking revision 2

The Blender 5.2.3 scene is the source. The tracing and folding scripts record this editing session and write working copies under `work/r2`. The render rig and robot placement are temporary. From this directory, the following commands check the saved file and reproduce the comparisons. The checksum command verifies the delivered files before recapture. The completed scoring invocation was `"$p" src/outline.py 1`. It refuses to overwrite a round.

```sh
mkdir -p work/r2
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/work/r2"
b=/opt/homebrew/bin/blender
p=../reference/work/env/bin/python
shasum -a 256 -c output/silhouette-r2/SHA256SUMS
"$b" --background leg-3d02.blend --python-exit-code 1 --python ../reference/src/preview.py -- --check-only
"$b" --background leg-3d02.blend --python-exit-code 1 --python src/fit.py
"$b" --background leg-3d02.blend --python-exit-code 1 --python src/render.py
"$p" src/boards.py
```

## Revision 1 · Historical measurements

The earlier images, hashes and scores below refer to the previous envelope and calibration. The scene, scripts and shared baseline links now point to revision 2.

[Editable scene](leg-3d02.blend) · [Comparison board](output/silhouette/comparison.jpg) · [Outline overlays](output/silhouette/round-1/summary.jpg) · [Neutral fit](output/silhouette/fit.json)

**The five shells clear the retained structure and the three neutral hip cartridge envelopes. The inherited internals obstruct all three cartridge axes.** Resolve the conflicts below before treating the complete hip mechanism as buildable. No joint or lug datum moved. Surface work awaits kit approval.

## Source and tracing

The Blender file is the working source. Leg-local metres start on the ground below the ankle, with +X inward, +Y forward and +Z up. Plate transforms are identity with vertices in assembled coordinates, as on the LG-01 thigh. Select only `thigh_armour` for a future export. The five separate objects retain their CSV identities, left suffix where handed, off-white finish and `thigh_armour_shell` merge group.

I ran [trace_setup.py](../reference/src/trace_setup.py) on an empty scene and verified the packed crops and camera projections with the reference preview check. The three cameras and empties live in `presentation/Tracing references`. The [exploded sheet](../../design/legs/images/lg01-armor-v3.jpg) establishes ownership of the wrap, cheeks and rear split. The [calibration](../reference/README.md) sets the projection of each assembled trace. The side view looks down −X, toe to the right. It supplies one flank profile for both sides. Their separate back edges and cylinder reliefs distinguish the two.

| Object | Intersected views | Main landmarks | Evaluated triangles |
| --- | --- | --- | ---: |
| LG-200__001 | Front × side | Broad centre, angled shoulders, two lower wings and knee cutout | 948 |
| LG-210-L__001 | Side × back left | Slanted front edge, outer cartridge relief, cutaway over outer drive | 452 |
| LG-215-L__001 | Side × back right | Inner shoulder, inner drive cutaway | 444 |
| LG-220-L__001 | Back left × side | Outer service edge and tapered foot | 284 |
| LG-225-L__001 | Back right × side | Inner service edge and tapered foot | 284 |
| **Five plates** | | | **2,412** |

[context.py](src/context.py) appended nine LG-01 meshes. The original fork's two transport faces, backing blocks and diagonal stays would protrude through the taper. A reversible Mask modifier removes just those six loose solids from the evaluated LG-110 copy. Its base mesh is intact. Both side skins continue over the former pad sites without pad windows. Both LG-340s are complete so their actual upper eyes, hard lines and barrels can be checked. The context collection and all its objects carry `exclude_from_export`. The reference collection is separately flagged.

[trace.py](src/trace.py) extruded each closed crop trace four metres along its sightline and retained the exact Boolean intersection. The five original solids remain as unlinked mesh data named `<part_id> | traced intersection` with fake users and the crop vertices in `crop_outlines_px`. Each plate points to its source via `trace_mesh`. These solids add no scene objects. [fold.py](src/fold.py) records the subsequent edits. Sections through the common volumes supplied the edges for the new facet strips. I refit the corners, crown and knee by hand, folded the front hems and rear channel edges, then stepped the side tongues behind the adjoining skins. The dark backing belongs to the tongues. The live modifiers give 32 mm nominal walls, 3 mm edge breaks and weighted normals. The shoulder and leading face chamfers are modelled in the control mesh. No applied surface detail.

## Size and fit

[Proportions](../../design/proportions.md#legs-and-feet) govern the span. The front concept peaks at about 1.70 m while the side trace exceeds 2 m depth. I broadened the shoulders, pulled the front and rear extremities back to Y ±0.900 and tucked the lower cheeks inward. The assembled armour measures **1.8007 m wide × 1.8000 m deep**, within the 50 mm allowance. The lowest 300 mm span 1.3067 m against 1.32 m. The toe of LG-200 reaches Z5.720. The shoulder peaks at Z8.518, above LG-01's Z8.230 top, to follow the sheet while keeping the upper paths open. The ball centre stays at Z9.20 and the knee axis at Z5.10. Hip guard and socket motion past the raised shoulders remains open.

[fit.py](src/fit.py) checked the evaluated triangles, CSV properties, assembled transforms, bounds and winding. Each plate is closed with positive signed volume, no non-manifold edges and no detected non-adjacent self-intersections. There are no detected plate-to-plate or plate-to-context crossings. The closest adjacent skins are 23.95 mm apart. The smallest structure gap is **12.59 mm** between LG-210-L and the retained fork. Minimum gaps to LG-340 are **48.87 mm outer** and **47.08 mm inner**, both at the lower rear covers. The side plates clear the same drives by 77.52 and 88.57 mm. The measurements use triangle intersection, vertex-to-face and edge-to-edge checks. For distant pairs the JSON marks conservative axis separation bounds.

### Hip cartridge conflicts

The [settled eyes](../../design/legs/thigh-and-hip.md) use the left-leg neutral endpoints from the [LG-01 check](../leg-lg01/src/verify_envelopes.py). Measured spare is the closest distance from the finite eye-to-eye segment to any evaluated armour triangle less 80 mm. This encloses the cartridge with a conservative rounded end at each eye. A separate centreline cast through the inherited meshes excluded the intended carrier itself.

| Lower eye at Z7.400, X / Y | Upper eye at Z8.600, X / Y | Spare to armour | Existing axis intersections, XYZ in metres |
| --- | --- | ---: | --- |
| LG-240 −.339 / +.339 | −.780 / 0 | 13.06 mm to LG-200 | LG-120 (−.467, +.241, 7.747) |
| LG-242 +.464 / +.124 | +.390 / +.6755 | 67.41 mm to LG-200 | LG-120 (+.444, +.269, 7.716) and LG-250 (+.412, +.510, 8.240) |
| LG-244 −.124 / −.464 | +.390 / −.6755 | 35.46 mm to LG-225-L | LG-230 (−.060, −.490, 7.550) |

LG-01's cartridge test scopes its rays to armour. The extra context casts explain why that pass can coexist with these obstructions. The spar fittings, service block and guard need engineering review. Keep the plate work separate from any relocation decision. This is neutral clearance only. Continuous joint motion, pin tools, service withdrawal, fitting the omitted hip hardware and installation order remain unverified.

## Outline and rendered inspection

[Round 1 report](output/silhouette/round-1/report.json) uses the same **Z5.90–9.30** interval as the [baseline](../reference/baseline/thigh/report.json). This includes the ball region and leaves the very bottom of the knee cutout to the full renders and slab check. The pilot includes the five plates and nine context meshes. The baseline used all 813 meshes. Missing neighbours within that band still count. Worst p95 is the larger of the two directional boundary distances.

| View | Baseline IoU / p95 mm | Proposed minimum IoU / maximum p95 mm | Round 1 IoU / worst p95 mm |
| --- | ---: | ---: | ---: |
| [Side](output/silhouette/round-1/leg_side_overlay.png) | .839 / 418 | .82 / 440 | .875920 / 305.03 |
| [Front](output/silhouette/round-1/leg_front_overlay.png) | .839 / 363 | .82 / 380 | .913097 / 292.42 |
| [Back](output/silhouette/round-1/leg_back_overlay.png) | .870 / 356 | .85 / 380 | .925545 / 278.06 |

Both thresholds passed in every view. Silhouette work stopped after round 1.

I inspected the [front](output/silhouette/front.png), [side](output/silhouette/side.png), [back](output/silhouette/back.png) and [exploded](output/silhouette/exploded.png) comparisons on the board. The centre facet tapers into the knee opening. The split covers reveal the guard. The side relief exposes more of the real drive than the drawing shows. The largest remaining differences include the bare ball and neck, the flat upper edges beside the cartridge relief and the absent knee shield. The calibrated images retain unequal horizontal and vertical scales, so the ball projects as an ellipse. The exploded view uses square pixels and temporary rotations and offsets to expose the individual plates. These observations are separate from independent look review and user approval.

## Evidence and tools

The three authoring scripts record the initial session in order, context → trace → fold. Continue editing the saved scene. The projection check, fit and render commands below run from this directory. The render rig is temporary. [boards.py](src/boards.py) pairs the captures with reference crops. [outline.py](src/outline.py) invokes the shared checker with local scratch and refuses to replace a completed round. The scoring command already used was `$p src/outline.py 1`.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/work"
b=/opt/homebrew/bin/blender
p=../reference/work/env/bin/python
"$b" --background leg-3d02.blend --python-exit-code 1 --python ../reference/src/preview.py -- --check-only
"$b" --background leg-3d02.blend --python-exit-code 1 --python src/fit.py
"$b" --background leg-3d02.blend --python-exit-code 1 --python src/render.py
"$p" src/boards.py
shasum -a 256 -c output/silhouette/SHA256SUMS
```

[Hashes](output/silhouette/SHA256SUMS) describe the delivered files before any later edits or recaptures. The LG-01 source SHA-1 remained `07bd2e34fb5aa5d7bbce5c4aa953487f5592feba`. No Godot run, gameplay change or commit.
