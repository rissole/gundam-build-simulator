## Structure r1 fixes 1–3 (output/review-structure-r1.md)
- [src/knuckle_fix.py](src/knuckle_fix.py) `build`/`check`/`pull`/`render`. Fix 1 deletes the PV-110 latch keeper (bar |X| 1.951–1.979, Z 9.231–9.287, arms from 1.602). It held no load: PV-511 seats on the PV-110 lug face at |X| 1.825 with its M24 pair, and PV-510's catch bears on the latch top at Z 9.231.
- Fix 2 adds a dark K.Frame skirt to PV-110 (vertex group `knuckle_web`): r 0.56–0.60 about H, Z 8.65 up into the flat ring at 8.862, full circle. Check minima: eye swing ±30° about each base pin 35.6 mm, pin lanes 0–450 mm 65.5 mm, neighbours 74 mm, thigh 231 poses ≥15 mm.
- Armour fit `--parts armour_front armour_rear --context hip_structure context_hip context_legs --sequence PV-501 PV-503 PV-500-L PV-500-R PV-505 PV-510-L PV-510-R PV-511 PV-502 PV-550 PV-551 PV-552-L PV-552-R PV-540 PV-520 PV-521-L PV-521-R PV-530-L PV-530-R PV-541 PV-542-L PV-542-R`: 148 closed, 143 seated, 0 interfering, paths 148/148 (was 144).
- Fix 3 `pull` joins each socket in memory as its stand-built unit, then runs fit_check on hip_frame + sockets (keel as context) in order PV-103 PV-401 PV-104 PV-110-L/-R PV-102-L/-R PV-101 PV-100: 117/117 closed, 120 seated, 0 interfering, paths 117/117, tubes 0.03 mm. With the keel as parts, PV-105 (+Y) and PV-400 (+Z) touch PV-101 at 0.1 mm: still open.
- Frame export PASS: 159 instances, 20 meshes, 312,180 tris (PV-110 64,980 → 67,680 each). Optional hose loops (fix 4) not added.

## Waist daylight fix (look checkpoint fixes 1, 2, 6)
- [src/waist_daylight.py](src/waist_daylight.py) `build`/`check`/`render`: dark context stand-ins. Yaw: yoke deck, liner, tray, lean-arc bulkheads, cheeks, PV-312 caps. Lean: side webs, PV-404 arms and steel faces, wall liners. Fixed: floor liner. Cradle plate cut to Z 11.205–11.249 (spec 11.22–11.30) and widened to 5 mm from the band faces. Spreaders hidden from renders. Moving pairs keep ≥15.0 mm over ±25° yaw and ±10° lean.
- Rays (5 mm grid, Z 10.6–11.3): 30° above-behind 0. Front/back 34 each, at X ±1.025–1.04, Z 10.70–10.73. Sides 358 each, at |Y| 0.70–0.74, Z 10.69–10.87: the front/back panels' lean sweep, which can't close at 15 mm. Each residual sits beside the band's own gap slot.
- Side-skirt outer bolts 6407–08/6415–16 now at |X| 1.35, Z 9.10/10.30 on the ivory: old wells closed, 14Lc seat stock and drill, stand-offs rebuilt. Rear export PASS 85 / 12 meshes / 49,586 tris. Fit PASS: rear 85/85, front 63/63 with handed IDs. Logs in `work/qDaylight/`.

## Waist bands 14Lb

Robot m (+X right, +Y forward, +Z up). GLB space “robot metres, Godot X robot right, Y up, −Z forward”. Eight panels, three recessed windows, 16 captive S-24090 + 16 W-24. Added yaw/lean stand-ins, removed both band keep-outs. Datums unchanged. Rear export PASS 85 instances / 12 meshes / 48,906 triangles. **Tag exception** — fixed group `armour_fixed` keeps `pelvis` render frame and `waist_fixed` motion. Shared export rejected `armour` spanning existing `pelvis` and new `waist_fixed` motions. Confirm grouping downstream.

