# Brief 03-latch: the pressure door's lever, shaft, disc and eight latches

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model the moving half of a round pressure door for a robot's power core: a heavy forged lever turns a slotted disc, and its slots drive eight bolts outwards. 18 kinds of piece. The plate, rim and windows are another brief (`01-door`); this one is modelled shut and latched, lever at −22.5°.

## Files and rules

- **Look, view once:** `design/torso/core/images/door.jpg` (ignore its raised dock-bolt heads), `design/torso/core/door-apart.svg`, `design/torso/core/door-together.svg`. Pictures decide surface; this brief decides shape, size and count.
- **Shapes in code:** `design/torso/core/door_checks.py` has each piece as an exact test in the table `S`, and `pieces(t)` places all of them, lever t degrees short of shut. Import it as check 1 says; don't read it through.
- **Kit:** `models/kit/kit.blend` (materials `K.*`); `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks. Copy `skin()` from `models/leg-3d03/src/knee_build.py`: sharp edges from 0.53 rad before weighted normals, no edge wear on long facets of round parts.
- **Finish** (from the CSV): dark steel `K.Grey`, bright steel `K.Chrome`, ochre `K.Ochre`, bronze `K.Bronze`; the kit has all four.
- **Objects:** one top-level object per piece, `<part_id>__001` and up, in its finished place, origin on its pivot (or its middle), pieces of one number sharing one mesh. Child objects only for what the player never separates. Extras: `instance_id`, `part_id`, `part_name` and `finish` read in code from `design/torso/core/core-components.csv`, `merge_group` and `motion_group` from **Groups** below, `armor` and `provisional` false.
- **Not modelled:** plain screws, washers and dowels (PC-F, PC-H, PC-D, H-, W-). Leave their holes. Threads are plain cylinders at the outer size.
- **New files:** `models/power-core/03-latch.blend`, script `models/power-core/src/03-latch.py`, output `models/power-core/output/`.
- **Export:** `/opt/homebrew/bin/blender --background models/power-core/03-latch.blend --python models/tools/blender_export.py -- --collection 03-latch --out models/power-core/output/03-latch.glb --parts design/torso/core/core-components.csv --subset`; it must print PASS.
- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`. Run shared scripts, unread. Rewrite `models/power-core/work/03-latch/CHECKPOINT.md` each round, at most 15 lines. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.

## Axes

Metres in the file, Z up, X right, Y forward; origin on the core's axis. **Sizes below are millimetres.** r is the distance from the axis. **d is the depth behind the door's front face: Y = −1.06 − d/1000.** Angles from behind (from −Y), anticlockwise from +X. "u" runs outwards along a piece's angle, "w" across it.

## Parts: one latch, placed eight times at 22.5 + 45k°

Its middle line lies at d 40. u is the radius with the bolt home.

| Part | Count | Shape |
| --- | --- | --- |
| PC-520 Guide block | 8 | u 288..332. Body 37 wide, d 18..64; ears out to w ±32, d 18..28, with Ø8 holes at w ±25.3, u 310. Bore Ø30 |
| PC-521 Guide bush | 8 | Ø30 outside, Ø24 inside, u 288..332 |
| PC-522 Latch bolt | 8 | Rod Ø24, u 214..382.2; head Ø36, u 382.2..437, the last 14 mm tapering to Ø22. Blind Ø12 hole at u 223 from the door's side, to d 46: 6 mm of rod stays whole behind it |
| PC-523 Return spring | 8 | Coil Ø34, wire 2.5, 10 turns and closed ends; u 232..288 home, 182..288 drawn |
| PC-524 Bolt tail | 8 | Collar Ø36, u 210..232, bore Ø24 from u 214 outwards; under it a flat foot 28 wide down to d 20.5. Ø12 hole at u 223 in the foot's face, straight up into the bore, in line with the bolt's: it opens towards the door only, and nothing shows from behind (a dowel, not modelled, is pressed in there, d 21..46). Tang 14 wide, d 22..34, from the collar in to u 95, end rounded r 7; Ø8 thread there |
| PC-525 Cam follower | 8 | At u 95, along the depth: stud Ø8, d 22.5..34; roller Ø10, d 34..50, hex socket 5 across flats × 5 deep in its rear end. One piece |

## Parts on the axis, turning with the lever

