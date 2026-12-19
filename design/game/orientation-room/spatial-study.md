# Orientation room · spatial study

**Use H = 5.04 m.** Step out to the north-east corner and pan from the parts hall to Foot Bay. All eleven targets have clear rays there. Five are hidden at the threshold.

[Plan and sections](spatial-study.svg) · [Design](../orientation-room-plan.md) · [Crane envelopes](../crane-hook-ride/routes.json) · Regenerate both files with `python3 design/game/orientation-room/study.py`. World metres, X east, Y up, Z south. Pairs are X,Z unless marked.

## From the booklet to the stair

- Clear box 22 × 6 × 4.50, X -36.15…-14.15, Z 0.20…6.20. Start (-34.65, 5.04, 3.20) looking east. Lectern (−31.80, 1.85), top +1.10. North-facing drawer then shelf at (−26, 5.90), each 0.80 × 0.60 × 2.10. South-facing bench (−21, 1.05), 2.60 × 0.80, top +0.80. Lock case X −14.48…−14.15, Z 4.75…6.10, +0.65…1.95 above H.
- **Pass · bulkhead.** Cut collision and cladding X -14.15…-13.85, Z 1.70…4.70, Y 5.04…8.54. Lift a 0.16 leaf within the 0.30 wall another 3.50 to Y 12.04. Reserve that pocket above the lintel. Keep the sill flush. Test the full capsule against X -14.30…-13.70 over the same Y,Z. Close only on the deck with centre X > -13.44. Recheck through descent and reopen on re-entry.
- Deck X -13.85…-10.95, Z 1.45…5.00, depth 2.90. Continue to Z 6.3 only west of X -11.8. Keep 1.10 guards continuous except at the stair and wall. Put the 0.55 × 0.65 × 0.90 table at (−13.52, 5.20) against the wall. Wall brackets at Z 1.70 and 4.75 reach down 1.00. Put 0.14 square posts under the mid landing at X −13.56 and −11.94, Z 10.20 and 11.96.

## View

Eyes at rail (-11.33, 6.67, 1.83) and open door (-14.00, 6.67, 3.20). Rail yaw from east toward south, positive depression down. Test floor centres at Z −4.05 and every centimetre into the 4.20 aisles, bench top centres, Foot datum (−7, 1.20, 8), spawn floor, (13, 1.40, 26) and parked bridge underside (6.40, 23.00, 18.00).

| Target | Yaw | Down | Rail | Door | Visible depth / first obstruction |
|---|---:|---:|---|---|---|
| Foot | -72.7° | +47.2° | Pass | **Fail** Z 1 column | 0.00–3.29 / Foot header |
| Hip & legs | -44.8° | +38.6° | Pass | Pass | 0.00–1.99 / divider 1 |
| Torso | -31.4° | +30.6° | Pass | Pass | 0.00–0.68 / divider 2 |
| Arms | -23.8° | +24.6° | Pass | Pass | 0.00–0.74 / divider 3 |
| Head | -18.5° | +19.8° | Pass | Pass | 0.00–0.55 / divider 4 |
| Workbench 1 | -54.6° | +70.1° | Pass | **Fail** deck | — |
| Workbench 2 | -19.7° | +48.8° | Pass | **Fail** deck | — |
| Foot Bay | +54.9° | +36.0° | Pass | **Fail** deck | — |
| Walkway | +16.4° | +50.2° | Pass | **Fail** deck | — |
| Robot origin | +44.8° | +8.7° | Pass | Pass | — |
| Bridge | +42.4° | -34.2° | Pass | Pass | — |

**Fail · one 90° view.** Bearings span 127.7° (133.7° including visible depths). Pitch spans 104.4°. Pan and tilt. Rays use layout boxes in world space, lift shafts, 2.10 shelves, headers, bench tops, deck, 50 mm rail tubes and posts. Neither access level, lift nor gantry cuts the rail rays. Use the JSON rest poses, with no moving loads or finished robot. Point visibility cannot establish recognition.

**Height trade.** Unbroken Foot / Hip & legs depth is 3.76 / 1.52 at H 4.50, 3.29 / 1.99 at 5.04, 0.25 / 0.00 at 8.40. Raising the eye by 0.54 gains 0.47 over Fasteners in Hip & legs and loses 0.47 behind the Foot header. At 8.40 the rail interrupts the view, though the backs reappear beyond the headers. At equal pitch plus one landing the stair would end at Z 20.90, crossing the Z 19 column. At 5.04 the stair ends alongside Foot Bay.

## Minimum gaps

**Pass.** Shortest 3D box separations, including rails, book and bracket envelopes. Exclude floor and west wall at intentional 0.00 contacts. Include markings in the first row, both possible foot rig positions and deployed rope drops. Foot Bay is a floor rectangle. Walkway Z 0.65…5 keeps its full width under the brackets. Spawn (−6, 3.40) stays put.