12a/12b seat axes (m, outward, 54 mm release). In each pair take signs in order. Fixed 6451–52 (±0.67,+0.774,10.60) +Y, 53–54 (∓0.67,−0.774,10.60) −Y, 55–56 (−1.074,±0.545,10.60) −X, 57–58 (+1.074,∓0.545,10.60) +X. Moving 6459–60 (±0.878,+0.774,11.16) +Y, 61–62 (∓0.878,−0.774,11.16) −Y, 63–64 (−1.074,±0.605,11.16) −X, 65–66 (+1.074,∓0.605,11.16) +X. Resolve the 12b ±0.75 rim against ±0.74 inner faces at Z 11.22–11.25 (stand-in ±0.73).

Sweep PASS 231 poses, minimum 21.022 mm at yaw 0°, lean ±10°, neutral side/front/rear 50/160/160 mm. PV-303 +Y pin lower/upper/lateral 30/0/130 mm (top tangent). PV-313 sill 100 mm to axis, 20 mm to head. PV-404 180 mm pull clear, head +5 mm, R100 hand **short 30 mm** above, no notch. Rails front 40/30, sides ≥32.258/30 mm.

Fit 85 closed, 100 seated, 0 interfering. Clearances 50/20/5 mm PASS. Requested sequence **FAIL 82/85** — PV-541 hits PV-520 at 100 mm, PV-542-L/R touch caps at 200 mm. Insert PV-520, 521-L/R, 530-L/R after 540 before 541 for **PASS 85/85** over 1,200 mm. See `work/q14Lb/{fit,fit-order,sweep}.log`. Outline IoU front/side/back 0.838939/0.720663/0.828155. `output/armour-rear/round-2/whole-hip-board.jpg` shows stand-ins with open gaps pending structure. Look review pending.

## Hip rear skirt fixes (14Lc)

Robot metres, +X right, +Y forward, +Z up. GLB space `(X, Z, -Y)` in metres, Y up. Recut 12 M24 wells, reinforced the pocketed backs and folded both ochre ends forward 0.20 m with a horn relief. Slots, IDs, cap hardware and withdrawal axes unchanged.

- S-24090 and W-24 seats stay at Y −0.954. In each range, lower then upper at each X. PV-520 6401–04 X {−0.450, +0.450} → {−0.520, +0.520}. PV-521-L 6405–08 and R 6413–16 signed |X| {0.890, 1.328} → {0.680, 1.490}. Z {9.610, 9.790} → {9.100, 10.300} except the outer pair on each wing at {9.215, 10.235} to keep the wells inside the bevels.
- For 11a-1, proposed `ctx_so_<number>` in K.Frame, four per panel. Ø106 × 60 mm lands at seat X/Z, Y −0.900, Ø28 bores. 80 × 46 mm arms at Y −0.890…−0.844 jog to Ø92 × 88 mm feet on PV-100 at Y −0.800, Z 9.620/9.780, same sign |X| 0.465/0.875/1.490 respectively. No row fallback.
- Export PASS 45 instances, 7 meshes, 30,366 triangles. Sweep PASS 231 poses per side ≥25 mm. Fit 45/45 closed, 62 seated, 0 interferences, 45/45 paths clear over 1,200 mm. Against 1 mm, rear PASS 5.00 mm and new mounts PASS ≥13.99 mm. Views in `output/armour-rear/round-2/`. Fresh review pending.
- Context clearance FAIL 0.00 mm. Left 18 earlier stand-ins unchanged. Under `ctx_`, PV-101, PV-105, standoff_0.22_9.6, PV-100 and, for H = L/R, PV-100_horn_H, PV-110_H, PV-110_tongue_H, PV-110_crown_H, PV-104_eye_H_back, PV-104_bar_H_back and PV-104_bar_H_front. Individual gaps in `work/q14Lc/individual.log`.

## Hip front armour fixes (13Lb)

Robot metres (+X right, +Y forward, +Z up), H = (±1.10, 0, 9.20). GLB space “robot metres, Godot X robot right, Y up, −Z forward”.