| Part | Count | Shape |
| --- | --- | --- |
| PC-530 Shaft bush (stays still) | 1 | Bore Ø52. Ø62, d 13.5..32; flange Ø72, d 32..35.5 |
| PC-531 Lever shaft | 1 | d 8..13.5: Ø36 with two flats 28 apart, facing 16.5° and 196.5°. Ø52 to d 36, collar Ø70 to 40, Ø60 to 58, Ø54 to 194, Ø50 (thread) to 218. Key slot 16 wide at 157.5° (opposite the lever), floor at r 22.5, from d 41 to the rear end. Ring groove d 50.2..53.2, floor r 28.5. Ø12 thread in the front end to d 25 |
| PC-532 Long key | 1 | 16 wide, r 22.5..34.7, d 41..191, at 157.5° |
| PC-533 Slotted disc | 1 | r 106, d 36..50, bore Ø60, front recess Ø70 × 4, key slot 16 wide to r 36. Eight slots 10.5 wide with round ends: see the law |
| PC-534 Retaining ring | 1 | r 28.5..37, d 50.2..53.2, an 18 mm gap astride the key, a Ø4 hole through each end |
| PC-550 Lever boss | 1 | r 75, d 58..204, bore Ø54, key slot to r 36. Rear recess r 45.5 × 10. Mortise at the lever's angle: u 38 outwards, 50 wide, d 140..180. Two holes from the front at u 57, w ±14: Ø19 to d 128, Ø12 to d 140 |
| PC-551 Lever arm | 1 | Tenon u 38..75, 50 wide, d 140..180, two Ø12 threads at u 57, w ±14, from the front to d 178. Arm from r 75 to u 250, d 130..190, half width 50 − 0.064u (45 at the boss, 34 at the grip); back hollowed from u 92 to 234, leaving 16 mm borders and 24 mm of floor. Peg Ø34 at d 175, u 250..402, then Ø30 (thread) to 413 |
| PC-552 Grip sleeve | 1 | On the peg: Ø46, bore Ø34.4, u 250..402; flange Ø62 at u 250..258 |
| PC-553 Grip ring | 5 | Bore Ø46.4; Ø62 for 20 mm, then Ø55 for 8.8 mm. End to end from u 258 |
| PC-554 Grip collar | 1 | Ø70, u 402..415, closed end, Ø30 thread 11 deep |
| PC-555 Lock washer | 1 | r 25.2..44, d 194..197, a tongue 14 wide in to r 23 at the key slot; one tab 24 wide, 3 thick, bent up at u 38.2 to d 206 against the nut's flat, towards the lever |
| PC-556 Lever nut | 1 | Hex 76 across flats, d 197..220, one flat square to the lever, thread Ø50, rear edges chamfered 2 |

**Slot law:** with the lever t degrees short of shut, every bolt stands back `max(0, t − 12.5) × 0.5` mm. So in the disc, seen with the lever home, slot k's middle line runs through r = 95 − max(0, t − 12.5) × 0.5 at angle 22.5 + 45k − t, for t from 0 to 112.5.

**Groups,** exact values, both on every piece. Don't copy the CSV's: a range there stands for several groups (`PC-150 latch_1..8` is eight, `PC-150 latch_1` to `PC-150 latch_8`).

| Pieces | `merge_group` | `motion_group` | Moves |
| --- | --- | --- | --- |
| PC-522, 524, 525, `__00k`, k 1 to 8 at 22.5 + 45(k − 1)° | `PC-150 latch_k` | `latch_k` | 50 mm inwards along its angle |
| PC-523, `__00k`, the same k | `PC-150 latch_spring_k` | `latch_spring_k` | Origin at u 288; stretches from 56 to 106 long |
| PC-531 to 534, 550 to 556 | `PC-150 lever` | `lever` | Pivot the axis; from 0 as modelled to +112.5°, straight up |
| PC-520, 521, 530 | `PC-150 door` | `door` | – |

## Form

- **The lever is the showpiece: chunky and industrial.** Heavy and forged: generous fillets where the arm meets the boss, broken edges 4 to 8 mm, a deep girder hollow, five fat ribs on the grip, a big plain nut. Boss dark, arm and grip ochre, nut bright. Exactly as in `door.jpg`. No text, no visible screws in the lever, no lifting eye.
- Bolts bright, guides and tails dark, springs bright and really coiled.
- Round shapes 64 to 96 sides, small ones 24 to 32. **At most 35,000 triangles,** one of each part counted; a spring at most 1,500.

## Checks: one script; print PASS or the failing pair

1. Sizes above within 0.5 mm from the mesh; closed solids; counts as the table; of 1000 random points inside each mesh all lie inside its shape. In the script: `import sys; sys.path.insert(0, "design/torso/core"); import door_checks as D`, then `D.holds("PC-524", X, Y, Z)` with the point in this file's metres; it is true inside any piece of that number or within 0.5 mm of one. It gives the springs their tube-shaped room.
   The bare shapes, `D.S[part_id][3](u, w, d)`, are in millimetres in the piece's own frame: u, w and d as under Axes.
2. At t = 0 to 112.5 in 2.5° steps each roller stays in its slot, at least 0.2 mm clear, and no two pieces overlap; threads excepted. The bolt's shoulder is 0.2 mm off its guide at t = 112.5.
3. Lever tip within r 416.6, rearmost point d 220. Eight latches share six meshes. Export prints PASS.

**Evidence,** one montage a round, at most 1600 px, viewed once: latched from the rear right; straight from behind; lever up, bolts drawn; one latch close; all apart.
