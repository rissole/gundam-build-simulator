# Brief 6: power core shell, panels and lid

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model the drum of a robot's power core piece by piece: two rails, rolled skins, end rims, four coil cradles with their wedges, ribs. Twenty part types. Nose, catches and ring are other runs.

## Files

- **Look, view once:** `design/torso/core/shell-apart.svg` (pieces), `design/torso/core/images/heart.jpg` (surface only).
- **Kit:** `models/kit/kit.blend` (materials `K.*`); `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks. Copy `skin()` from `models/leg-3d03/src/knee_build.py`: sharp edges from 0.53 rad before weighted normals, no edge wear on long facets of round parts.
- **New:** `models/power-core/06-shell.blend`, collection `06-shell`; script `models/power-core/src/06-shell.py`.

## Axes and objects

Metres, Z up, X right, Y forward; origin on the core's axis. Every piece in its finished place. Angles from behind (from -Y), anticlockwise from +X. r is the distance from the axis. "Radial" holes point at the axis.
One top-level object per piece, `<part_id>__001` and up, origin at its middle; pieces of one number share one mesh. Extras: `instance_id`; `part_id`, `part_name` and `finish` read in code from the CSV; `merge_group` exactly as in the table; `armor` and `provisional` false.
Plain screws, washers and dowels are not modelled: leave their holes. Threads are plain cylinders at their outer size.
**Said once:** *flush M12* is a Ø13 hole with a 90° countersink Ø24.4; *flush M8* Ø9 with Ø16.4. A *cramp seat*, in a seam face over the rim's middle, spans rim and skin: a round-ended pocket for PC-206, 8 deep, 22.4 wide, r 0.352..0.4165; in its floor blind M8 × 11 at r 0.366, Ø10 × 15 at r 0.406.
A *stud pocket*, inside a skin: a round-ended slot 19.6 (round the drum) × 10.6, r 0.390..0.397, over a hollow Ø20 to r 0.405. The hollow is two opposite quarter sectors beside the slot, so a T-head turns 90° clockwise seen from inside, then stops; under the slot's edge a ramp, r 0.396 to 0.397.

## Parts

Mirror pairs marked "turned" are the same mesh turned 180° about the upright line X 0, Y -0.23.

| Part | Count, group | Shape |
| --- | --- | --- |
| PC-201 Narrow keel rail | 1, PC-100 | T, Y -1.03..+0.57, at 225°. Head r 0.435..0.447, 0.040 wide. Neck 0.020 wide, r 0.420..0.438. On it a wedge tongue r 0.410..0.420: outer flank radial, flank nearest the bottom upright (so 0.010 wide at r 0.410). Four radial M12 holes from the tongue to r 0.442 at Y +0.45, +0.02, -0.49, -0.92 |
| PC-202 Wide keel rail | 1, PC-100 | The same at 315°, mirrored, head 0.060 wide |
| PC-203 Bottom skin | 1, PC-100 | r 0.39..0.42, Y -1.03..+0.57, 219.6..320.4°. Outside, grooves for both tongues, 0.2 mm clear. Inside, a groove round each end, 10.2 wide, 8.5 deep, middle at Y -1.015 and +0.555. Holes Ø13 for the rail screws. In each seam face a cramp seat at both ends. Blind M12 × 18 under every hole of saddles and upstands. Under each saddle's middle a peg hole Ø12.4 × 8. Boss seat Ø30 × 5 at 270°, Y +0.345, and blind M12 × 18 at X ±0.05, Y +0.356. PC-221's slot and peg holes |
| PC-204 Bottom rear rim | 1, PC-100 | r 0.30..0.39, Y -1.03..-1.00, 219.6..320.4°, tongue 0.010 × 0.008 round its outside. From the rear: M16 through at r 0.36, 248 and 292°; pockets Ø22 × 13 at r 0.33, 225 and 315°. A cramp seat in each end |
| PC-205 Bottom front rim | 1, PC-100 | The same at Y +0.54..+0.57, without the holes and pockets at r 0.36 and 0.33; from inside, blind M12 × 16 at r 0.318, 235, 258, 282 and 305° |
| PC-206 Rim cramp | 16: 4 in PC-100, 4 in each side panel, 4 in PC-112 | Bar 0.064 long (r 0.352..0.416), 0.022 along Y, 8 mm thick, ends rounded. Flush in its cramp seat. Flush M8 at r 0.366; peg Ø10 × 14 at r 0.406 |
| PC-215 Cradle wall | 8, PC-100 | r 0.27..0.39, 232..308°, 0.020 thick; inner faces 0.062 from the coils' middles, Y +0.10, -0.22, -0.54, -0.86. Away from the coil a foot r 0.378..0.390, 0.018 along Y, 234..306°, no holes. Two flat slots through it at 243 and 297°, 0.0404 across, r 0.3058..0.3182. Coil side, at 270°, r 0.288: recess Ø22.4 × 7.5 with a Ø12 hole through |
| PC-216 Coil saddle | 4, PC-100 | A bridge. Floor r 0.302..0.322, 239..301°, 0.124 along Y. Under it at 270° a rib 0.020 wide to r 0.39 with one peg Ø12 × 7 in its middle. At each end a leg 239..241° (299..301°) down to a foot r 0.375..0.390, 230..241° (299..310°), both 0.044 along Y, foot corners R10, hole Ø13 at 232° (308°). Slot 0.0182 × 0.0402 × 4 deep at 270° with a blind M8 to r 0.3215. Recesses Ø22.4 × 8 at 250 and 290° with Ø12 holes |
| – its four tabs | | At 243 and 297°, both ways along Y: flat, 0.040 across, r 0.306..0.318, out to 0.098 from the coil's middle. In each a slot 0.0144 across, from 0.080 to a sloping end, 0.0896 at r 0.306, 0.0884 at r 0.318 |
| PC-222 Cradle wedge | 16, PC-100 | In each tab, along its radius: 0.014 across, r 0.284..0.334. Flat side on the wall, 0.082 from the coil's middle; the other slopes 1 in 10: 9.8 thick at r 0.284, 4.8 at 0.334. Head, r 0.284..0.292, reaches out to 0.098: a lip for a claw. Tail chamfered 1.5 |
| PC-217 Coil dog | 4, PC-100 | 0.018 × 0.040 along Y, r 0.292..0.306 at 270°, top edges broken 2; sunk M8 hole, Ø14 × 8 |
| PC-218 Rubber button | 18: 16 PC-100, 2 PC-115 | Head Ø22 × 10, domed 1 mm, stem Ø12 × 10 with a rounded end. In saddles its top is at r 0.300; in walls 2.5 mm proud. The two on the nose cover: at r 0.291..0.3015, 70 and 110°, Y +0.555 |
| PC-219 Far upstand | 3, PC-100 | r 0.378..0.390, 199.6..229°, 0.100 along Y at Y +0.30, -0.23, -0.76. Hole Ø17 at 205° with a Ø26 seat, 0.3 deep, inside. Flush M12 at 222.5°, 0.030 either side of its middle. Ends rounded |
| PC-220 Near upstand | 3, PC-100 | The same from 311 to 340.4°, but at 335° a round boss Ø30 in to r 0.366 with M12 through. Flush M12 at 317.5° |
| PC-221 Red mark | 1, PC-100 | 0.120 along Y at +0.16, 0.014 wide, 4 thick, flush outside at 318.2°; two pegs Ø8 × 10, 0.045 either side of its middle |
| PC-225 Side skin | 2, PC-110 (far one turned) | r 0.39..0.42, Y -1.03..+0.57, -39.6..46.8°. At -25°, Y +0.30, -0.23, -0.76: M16 through, counterbore Ø28 × 13 outside. Blind M12 × 20 from outside at 42.3°, Y +0.15 and -0.61. Grooves round both ends as PC-203; four cramp seats. Inside, at each rib's Y: peg hole Ø12.4 × 9 at 8°, stud pockets at -12 and 28°; keeper pockets 0.060 along Y, r 0.390..0.398, 40.3..46.5°, at Y +0.37, -0.03, -0.43, -0.83, two blind M8 to r 0.408 in each at 42.5°, 0.020 either side |
| PC-226 Side rim | 4, PC-110 | As PC-205 for size, -39.6..46.8°. M16 through at r 0.36, 22 and -22°. Pocket Ø22 × 13 at r 0.33, 45°, running out level (along X) through the upper edge, **cut from both faces**: one mesh for both ends. A cramp seat in each end |
| PC-227 Hoop rib | 6: 2 in each side panel, 2 in PC-112 | r 0.362..0.390, 0.026 along Y, 52° long, at Y +0.12 and -0.58; middle at 8° (far 172°, lid 90°). Peg Ø12 × 8 outwards in its middle. At ±20° for the studs: Ø20.6 from inside to r 0.374, then a round-ended slot through, 19.6 along the rib × 10.6. Ends sloped |
| PC-223 Quarter-turn stud | 12: 4 in each side panel, 4 in PC-112 | Along the radius in each rib hole. Collar Ø20, r 0.366..0.374, hex socket 10 across flats × 6; shank Ø10; T-head r 0.397..0.403, a strip 10 wide cut from a Ø19 disc. Shown locked: T-head along Y |
| PC-231 Lid skin | 1, PC-112 | As PC-225, 46.8..133.2°, no through holes. Blind M12 × 20 from outside at 51.3 and 128.7°, Y +0.15. Rib pegs' holes at 90°, stud pockets at 70 and 110°. At each catch (same four Y, both edges): spring pocket Ø14.6 × 19 at 56.7° and two blind M8 × 16 at 57.5°, 0.0225 either side along Y |
| PC-232 Lid rim | 2, PC-112 | 46.8..133.2°. Size, tongue and cramp seats of PC-226; no M16 holes, no Ø22 pockets |

## Form

A plain, smooth drum outside: no screw heads, lines or ribs. Broken edges 1.5 to 3 mm. Seams between the skins read as 3 mm: chamfer the outer edges, don't move the faces.
**Finish:** `K.Ivory` skins, rims, walls, saddles, ribs; `K.Frame` rails, upstands; `K.Grey` cramps; `K.Chrome` dogs, wedges, studs; `K.Rubber` buttons; `K.Red` mark. Curves 96 sides a circle. At most 40,000 triangles, each part type once.

## Checks (one script, prints PASS or the failure)

1. Every size within 0.5 mm, from the mesh. Closed solids. Counts too. 2. No overlaps, rubber and threads excepted. 3. The turned side panel matches the far upstands' holes and leaves the same outline.
4. Straight up lift the bottom skin (0.3 m, off both rails), rims and saddles. A wedge draws out along its radius; then its wall slides 36.5 mm along Y off the tabs. A stud turned 90° draws out. 5. With coils (r 0.19..0.30, 0.120 long at the four Y) in place, every wall is 2 mm clear and each dog reaches r 0.292.
6. Nothing outside r 0.42 but the rails.
7. `/opt/homebrew/bin/blender --background models/power-core/06-shell.blend --python models/tools/blender_export.py -- --collection 06-shell --out models/power-core/output/06-shell.glb --parts design/torso/core/core-components.csv --subset` prints PASS.

## Evidence

One montage a round, at most 1600 px, viewed once. Final: together from the near rear; lid and near panel away; one cradle close; a cramp in its seam face; all apart.

## Working rules

- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`. Run shared scripts, unread. Rewrite `models/power-core/work/06-shell/CHECKPOINT.md` each round, at most 15 lines; at 180k context, finish.
- If numbers conflict, keep the mating size and report it. End with at most 10 lines: files, checks, triangles, deviations.