**Spec change for pelvis-and-waist.md** — allow Y +1.18 instead of +1.08 at the PV-500 hem. The 141 mm guard grows forward only, retaining Z 7.85 and the rear contact plane (46 mm thigh gap at rest). Added a 36 mm chamfer, inset lower field, two hem wells per side and flush K.Gap wear pads. PV-501 and its seats moved by (0, +0.05528, −0.132) m into 48 mm pockets. Top notches expose the knuckles, keeping the X axis at Y +0.86, Z 10.29. PV-510 gains boxed returns and an ochre bevel. The inner front lip reaches |X| 1.826 to screen PV-511. Rear edge Y −0.467 clears the horn window.

- Export passed, 63 instances, 17 meshes, 55,978 triangles (was 61,262). PV-501 now 2,092 each, PV-503 5,680 each. Eight square-pixel views in `output/armour-front/round-2/`.
- Sweeps passed 231 poses per side. Guards ≥15 mm with peak lift 10.2026° at (15°, 3°, 10°), plates ≥25 mm. Service minimum 326.3 mm at 70°/65°. Knuckle clearance to Y +0.80 is 21.13 mm minimum, excluding mounting feet.
- Outline IoU front/side 0.858/0.671 vs 13L 0.772/0.576. Current scene includes 14La. Fresh visual review pending.
- **Fit failed** on the same eight paths as the unedited 14La scene. With handed IDs expanded, 63/63 closed, 62 seated, zero interferences, 2 mm to keep_clear, 55/63 pulls clear over 1,100 mm. PV-511 screws PV-H24080 and washers W-24 (6305–06, 6311–12) hit ctx_PV-110_crown at 105 and 120 mm respectively. Coordinator to resolve the inboard extraction path with the crown present. Hardware and axes unchanged. Logs in `work/q13Lb/`.
- **PV-511 bolts outboard (review r2 fix 1)** · [src/pv511_bolts_outboard.py](src/pv511_bolts_outboard.py) reseats PV-H24080 + W-24 6305–06 / 6311–12 on PV-511's flange outboard face at |X| 1.875, through PV-511's bore into ctx_lug_511. Withdrawal, axis and seat now point sX, so they withdraw outboard once PV-510 is off. This replaces the 13L table's "into sX" from |X| 1.771. Meshes, finish and owners unchanged.
- Fit PASS against context_hip, context_legs and armour_rear: 63/63 closed, 62 seated, 0 interfering, 63/63 pulls clear over 1,100 mm, keep_clear 2.00 mm. Export PASS, 63 instances, 17 meshes, 55,978 triangles (triangles.csv unchanged). Logs in `work/q13Lr2/`.

## Hip rear armour 14La

Robot metres (+X right, +Y forward, +Z up), H = (±1.10, 0, 9.20). GLB space “robot metres, Godot X robot right, Y up, −Z forward”. Added PV-520 slotted centre, PV-521 service covers, PV-530 banded caps, 20 captive S-24090 and 20 W-24. Rear bays 1.20 / 1.02 each side, 13 mm seams. Cap outer edge 1.81 → 1.80. Keep fixed depth 1.92 (+0.92 to −1.00 vs 1.80) and tops 10.45 behind band (rule 10.40). PV-521 leaves jaw handles exposed.

