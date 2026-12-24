# Brief 5: a power coil and its lead

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model one electromagnet coil of a robot's power core, one black lead and one short cap: 22 part types, 31 pieces. The coil is copper strip wound on edge, like stacked flat washers, on a dark spoked bobbin.
**Look:** `design/torso/core/images/heart.jpg`, view once, for coils and black leads only. `design/torso/core/coil-together.svg` shows them cut open; view once.

## Files, axes, objects

- **Kit:** `models/kit/kit.blend` (materials `K.*`); `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks. Copy `skin()` from `models/leg-3d03/src/knee_build.py`: sharp edges from 0.53 rad, no edge wear on long facets of round parts.
- **New:** `models/power-core/coil.blend`, collection `coil`; script `models/power-core/src/coil.py`.
- **Axes:** model in metres, Z up, X right, Y forward; origin on the core's axis. Sizes below are millimetres and y is from the coil's own middle: **add 100 to every y** (the front coil; the cap is modelled on it too). r is the distance from the axis. Angles from behind (from -Y), anticlockwise from +X.
- **"At 45: u, v":** a block square to the line at that angle; u out along it, v across, anticlockwise. "r 300 cut" means trimmed to that radius.
- **Objects:** one top-level object per piece, `<part_id>__001` and up, pieces of one number sharing one mesh. Origin at its middle; on a plug, on the plug's line. Extras: `instance_id`, `part_id`; `part_name`, `finish` read in code from `design/torso/core/core-components.csv`; `merge_group`, `motion_group` as below; `armor`, `provisional` false.
- **The windings,** PC-307 and PC-309, are twelve turns each, which the game shows one by one. Turn 1 is the mesh of `PC-307__001` itself; turns 2 to 12 are its child objects, `PC-307__001.turn_02` to `.turn_12`, each with its own `merge_group` and `motion_group` and no `instance_id`. 309 likewise. No other children. Like turns share a mesh.
- **Groups,** exact values (the CSV's ranges stand for several):

| Pieces | `merge_group` | `motion_group` |
| --- | --- | --- |
| PC-307, turn nn (01 to 12) | `PC-130 inner_turn_nn` | `inner_turn_nn` |
| PC-309, turn nn | `PC-130 outer_turn_nn` | `outer_turn_nn` |
| PC-319 and PC-320, `__00k`: 1 at y 35, 2 at y 285, 3 on the cap | `PC-131 lock_1`, `PC-131 lock_2`, `PC-321 lock_3` | `lock_1`, `lock_2`, `lock_3` |
| PC-318 `__001`, `__002`, `__003`, the same places | `PC-131`, `PC-131`, `PC-321` | none |
| Others: up to PC-314; 315 to 317; 321 and 322 | `PC-130`; `PC-131`; `PC-321` | none |

- **Not modelled:** screws, the reel. Leave the holes. Threads are plain cylinders at their outer size. No text.

## Parts

Rear is -y. "Both ends" means mirrored in y.

| Part | Qty | Material | Shape |
| --- | --- | --- | --- |
| PC-301 Core tube | 1 | Frame | r 190..198, y -54..54; r 190..195 on to +-60. Groove to r 193, y 56.4..59.6, both ends. Slit 10.4 wide at 225 deg, full length |
| PC-302 Rear cheek | 1 | Grey, matt, edges broken 0.5 | y -60..-54. Hub r 195..212, counterbored to r 199 from y -56.4 out. Five legs out to r 300: at 45 deg 76 wide, 270 deg 80 wide, at 105, 225 and 345 deg 40 wide. Tongue at 225 deg, 10 wide, in to r 190.6, y -56.5..-54. At 45 a through slot in the shape of PC-306 (0.2 gap); hole 17 dia at u 286 v 25; slot u 255.6..268.4, v 29.6..33.4. In the three narrow legs a seat 30.6 wide, from r 283.8 out, 2.1 deep in the outer face, a hook slot r 283.8..287.2, 5.1 deep, and the leg's end cut to r 297.9 |
| PC-303 Front cheek | 1 | Grey, matt | 302 mirrored in y, without the slots and hole at 45 |
| PC-304 Cheek ring | 2 | Chrome | r 193..198.5, y 56.5..59.5, both ends; 12 deg gap at 225 deg |
| PC-305 Core sleeve | 1 | Ivory, matt | r 198..201, y -54..54 |
| PC-306 Start bar | 1 | Copper | At 45, y -60..-54: u 212..262, v -15..15 joined to u 262..300 (r 300 cut), v -34..8. Button 20 dia, y -54..-46 at u 223.5 v 0. Hole at u 286 v -25: 8 dia, countersunk 90 deg to 16 dia at y -60 |
| PC-307 Inner winding | 1 | Copper | Twelve turns r 201..246, from the rear forwards. Turn k starts at y -54+9(k-1): 1 of dark tape (`K.Grey`), then 8 of copper. Turn 1 has a hole 20.4 dia at 45, u 223.5 |
| PC-308 Layer sleeve | 1 | Ivory, matt | r 246..250, y -54..54, open 40 wide at 45 deg; 22 ribs r 250..255, 4 wide, every 15 deg from 67 deg |
| PC-309 Outer winding | 1 | Copper | Twelve turns r 255..300, the same 1 + 8, from the front back: turn 1 at y 45..54, turn 12 at -54..-45. Bites in every turn: at 45 beyond u 274, v +-34; at 105, 225 and 345 deg 2 deep, 31 wide. In turns 4 to 9 (y -27..27): at 270 deg, beyond u 284, v +-17. Turn 12 at 45 keeps its full width from v 14 to 34, with an 8 dia hole at u 286 v 25, countersunk to 16 at y -54, and a tip u 256..268, v 30..33, down to y -58. Turn 1 carries the crossover: at 45, u 246..255, v +-16, y 45..54 |
| PC-310 Short terminal | 1 | Copper | Socket along 45 deg at y -35: 32 dia, u 276..300 (r 300 cut), bore 26 dia from u 278. Foot u 276..296, v -32..-10, y -54..-36, 8 dia blind hole at u 286 v -25 up to y -44 |
| PC-311 Long terminal | 1 | Copper | The same socket at y +35. Tail u 276..296, v 18..32, y -45..45, joined to it by u 276..296, v 8..19, y 26..44; 8 dia hole at u 286 v 25, y -45..-37 |
| PC-312 Terminal cover | 1 | Grey, matt | At 45: u 276..300 (r 300 cut), v +-33.5, y +-53.5, less the two terminals and turn 12's end, 0.3 clear all round; two round holes 32.6 dia at y +-35 show the sockets |
| PC-313 Coil strap | 3 | Grey | At 105, 225, 345 deg: r 298..300, 30 wide, y -60..60; both ends turned in to r 284, 2 thick; hook r 284..287 going 3 further towards the middle |
| PC-314 Notch shoe | 1 | Rubber | At 270: u 284..300 (r 300 cut), v +-17, y +-27, with a pocket v +-13, y +-22 from u 288 out |
| PC-315 Lead bar | 1 | Copper | At 45: u 309..327, v +-15, y 18..302; holes 24 dia at y 35 and 285 |
| PC-316 Lead jacket | 1 | Rubber | At 45: u 300.5..346, v +-35, y 10..310. Open below: u to 309, v +-31, y 14..306; above it a channel for the bar, v +-15, y 18..302, up to u 327. At y 35 and 285 a well 44 dia from u 333 up, hole 16 dia through its floor; two cam ramps on the floor, 3 high over 90 deg, ending in a 0.5 dip, at 15 to 20 from the middle |
| PC-317 Lead base | 1 | Rubber | At 45: u 300.5..309, v +-31, y 14..306; holes 24.4 dia at y 35 and 285, opened to 34.4 below u 305.5 |
| PC-318 Lead pin | 3 | Copper | Along 45 at y 35, 285 and -35: 25.2 dia, u 279..300.5, split in four by 2 wide cuts; collar 34 dia to u 305.5; neck 24 dia to u 327. Bore 18 dia to u 291 narrowing to 10.6 |
| PC-319 Wedge rod | 3 | Chrome | Same lines: foot u 282..291, tapering from 17.8 dia down to 15 at the top; stem 10 dia to u 352 |
| PC-320 Lock knob | 3 | Grey | Same lines: disc 43 dia, u 336..347, edge knurl 1 deep; grip bar 10 wide, 40 long along Y, u 347..359, ends rounded; bore 10 dia from below to u 352; two cam feet below, down to the ramps' tops |
| PC-321 Cap body | 1 | Rubber | At 45: u 300.5..346, v +-35, y -60..-10; below, a bore 34.4 dia to u 305.5, then 24 dia to u 327, and a groove for 322, v -21.3..-2.7, up to u 307.5, from y -35 to the rear; well and ramps as the jacket's, at y -35 |
| PC-322 Earth tongue | 1 | Copper | At 45, strip 18 wide (v -21..-3), 2 thick. Eye 34 dia round v 0, hole 24.4, u 305.5..307.5 at y -35; back at that height to y -78; step out to u 330; back at u 328..330 to y -130.5; half-round bend, outer radius 13.5 round u 316.5, tip at y -144; end u 303..305, forward to y -124. Corners rounded 3 |

All stands locked and plugged in, grip bars along Y. Unlocking turns knob and rod 90 deg about their line and lowers them 3.

## Form

- **Copper first.** Satin, warm. The rim shows flat turns with dark 1 mm lines between, the copper's front outer edge broken 1; the faces, two broad smooth rings.
- **Lead and cap:** plain heavy blocks, long edges rounded 6, ends 4.
- Large round shapes 64 to 96 sides, small ones 24 to 32. Turns 64 sides, **closed solids with all their faces,** as they appear one by one: about 770 triangles each, 18,500 in all. **At most 32,000 triangles,** each part counted once.
- Make `K.Copper`, which the kit lacks: metallic 1, colour 0.72 0.42 0.26, roughness 0.38.

## Checks (one script; it prints PASS or the failing pair)

1. Every size within 0.5 mm, from the mesh. 31 pieces. Closed solids, every turn too.
2. Coil pieces inside r 190..300 and y +-60. Lead and cap, pins and rods excepted: u 300..360, v +-35, y 10..310 and -60..-10; the tongue runs back to y -144, r 303..331.
3. Nothing overlaps; faces that touch are fine. Pins are 0.4 clear in their sockets.
4. Ways in, 5 mm steps: terminals and cover out along 45 deg, 80; shoe down, 60; front cheek +y, rear cheek -y, 100; the whole lead along 45 deg, 60.
5. PC-307 and PC-309: own mesh and eleven children each; no face missing with turns 1 to n shown.

## Working rules

- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`. Run shared scripts, unread. Rewrite `models/power-core/work/coil/CHECKPOINT.md` each round, at most 15 lines. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size and report it. End with at most 10 lines: files, checks, triangles, deviations.
- **Export:** `/opt/homebrew/bin/blender --background models/power-core/coil.blend --python models/tools/blender_export.py -- --collection coil --out models/power-core/output/coil.glb --parts design/torso/core/core-components.csv --subset`; it must print PASS.

## Evidence

One montage a round, at most 1600 px, viewed once. Five views: coil, lead and cap from the rear right; rear face; cut through both sockets at 45 deg; outer winding at six turns; all apart along Y.