| Existing geometry | Balcony | Stair | Table | Supports | Check |
|---|---:|---:|---:|---:|---|
| All 597 other layout boxes | 0.225 | 0.432 | 3.715 | 0.420 | Pass |
| Collision solids only | 0.225 | 2.740 | 3.715 | 0.420 | Pass |
| Column + base at Z 1 | 0.225 | 5.100 | 3.715 | 0.420 | Pass |
| Column + base at Z 19 | 12.482 | 2.740 | 13.286 | 6.571 | Pass |
| West runway | 17.060 | 17.060 | 17.152 | 18.360 | Pass |
| Foot Bay floor | 4.840 | 0.350 | 5.334 | 0.370 | Pass |
| Foot stores and rig envelopes | 3.343 | 3.750 | 5.499 | 3.494 | Pass |
| Bench 1 including work spheres | 2.951 | 6.269 | 5.557 | 2.264 | Pass |
| Walkway to Y 2.10 | 2.740 | 2.851 | 2.940 | 1.940 | Pass |
| Shelves and headers | 5.832 | 10.535 | 9.453 | 5.803 | Pass |
| Rope drops ±1.50 | 25.877 | 20.994 | 27.515 | 22.645 | Pass |
| Lift shafts | 20.145 | 13.822 | 21.678 | 16.021 | Pass |
| Access decks and hardware | 22.702 | 18.175 | 24.295 | 19.731 | Pass |
| Spawn capsule box | 5.644 | 6.854 | 7.837 | 5.782 | Pass |

**Pass · 31 crane tasks.** Closest is the left foot rider against the balcony return at pickup capture, 1.035 raw, 0.885 after expanding moving faces by 0.15. Padded gaps to balcony / stair / supports / door including pocket are 0.885 / 0.960 / 1.269 / 3.117. Aligned travel minimum 1.245, empty stops and lane 1.810. Hook / mast cable / spreader / lower lines / load minima 2.740 / 3.030 / 2.420 / 3.225 / 2.507. The closest load is the shin.

Sweep the layout waypoints with the ride study's mast offsets, endpoint load boxes, rig anchors, suspended deck and hanger. Bound rotating arms within 10 m of the shoulder. Include capture rectangles, live hip offset, vertical boarding and exit stops and the high empty lane. These are conservative geometric bounds. Arbitrary steering, sway and runtime motion guards remain outside this check.

## Walking and work

**Pass · stair.** X -13.65…-11.85, 1.64 clear inside 0.08 rails. Descend +Z. Both flights use 14 × 0.18 rise / 0.27 going. Continuous hidden planes across the width run (Z,Y) (6.3, 5.04) → (10.08, 2.52) and (12.08, 2.52) → (15.86, 0). Keep treads visual only, collision flush at all four joins. Pitch 33.7°, 11.3° below 45°. The 0.52 × 1.70 capsule has 1.12 spare across and 2.48 / 1.80 spare across / up at the door.

**Pass · overhead.** At least 18.16 to fixed JSON steel, 9.66 under the west duct after recessing the tray, against 2.10 required. The mid flat and floor runout are 1.64 × 2.00. The latter ends at Z 17.86, 0.74 before the column base. Keep the underside of the low flight closed to floor traffic.

**Pass · turns.** Stand toward the east rail at X -12.27 at Z 3.2, 11.08 or 16.86. Turn level over the rails. At 1.10 forward, spheres of radius 0.175, 0.291 (cog, book diagonal) clear even the rising guard by 0.21, 0.09 measured normal to slope. A full spin leaves 0.11 to the wall lining and 0.08 from capsule to rail. From the centreline turn through east only. While walking the centreline the book clears the table by 0.20 laterally. In play the cog stays in the lock and the manual becomes owned. Leave the stair walkable both ways after locking so a missed book remains reachable. No large cargo route assumed.

- **Pass · approach.** The booklet starts 3.20 away. Walk to X −33 on Z 3.2 for a 1.88 pickup. The robot book is 1.33 from X,Z (-12.75, 4.30). The door axis misses the table by 1.675.
- **Pass · rack.** Face south at (−26, 4.30). Front Z 5.60, drawer centres at +0.60, 1.10, 1.60, shelves +0.40, 0.93, 1.46 above H. Farthest front 1.83 against 2.35.
- **Pass · bench.** Keep Z 1.45–2.65 free. Face north at (−21, 2.45). Stand centres X -21.65, -20.35, Y 6.49, Z 1.05. Radius 0.55 leaves 0.20 between spheres and 0.05 over pads. Farthest sphere surface 2.10, pod top 1.59.
- **Pass · lock.** Face east at (−16, 5.40). Shaft, pin and lever tips at (-14.58, 6.52, 5.80) / (-14.64, 6.14, 5.10) / (-14.78, 5.88, 5.65) are 1.48, 1.49, 1.47 away. Clear rays span 28.2° across and 26.6° vertically, including the seated cog for the lower two.

## Open questions

Approve the 5.04 m layout with a panning view from the corner? Book pickup and sightline readability remain player checks.

## Discrepancies

- The door faces east across the hall. The deck masks the near floor at the threshold. A single 90° frame cannot match the concept panorama.
- The suggested wall strip is only 1.15 inside the shell. Between columns the stair can extend to X -11.85 and still clear Foot Bay. A raised leaf also needs 2.50 above the room ceiling inside the wall.
- **Fail if unchanged.** The decorative [west tray](../../../game/workshop/scripts/hangar_dressing.gd) at Y 4.55–4.65 projects 0.35 through the brackets and upper flight. Recess it flush over Z 1.45–16.00. The study assumes both cuts. Geometry only, with no game changes or rendered review.