- **11a-1** · Skirts pull −Y, screws drive +Y. PV-520 X ±0.450, each PV-521 X s × {0.890, 1.328}, all crossed with Z {9.610, 9.790}. Seats Y −0.954. Proposed Ø106 mm stand-offs from PV-100 rear Y −0.800 to lands −0.900 bridge the 100 mm gap.
- **11a-2** · Caps lift +Z, screws drive −Z. Each X s × {1.369, 1.566} crossed with Y ±0.350. Seats Z 10.354. Proposed PV-110 crown posts from 9.850 to Ø78 mm lands at 10.300. Both patterns assume 4 mm washer, 54 mm grip and 32 mm threaded engagement/release. Confirm stand-offs and tapped lands in structure runs. Context stand-ins only.
- **Fit and motion PASS** · 45/45 closed, 62 seated contacts, 0 interference, 45/45 pulls clear over 1200 mm, minimum keep-clear 5 mm vs 1. Thigh sweep 231 poses each side ≥25 mm. PV-521 max |X| 1.620, cap min Y −0.450, PV-511 leaf ≥25 mm away in X. With 70 mm deep eye bars centred at Y ±0.710, bound separation √(225² + 20²) = 225.9 mm. Feet minimum Z 11.02394 (574 mm above skirts) for yaw ±25° then fixed-X lean ±10° about Z 10.90, using 10.90 + 0.40 cos 10° − (1.10 cos 25° + 1.32 sin 25°) sin 10°. Local-X lean gives 653 mm.
- **Handoff** · Known tight gantry gaps in mm remain bearing head/skirt 40, nose/skirt 50, horn/cap 20. Keep the rear strip open with PV-521 off, including the pin tube below the hem. 11b to preserve 15 mm at cartridges. Export PASS, 45 instances, 7 meshes, 32,018 triangles. Silhouette IoU back 0.842521, side 0.717484 at Z 8.95–10.45 with current stand-ins. Seven views in output/armour-rear/round-1 (HIP_REAR=1), independent visual review pending.

## PV-200 look fixes (10b)

GLB `render_frame="hip_cylinder"`. Cartridge-local metres in Blender, base eye at origin, rod eye (0,0,−1.323), pins ±Y, lugs ±X. Joint and rail datums unchanged. Deeper stepped valve (64 mm proud), raised elbows, swept hoses, two-band steel feed, narrower toothed steel collar with ochre indices, seal and radial lock, threaded neck with flats and jam ring, channel rails with bored end blocks.

To pass the 240 mm carry width, clocked hydraulics −50° around Z. XY in mm, order −Y then +Y before rotation. Pad at Z −295 (76,±15) → (37.36,−67.86)/(60.34,−48.58). Elbow seats at Z −295 (103.2,±15) → (63.20,−98.66)/(86.18,−79.37). Clip axes at Z −132 (103,±15) → (54.72,−88.54)/(77.70,−69.26), both clips on minus jaw. PV-206/402 withdrawal +X → (0.64279,−0.76604,0).

Measured station maxima for 02r, s = −Z in m, R in mm from `output/pv200/radius-by-station.csv`. Only the valve/hose region grows. PV-201 including the feed passes R80.01.

| s | 0–0.05 | 0.05–0.10 | 0.10–0.85 | 0.85–0.95 | 0.95–1.30 | >1.30 |
|---|---:|---:|---:|---:|---:|---:|
| R | 110.410 | 115.613 | 146.719 | 132.936 | 114.133 | 80.059 |

Both exports PASS, 12 instances, 13 meshes, 96,108 / 29,515 triangles. Carry 237.95 × 210.66 × 1,483 mm. At 1,020 / 1,323 / 1,680 mm piston spans 119–147 / 422–450 / 779–807 mm, guide 105 mm, rail overlaps 766.5 / 463.5 / 106.5 mm. Zero stroke, 30° R42 cone or pin-tube hits, one clocking for 6/6. Shared fit 12/12 closed, 7 seated, 0 interfering. Straight pulls FAIL 9/12 clear as before (PV-209 at 18 mm and both pins at 55 mm). Cartridge pulls PASS 18/18 with jaws and keepers separate.

Open for coordinator review in `output/pv200/round-4/` (six views). PV-209 uses K.Steel and K.Ochre visually. Its finish extra remains gunmetal to match the CSV and fit check. Propose updating both together.

# PV-01 · Hip model handoff

Hip coordinates use robot X right, Y forward and Z up in metres. PV-200 uses cartridge-local metres.
[pv200.blend](pv200.blend) is the source. [Cylinder GLB](output/hip-pv01-cylinder.glb) · [Round 3](output/pv200/round-3/) · [Fit](output/pv200/fit.json) · [Export](output/pv200/export.json)

## PV-200 cylinder

