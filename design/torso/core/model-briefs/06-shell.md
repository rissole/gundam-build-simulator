# Brief 6: power core shell, panels and lid

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model the drum of a robot's power core as the pieces the player builds it from: two rails, rolled skins, end rims, four coil cradles, ribs. Eighteen part types. The nose, the catches and the ring are other runs.

## Files

- **Look, view once:** `design/torso/core/shell-apart.svg` (pieces), `design/torso/core/images/heart.jpg` (surface only; ignore its bolted leads, ribs and panel lines).
- **Kit:** `models/kit/kit.blend` (materials `K.*`); `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks. Copy `skin()` from `models/leg-3d03/src/knee_build.py`: sharp edges from 0.53 rad before weighted normals, no edge wear on long facets of round parts.
- **New:** `models/power-core/06-shell.blend`, `models/power-core/src/06-shell.py`, output in `models/power-core/output/`. Collection `06-shell`.

## Axes and objects

Metres, Z up, X right, Y forward; origin on the core's axis. Every piece in its finished place. Angles from behind (from −Y), anticlockwise from +X. r is the distance from the axis. "Radial" holes point at the axis.
One top-level object per piece, `<part_id>__001` and up, origin at its middle; pieces of one number share one mesh. Extras: `instance_id`; `part_id`, `part_name` and `finish` read in code from the CSV; `merge_group` = the sub-assembly named below; `armor` and `provisional` false.
Plain screws, washers and dowels are not modelled: leave their holes. Threads are plain cylinders.

## Parts

Mirror pairs marked "turned" are the same mesh turned 180° about the upright line X 0, Y −0.23.

| Part | Count, group | Shape |
| --- | --- | --- |
| PC-201 Narrow keel rail | 1, PC-100 | T, Y −1.03..+0.57, at 225°. Head r 0.435..0.447, 0.040 wide. Neck 0.020 wide, r 0.420..0.438. On it a wedge tongue r 0.410..0.420: outer flank radial, flank nearest the bottom upright (so 0.010 wide at r 0.410). Four radial M12 holes from the tongue to r 0.442 at Y +0.45, +0.02, −0.49, −0.92 |
| PC-202 Wide keel rail | 1, PC-100 | The same at 315°, mirrored, head 0.060 wide |
| PC-203 Bottom skin | 1, PC-100 | r 0.39..0.42, Y −1.03..+0.57, 219.6..320.4°. Outside, grooves for both tongues, 0.2 mm clear. Inside, a groove round each end, 0.010 wide, 0.0085 deep, middle at Y −1.015 and +0.555. Holes Ø13 for the rail screws. In each seam face at both ends, a cramp's pocket and peg hole. Blind M12, 0.016 deep, under every foot hole below. Under each saddle two Ø12.4 × 8 peg holes at 270°, 0.03 either side of its middle. Boss seat Ø30 × 5 at 270°, Y +0.345, and M12 at X ±0.05, Y +0.356. Red mark's slot |
| PC-204 Bottom rear rim | 1, PC-100 | r 0.30..0.39, Y −1.03..−1.00, 219.6..320.4°, tongue 0.010 × 0.008 round its outside. From the rear: M16 through at r 0.36, 248 and 292°; pockets Ø22 × 13 at r 0.33, 225 and 315°. Cramp pockets in both ends |
| PC-205 Bottom front rim | 1, PC-100 | The same at Y +0.54..+0.57, plain outside; from inside, blind M12 × 16 at r 0.318, 235, 258, 282 and 305° |
| PC-206 Rim cramp | 16: 4 in PC-100, 4 in each side panel, 4 in PC-112 | Bar 0.064 long (r 0.352..0.416), 0.022 along Y, 8 mm thick, ends rounded. Lies flush in a seam face, over the rim's middle. Countersink for an M8 flush screw at r 0.366; peg Ø10 × 14 at r 0.406 |
| PC-215 Cradle wall | 8, PC-100 | r 0.27..0.39, 232..308°, 0.020 thick; inner faces 0.062 from the coil's middle, at Y +0.10, −0.22, −0.54, −0.86. Away from the coil a foot r 0.378..0.390, 0.040 along Y, 234..306°, with flush M12 holes at 262 and 278°. Coil side: slots for the saddle's tabs, and at 270°, r 0.288 a recess Ø22.4 × 7.5 with a Ø12 hole through |
| PC-216 Coil saddle | 4, PC-100 | Floor r 0.302..0.322, 234..306°, 0.124 along Y. Under it at 270° a rib 0.020 wide to r 0.39, two pegs Ø12 × 7. Two tabs each end, 0.040 × 0.012 × 0.010, at 243 and 297°. Slot 0.018 × 0.040 × 4 deep at 270° with a blind M8 to r 0.321. Recesses Ø22.4 × 8 at 250 and 290° with Ø12 holes |
| PC-217 Coil dog | 4, PC-100 | 0.018 × 0.040 along Y, r 0.292..0.306 at 270°, top edges broken 2 mm; sunk hole for an M8 screw, Ø14 × 8 |
| PC-218 Rubber button | 18: 16 PC-100, 2 PC-115 | Head Ø22 × 10, domed 1 mm, stem Ø12 × 10 with a rounded end. In saddles its top is at r 0.300; in walls 2.5 mm proud, so each presses a coil 0.5 mm. The two on the nose cover: at r 0.291..0.3015, 70 and 110°, Y +0.555 |
| PC-219 Far upstand | 3, PC-100 | r 0.378..0.390, 199.6..229°, 0.100 along Y at Y +0.30, −0.23, −0.76. Hole Ø17 at 205° with a Ø26 × 0.3 seat inside. Flush M12 at 222.5°, Y ±0.030. Ends rounded |
| PC-220 Near upstand | 3, PC-100 | The same from 311 to 340.4°, but at 335° a round boss Ø30 in to r 0.366 with M12 through. Flush M12 at 317.5° |
| PC-221 Red mark | 1, PC-100 | 0.120 along Y at +0.16, 0.014 wide, 4 thick, flush outside at 318.2°; two pegs Ø8 × 10 |
| PC-225 Side skin | 2, PC-110 (far one turned) | r 0.39..0.42, Y −1.03..+0.57, −39.6..46.8°. At −25°, Y +0.30, −0.23, −0.76: M16 through, counterbore Ø28 × 13 outside. Blind M12 × 18 from outside at 42.3°, Y +0.15 and −0.61. Grooves round both ends as PC-203; four cramp pockets. Inside: rib holes; keeper pockets 0.060 along Y, r 0.390..0.398, 40.3..46.5°, at Y +0.37, −0.03, −0.43, −0.83, two blind M8 × 16 in each at 42.5°, 0.020 either side |
| PC-226 Side rim | 4, PC-110 | As PC-205 for size, −39.6..46.8°. M16 through at r 0.36, 22 and −22°. Pocket Ø22 × 13 at r 0.33, 45°, running out level (along X) through the upper edge, **cut from both faces**, so one mesh serves both ends |
| PC-227 Hoop rib | 6: 2 in each side panel, 2 in PC-112 | r 0.362..0.390, 0.026 along Y, 52° long, at Y +0.12 and −0.58; middle at 8° (far 172°, lid 90°). Peg Ø12 × 8 outwards in its middle; at ±20° Ø13 holes with Ø19 × 12 counterbores inside. Ends sloped |
| PC-231 Lid skin | 1, PC-112 | As PC-225, 46.8..133.2°, no through holes. Blind M12 × 18 from outside at 51.3 and 128.7°, Y +0.15. Rib holes. At each catch (same four Y, both edges): spring pocket Ø14.6 × 12 at 56.7° and two blind M8 × 16 at 57.5°, 0.0225 either side along Y |
| PC-232 Lid rim | 2, PC-112 | As PC-226 without holes or pockets, 46.8..133.2° |

## Form

A plain, smooth drum: no screw heads, lines or ribs outside. Broken edges 1.5 to 3 mm. Seams between the four skins read as 3 mm: chamfer the outer edges, don't move the faces. Inside is honest workshop metal: visible screw seats, rounded rib ends.
**Finish:** `K.Ivory` skins, rims, walls, saddles, ribs; `K.Frame` rails, upstands; `K.Grey` cramps; `K.Chrome` dogs; `K.Rubber` buttons; `K.Red` mark. Curves 96 sides to the full circle. At most 40,000 triangles, each part type once.

## Checks (one script; print PASS or the failing pair)

1. Every size above within 0.5 mm, from the mesh. Closed solids. Counts as the table. 2. No overlaps, rubber and threads excepted. 3. The turned side panel matches the far upstands' holes and leaves the same outline.
4. The bottom skin lifts 0.3 m straight up off both rails; each rim and saddle lifts straight up. 5. With coils (r 0.19..0.30, 0.120 long at the four Y) in place, every wall is 2 mm clear and each dog reaches r 0.292.
6. Nothing outside r 0.42 but the rails.
7. `/opt/homebrew/bin/blender --background models/power-core/06-shell.blend --python models/tools/blender_export.py -- --collection 06-shell --out models/power-core/output/06-shell.glb --parts design/torso/core/core-components.csv --subset` prints PASS.

## Evidence

One montage a round, at most 1600 px, viewed once. Final: together from the near rear; open, lid and near panel away; one cradle close; a seam face with its cramp; all pulled apart.

## Working rules

- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`. Run shared scripts, unread.
- Rewrite `models/power-core/work/06-shell/CHECKPOINT.md` each round, at most 15 lines. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
