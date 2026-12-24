# Brief 5: a power coil and its lead

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model one electromagnet coil of a robot's power core, one black lead and one short cap, as the player builds them: 22 simple part types, 31 pieces. The coil is copper strip wound on edge, like a stack of flat washers, on a dark spoked bobbin, with three thin dark straps. The lead is a heavy black bridge with two round knobs; the cap has a copper tail.
**Look:** `design/torso/core/images/heart.jpg`, view once, for the coils and black leads only. `design/torso/core/coil-together.svg` shows these parts cut open; view once.

## Files, axes, objects

- **Kit:** `models/kit/kit.blend` (materials `K.*`); `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks. Copy `skin()` from `models/leg-3d03/src/knee_build.py`: sharp edges from 0.53 rad before weighted normals, no edge wear on long facets of round parts.
- **New:** `models/power-core/coil.blend`, script `models/power-core/src/coil.py`, output in `models/power-core/output/`, one collection `coil`.
- **Axes:** model in metres, Z up, X right, Y forward; origin on the core's axis. Sizes below are millimetres and y is from the coil's own middle: **add 100 to every y** (this is the front coil, middle at Y +0.100; the cap is modelled on it too). r is the distance from the axis. Angles from behind (from -Y), anticlockwise from +X.
- **"At 45: u, v":** a block square to the line at that angle; u runs out along it, v across it, anticlockwise. "r 300 cut" means trimmed to that radius.
- **Objects:** one top-level object per piece, `<part_id>__001` and up, pieces of one number sharing one mesh. Origin at the piece's middle; for pieces on a plug, on the plug's line. Extras: `instance_id`, `part_id`; `part_name`, `finish`, `merge_group` and `motion_group` read in code from its row in `design/torso/core/core-components.csv`
  (if a row is missing there, from `rows-coil.csv` beside it); `armor` and `provisional` false.
- **Children only here:** PC-307 and PC-309 each have twelve child meshes `turn_01`..`turn_12` in winding order (307 from the rear forwards, 309 from the front back); the parent object is an empty mesh-free node. The game shows them one by one. No other children.
- **Not modelled:** screws, the reel. Leave the holes. Threads are plain cylinders at their outer size, no helix, no text.

## Parts

Rear is -y. "Both ends" means mirrored in y. Counts are for this file.

| Part | Qty | Material | Shape |
| --- | --- | --- | --- |
| PC-301 Core tube | 1 | Frame | r 190..198, y -54..54; r 190..195 on to +-60. Groove to r 193, y 56.4..59.6, both ends. Slit 10.4 wide at 225 deg, full length |
| PC-302 Rear cheek | 1 | Grey, matt | y -60..-54. Hub r 195..212, counterbored to r 199 from y -56.4 out. Five legs out to r 300: at 45 deg 76 wide, 270 deg 80 wide, at 105, 225 and 345 deg 40 wide. Tongue at 225 deg, 10 wide, in to r 190.6, y -56.5..-54. At 45 a through slot in the shape of PC-306 (0.2 gap); hole 17 dia at u 286 v 25; slot u 255.6..268.4, v 29.6..33.4. In the three narrow legs a seat 30.6 wide, from r 283.8 out, 2.1 deep in the outer face, a hook slot r 283.8..287.2, 5.1 deep, and the leg's end cut to r 297.9 |
| PC-303 Front cheek | 1 | Grey, matt | The mirror of 302 in y, without the slots and hole at 45 |
| PC-304 Cheek ring | 2 | Chrome | r 193..198.5, y 56.5..59.5, both ends; 12 deg gap at 225 deg |
| PC-305 Core sleeve | 1 | Ivory, matt | r 198..201, y -54..54 |
| PC-306 Start bar | 1 | Copper | At 45, y -60..-54: u 212..262, v -15..15 joined to u 262..300 (r 300 cut), v -34..8. Button 20 dia, y -54..-46 at u 223.5 v 0. Hole at u 286 v -25: 8 dia, countersunk 90 deg to 16 dia at y -60 |
| PC-307 Inner winding | 1 | Copper | Twelve turns r 201..246. Turn k: y -54+9(k-1), first 1 dark tape, then 8 copper. Turn 1 has a hole 20.4 dia at 45, u 223.5 |
| PC-308 Layer sleeve | 1 | Ivory, matt | r 246..250, y -54..54, open 40 wide at 45 deg; 22 ribs r 250..255, 4 wide, every 15 deg from 67 deg |
| PC-309 Outer winding | 1 | Copper | Twelve turns r 255..300, the same 1 + 8, turn 1 at y 45..54 and turn 12 at -54..-45. Bites in every turn: at 45 beyond u 274, v +-34; at 105, 225 and 345 deg 2 deep, 31 wide. In the six turns y -27..27: at 270 deg, beyond u 284, v +-17. Turn 12 at 45 keeps its full width from v 14 to 34, with an 8 dia hole at u 286 v 25, countersunk to 16 at y -54, and a tip u 256..268, v 30..33, down to y -58. Turn 1 carries the crossover: at 45, u 246..255, v +-16, y 45..54 |
| PC-310 Short terminal | 1 | Copper | Socket along 45 deg at y -35: 32 dia, u 276..300 (r 300 cut), bore 26 dia from u 278. Foot u 276..296, v -32..-10, y -54..-36, 8 dia blind hole at u 286 v -25 up to y -44 |
| PC-311 Long terminal | 1 | Copper | The same socket at y +35. Tail u 276..296, v 18..32, y -45..45, joined to it by u 276..296, v 8..19, y 26..44; 8 dia hole at u 286 v 25, y -45..-37 |
| PC-312 Terminal cover | 1 | Grey, matt | At 45: u 276..300 (r 300 cut), v +-33.5, y +-53.5, less the two terminals and turn 12's end, 0.3 clear all round; two round holes 32.6 dia at y +-35 show the sockets |
| PC-313 Coil strap | 3 | Grey | At 105, 225, 345 deg: r 298..300, 30 wide, y -60..60; both ends turned in to r 284, 2 thick; hook r 284..287 going 3 further towards the middle |
| PC-314 Notch shoe | 1 | Rubber | At 270: u 284..300 (r 300 cut), v +-17, y +-27, with a pocket v +-13, y +-22 from u 288 out |
| PC-315 Lead bar | 1 | Copper | At 45: u 309..327, v +-15, y 18..302; holes 24 dia at y 35 and 285 |
| PC-316 Lead jacket | 1 | Rubber | At 45: u 300.5..346, v +-35, y 10..310. Open below: u to 309, v +-31, y 14..306; above it a channel for the bar. At y 35 and 285 a well 44 dia from u 333 up, hole 16 dia through its floor; two cam ramps on the floor, 3 high over 90 deg, ending in a 0.5 dip, at 15 to 20 from the middle |
| PC-317 Lead base | 1 | Rubber | At 45: u 300.5..309, v +-31, y 14..306; holes 24.4 dia at y 35 and 285, opened to 34.4 below u 305.5 |
| PC-318 Lead pin | 3 | Copper | Along 45 at y 35, 285 and -35: 25.2 dia, u 279..300.5, split in four by 2 wide cuts; collar 34 dia to u 305.5; neck 24 dia to u 327. Bore 18 dia to u 291 narrowing to 10.6 |
| PC-319 Wedge rod | 3 | Chrome | Same lines: foot u 282..291, tapering from 17.8 dia down to 15 at the top; stem 10 dia to u 352 |
| PC-320 Lock knob | 3 | Grey | Same lines: disc 43 dia, u 336..347, fine edge knurl; grip bar 10 wide, 40 long along Y, u 347..359, ends rounded; bore 10 dia from below to u 352; two cam feet below, down to the ramps' tops |
| PC-321 Cap body | 1 | Rubber | At 45: u 300.5..346, v +-35, y -60..-10; below, a bore 34.4 dia to u 305.5, then 24 dia to u 327, and a groove for 322; well and ramps as the jacket's, at y -35 |
| PC-322 Earth tongue | 1 | Copper | At 45, strip 18 wide (v -21..-3), 2 thick. Eye 34 dia round v 0, hole 24.4, u 305.5..307.5 at y -35; back at that height to y -78; step out to u 330; back at u 328..330 to y -130.5; half-round bend, outer radius 13.5 round u 316.5, tip at y -144; end u 303..305, forward to y -124. Corners rounded 3 |

Everything stands locked and plugged in: grip bars along Y. Unlocking turns a knob 90 deg about its line and lowers knob and rod 3.

## Form

- **Copper first.** Satin, warm, lacquered. The rim shows twelve flat turns with dark 1 mm lines between; each turn's outer edges broken 1. The faces show two broad smooth rings with a thin pale gap between them. No round wire, no helix.
- **Dark board** (cheeks, cover) is matt with crisp edges broken 0.5; **straps** are plain bent steel, lying flush at r 300.
- **Lead:** a plain heavy block, long edges rounded 6, ends 4, no ribs or panel lines. The knobs are its only detail. The cap is the same family, short, with one knob.
- Large round shapes 64 to 96 sides, small ones 24 to 32. Turns 64 sides, their faces against each other left out. **At most 25,000 triangles,** each part type counted once.
- Make `K.Copper` in the kit's style if the kit lacks it.

## Checks (one script; it prints PASS or the failing pair)

1. Every size above within 0.5 mm, from the mesh. Counts as the table: 31 pieces. Closed solids, except the turns' hidden faces.
2. Coil pieces inside r 190..300 and y +-60. Lead and cap, pins and rods excepted: u 300..360, v +-35, y 10..310 and -60..-10; the tongue alone runs back to y -144, r 303..331.
3. Nothing overlaps; faces that touch are fine. The pins in their sockets don't touch the walls (0.4 clear).
4. Ways in, 5 mm steps: terminals and cover straight out along 45 deg, 80; shoe down, 60; front cheek +y and rear cheek -y, 100; the whole lead along 45 deg, 60.
5. The two sockets' bores: 26 dia, 22 deep, at y -35 and +35. Notch at 270 deg: 26 wide, 44 long, floor at 288.
6. PC-307 and PC-309 each have twelve named children, and showing the first n leaves no hole in them.

## Working rules

- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Chain a render and its check in one command. Trim output with `| tail -20`. Run shared scripts, unread.
- Rewrite `models/power-core/work/coil/CHECKPOINT.md` each round, at most 15 lines: saved files, what passed with numbers, what is next. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
- **Export:** `/opt/homebrew/bin/blender --background models/power-core/coil.blend --python models/tools/blender_export.py -- --collection coil --out models/power-core/output/coil.glb --parts design/torso/core/core-components.csv --subset`; it must print PASS.

## Evidence

One montage a round, at most 1600 px, viewed once, lit so dark metal reads. Final, five views: coil with lead and cap from the rear right; the coil's rear face straight on; cut through both sockets at 45 deg; the outer winding at six turns of twelve; all 31 pieces pulled apart along Y.