Registry space — PV-200 cartridge-local metres: base-eye centre at origin, rod axis −Z, pin axis ±Y (Blender), exported Y-up.
PV-201 is the root at (0,0,0). Rod eye (0,0,−1.323). GLB positions use (x,z,−y). Vector extras stay in Blender coordinates.
Collection `pv200` contains one of six interchangeable builds plus two gantry pins. PV-200 is the assembly tag only.
All cartridge IDs end in __001. Pins __001 and __002 retain their game source IDs. No loose fasteners or separate keepers.
Edited the saved meshes in place with turned shoulders, bevels, cut bores, socket details and weighted normals.
Adapted the kit Cylinder, Rod joint and Hose detailing to these dimensions. Appended K.* finishes once, packed the surface and ran kit finish(mesh) for Detail UV0 and linear COLOR_0.
Integral details can overlap within a manufacturing part. These are assembly meshes. Internal valve passages, threads, detents and keeper linkage are simplified.

### Jig and inventory

Jig up +X, front +Y, tailstock −Z. Reverse the listed withdrawal to install. HC-B repeats HC-A on the cleared three-place jig.
[Triangle counts](output/pv200/triangles.csv) include both pin instances. Dimensions below are mm.

| HC-A | Part / feature | Withdrawal | Triangles |
|---|---|---|---:|
| 01 | PV-201 Ø140 barrel, port pad and flange to headstock | +X | 11,000 |
| 02 | PV-203 Ø70 chrome stem with sealed piston to tailstock rest | −Z | 5,184 |
| 03 | PV-202 octagonal gland, wiper and guide | −Z | 4,344 |
| 04 | PV-204 spherical rod eye and tongue pad | −Z | 14,156 |
| 05 | PV-205 base eye and opposed parking lugs | +Z | 13,672 |
| 06 | PV-209 split clocking collar with hose clips | spread jaws ±Y 125 each, then +Z | 7,004 |
| 07 | PV-206 twin-port valve with integral captive screw heads | +X | 6,012 |
| 08 | PV-207 external guide and sliding tongue | +Y | 6,912 |
| 09 | Ganged wheel sets 1,323 | — | — |
| 10 | PV-208 Ø20 lock through rail at station 884, parked travel 33 | +Y | 2,252 |
| 11 | PV-402 rubber pair, steel elbows and clipped caps | +X | 7,024 |
| 12 | Open ganged clamps, carry locked | — | — |
| HL-06/10/14 | PV-P60220 Ø60 × 220 pin, entry tab and far dog | retract dog 17 along −X, pull +Y | 3,408 each |

HC-A05 calls the lugs horizontal. They are vertical under the specified jig up. Provide relief above and below the headstock.
HC-A06 needs a spreading collar to pass the lugs. The source has jaw vertex groups. A rigid axial slide alone is blocked.
Barrel group PV-201/202/205/206/209 totals 42,032 triangles on pv200_body. Rod group PV-203/204 totals 19,340 on pv200_rod.
Separate parts total 23,004. PV-207 children .collar and .rod follow body and rod. PV-208 moves on the body. PV-402 is flexible.
Cartridge render_frame is hip_cylinder. Each pelvis pin has .pin and .keeper children sharing meshes across copies. Total 84,376 triangles, 18 nodes, 13 mesh resources.

### Travel and docking

Distance down −Z increases from zero. Closed budget 760 + 260 = 1,020, shortfall 0. The 105 guide occupies 809–914, including 47 beyond the barrel mouth at 867.
At 1,020 / 1,323 / 1,680 the piston spans 119–147 / 422–450 / 779–807. End margins are 2 each. Rail engagement is 766.5 / 463.5 / 106.5.
Sampled pulls and stroke found no remaining crossings. Seven seated contacts separated at 0.1. Lock fits at neutral and refuses ±1 and both endpoints.
Carried XYZ size 238.1 × 160 × 1,483. [Station radii](output/pv200/radius-by-station.csv) bound ±25 around each station in metres. Peak R132.94 at PV-208.
PV-205 lugs occupy |X| 72–110, centred on Y=Z=0. Stem 16 Y × 28 Z with 2.5 edge breaks, lip at 102–110 is 22 × 34 with 1.5 breaks. Allow 30 drop.
Use [six transforms](output/pv200/fit.json) under frames or [placement.py](src/placement.py). Position = H + A + basis × local. Left mirrors A/B in X.
For outer/front, inner/front and inner/rear use entry E = +Y, +Y, −Y respectively. Local Z = unit(A−B), X = unit(E × Z), Y = Z × X.
One collar setting keeps the valve at +X, rail at −X and pull toward E. Turn the entire rear unit. Both R80 × 340 entry paths cleared at all six seats.
A rigid basis cannot align both the inclined rod and robot-Y pins. Swivel the ball groups and pins to E by 14.85°, 24.62°, 9.18° before merging. The static GLB has no ball nodes.
The rounded A–B lengths are 0.350 / 0.473 / 0.609 short of neutral. Keep 1,323 and use bore clearance. Local ±110 projects to robot X ±103.25 / 109.79 / 101.11 at lug centres along the tips. Shape hooks to the transformed solids.
Ø160 eyes have 90-wide balls. A 94 gap with 50 cheeks passed the sampled 30° cone using R42 circular tips. R45 fouled. Verify actual clevis webs and the lower rest in context.
HL-05–16 park, pin upper then lower, stow catch and connect. Run 11b must route the flexible elbows toward the exterior and verify service reach. Only the parked shape is supplied.
R1 exposed the closed piston pose. R2 corrected neutral and collar clearance. R3 tightened crimps and pad. Seven final sheets use square pixels. Jig supports are schematic. Inner and rear projections overlap on the clocking sheet.

### Finish fix and LOD1 (2026-12-21, after independent review)

[src/finish_fix.py](src/finish_fix.py) re-finishes the saved meshes within the kit contract: Detail UV0 at 2.3× the kit's 2/m (PV parts are 0.43× the kit cylinder). The chrome rod, eye balls and pelvis-pin steel sample one quiet texel of surface.png, so they show no grain, bump or pits. COLOR_0 R is limited to narrow faces at real convex edges, at 0.55× on rings about the rod and eye axes. It also stands the rail's end block and tongue 0.3 mm proud of the slide and rod strip. Those faces were coplanar, which rendered as black voids.
[LOD1 GLB](output/hip-pv01-cylinder-lod1.glb) has the same nodes and extras: 27,113 cartridge triangles plus 1,196 per pin, 29,505 in all ([counts](output/pv200/triangles-lod1.csv)). [src/lod1.py](src/lod1.py) builds the `<mesh>.lod1` copies in the blend and swaps them in for export. Its docstring has both commands. Rebuild it after editing the full meshes. The game has no authored-LOD support: it loads one GLB per source and builds its own automatic LODs. The LOD1 can be registered as a second `sources` entry, since its node names match.

## Hip front armour 13L

`hip-pv01.blend` uses robot metres, X right, Y forward, Z up, s = −1 left / +1 right. GLB space is “robot metres, Godot X robot right, Y up, −Z forward”. `output/hip-pv01-armour-front.glb` contains the folded guards, recessed panels, removable sprung pins, centre plate and Y-axis outer hinges with moving catches. The thighs, stand-ins and keep-clear meshes stay in Blender. No joint centres or IDs changed.

| 11a/12 interface | Mating coordinates in metres |
|---|---|
| PV-502 / PV-503 | Bracket centres X = s × (0.55, 1.50), foot Y 0.780. Two M24 per foot at X centre ±0.042, Z 10.170 into −Y. Pin axis X through Y 0.860, Z 10.290, withdraw toward sX. |
| PV-505 / PV-105 / PV-101 | X ±0.220, Z 9.600 / 10.200, standoffs Y 0.800 / 0.250 to 0.860. M24 seats Y 0.928. Remove before keel slide. |
| PV-510 / PV-511 | Axis Y through X s × 1.900, Z 10.250, journals Y ±0.300. Lug X s × 1.771–1.825. M24 pair into sX at Y ±0.165, Z 9.720. Catch bears at Z 9.231. |

Export passed with 63 instances, 17 meshes and 61,262 triangles. Fit passed with 63 closed, 62 seated, zero interferences, 63 pulls clear over 1,100 mm and 2.00 mm keep-clear minimum. The sequence uses explicit PV-500-L/R and PV-510-L/R IDs because the checker leaves unmatched families until last. The exporter rejects shared merge groups across frames, so guard became guard_l / guard_r.

At 231 poses per side the maximum required guard swing was 10.203° at 15° forward, 3° splay and 10° twist for 15 mm clearance. Plates passed 25 mm. At 70° / 65° the service volumes had at least 326.3 mm clearance to armour and both clevis rays were clear. Outline IoU was 0.772170 front and 0.576084 side. The thin guard edge and gaps where later structure will sit remain visible in the side comparison. Recheck with production lugs and caps. Eight views in `output/armour-front/round-1/` await independent review.

## Hip frame and keel

11a-1 · Source in robot metres, X right, Y forward, Z up. GLB space: robot metres, Godot X robot right, Y up, −Z forward. Added PV-100 through PV-105, PV-400, integral armour mounts and 48 bolt/washer pairs without moving armour. Export PASS, 107 instances, 12 meshes, 118,804 triangles. Fit PASS, 105/105 paths over 1,200 mm, tool clearance 2.85 mm. Full contacts PASS, 107 closed, 112 seated including 16 armour seats, 0 interfering. All 10 keep-outs and envelope PASS. Sampled clearances in mm: general 34.56, arms 10.10, clamp 14, fixed band 10, guards ≥51.68. With PV-505 and HF-23 hardware removed, +Y 1,700 mm then manifold +Z 1,000 mm clear. Views in output/frame/round-2.

Open for coordination: outer skirt lands follow immutable PV-521 screws 6407/08/15/16, brief (|X| 1.490, Z 9.215/10.235) → actual (1.350, 9.100/10.300), Y −0.900. Feet stay at |X| 1.490. Verify PV-104 support on the 11a-2 crowns, bolt offsets (±0.123, ±0.026) from each eye. Continue W-36 at 017 and W-24 at 033.

## Hip socket housings

11a-2 • Robot metres, +X right, +Y forward, +Z up. GLB space matches the 11a-1 frame (robot metres, X right, −Z forward, Y up). No datum or armour moves. Added paired PV-110 castings, PV-111 liners, six PV-115 catches, PV-401 cassettes and 40 hardware instances. Six linked PV-200s are context only. The exporter rejected one socket group spanning two render frames, so the groups are socket_l and socket_r.

Twin J hooks on each moving bail flank the lugs at local |X| 85–97 mm. Seat arc R105.9 mm about local X through (0, −19, 89) mm. Open 0°, closed +8°, stowed −19°. Two ports per fork on 72 mm pitch facing front/front/rear. Each +Y service face has three pairs on 110 × 98 mm centres, power/data above hydraulic above propellant. The keel separates PV-400 from the cassettes. Their coupling is schematic, with no physical feed run.

Export PASS 159 instances, 20 meshes, 306780 triangles. Fit 157 closed, 154 seated, zero interfering, tubes +0.03 mm. Requested sequence FAIL 153/157 paths as PV-111 stays behind and PV-102 blocks PV-101 and PV-100. Stand pull PASS 117/117 over 1.2 m using work/q11a2/assembled.py in memory before fit_check, carrying liners, screws and catches and appending PV-102-L PV-102-R PV-101 PV-100. Armour PASS 52 closed, 52 seated, zero interfering. Sampled hooks.py checks clear on all six 30 mm drops and ±30° swings, lug gap 0.016 mm, pin margin ≥5.25 mm at the three poses. Keeper bearing gap zero, pivot margin 17.27 mm, moving plate ≥18 mm over 0–65°, off-axis armour ~32 mm. Five views in output/frame/round-4. Dark forks bridge the hem gap but daylight remains between cartridges, most visible from the side. Coordinator to review the sequence and silhouette.
