# Brief 01-door: the pressure door's plate, rim, hinges, windows, rubbers and snatch works

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model the still half of a round, hinged pressure door for a robot's power core, as the 21 kinds of piece the player builds it from. The latch and lever are another brief (`03-latch`).

## Files and rules

- **Look, view once:** `design/torso/core/images/door.jpg` (ignore its raised dock-bolt heads), `design/torso/core/door-apart.svg`, `design/torso/core/door-together.svg`. Pictures decide surface; this brief decides shape, size and count.
- **Shapes in code:** `design/torso/core/door_checks.py` has each piece as an exact test in the table `S`, and `pieces(t)` places all of them, lever t degrees short of shut. Import it as check 1 says; don't read it through.
- **Kit:** `models/kit/kit.blend` (materials `K.*`); `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks. Copy `skin()` from `models/leg-3d03/src/knee_build.py`: sharp edges from 0.53 rad before weighted normals, no edge wear on long facets of round parts.
- **Finish** (from the CSV): gunmetal `K.Frame`, dark steel `K.Grey`, bright steel `K.Chrome`, ochre `K.Ochre`, black rubber `K.Rubber`, dark amber glass `K.CoreGlow`. The kit lacks the last; make it in its style: colour 1.0 0.50 0.08, metallic 0, roughness 0.25, emission the same colour, strength 0.6.
- **Objects:** one top-level object per piece, `<part_id>__001` and up, in its finished place, origin on its pivot (or its middle), pieces of one number sharing one mesh. Child objects only for what the player never separates. Extras: `instance_id`, `part_id`, `part_name` and `finish` read in code from `design/torso/core/core-components.csv`, `merge_group` and `motion_group` from **Groups** below, `armor` and `provisional` false.
- **Not modelled:** plain screws, washers and dowels (PC-F, PC-H, PC-D, H-, W-). Leave their holes. Threads are plain cylinders at the outer size.
- **New files:** `models/power-core/01-door.blend`, script `models/power-core/src/01-door.py`, output `models/power-core/output/`.
- **Export:** `/opt/homebrew/bin/blender --background models/power-core/01-door.blend --python models/tools/blender_export.py -- --collection 01-door --out models/power-core/output/01-door.glb --parts design/torso/core/core-components.csv --subset`; it must print PASS.
- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`. Run shared scripts, unread. Rewrite `models/power-core/work/01-door/CHECKPOINT.md` each round, at most 15 lines. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.

## Axes

Metres in the file, Z up, X right, Y forward; origin on the core's axis. **Sizes below are millimetres.** r is the distance from the axis. **d is the depth behind the door's front face: Y = −1.06 − d/1000.** Angles from behind (from −Y), anticlockwise from +X. "u" runs outwards along a piece's angle, "w" across it.

## Parts

| Part | Count | Shape |
| --- | --- | --- |
| PC-501 Door plate | 1 | r 395, d 0..20. **Edge notch** at 0°: nothing beyond r 345 within Z ±80. **Front grooves** r 240..270 × 10 deep, r 153..180 × 8. **Hub ring** behind: r 36, d 20..32; bore r 31 from d 14 back. **Front pocket** 14 deep: the hull of a circle r 41 at the middle and circles r 10.5 at r 92, 67.5° and 247.5°. Dowel holes Ø12 there to d 19. Threads Ø8 × 8 at r 88, 7.5, 127.5, 187.5, 307.5°. **Window openings,** eight about 45k°: r 110..150, ±15° right through; r 106.5..150, ±18° from d 3 to 17; a front ring recess r 105..150, 3 deep. Threads Ø8 × 16, countersunk Ø16, at r 130, 22.5+45k°. **Rim:** dowel holes Ø12, d 7.5..20, at r 361, ±14.6° about every 45k°; Ø12 holes countersunk Ø24 × 7 from the front at r 372, on 45, 90, 135, 225, 270, 315° and at ±16.4° about 0 and 180°. **Behind,** at 22.5+45k°: seats 44 × 64, 2 deep, centred r 310, with threads Ø8 to d 8 at w ±25.3 |
| PC-502 Rim block | 6 | r 350..395, d 20..80, 45° wide less 20 mm at each end, measured square to the lines at 22.5+45k° (40 mm gaps). Front: dowel holes Ø12, to d 33, at r 361, ±14.6°; thread Ø12 to d 40 at r 372 in the middle. At 45, 90, 135, 225, 270, 315° |
| PC-503 Grab-bar block | 1 | As 502 at 0°, threads at ±16.4° instead of the middle, cut away beyond r 345 within Z ±80. A web joins the two ends: X 325..345, Z ±100, d 20..60; Ø12 holes along X at Z ±62, d 40 |
| PC-504 Hinge block | 1 | As 502 at 180°, threads at ±16.4°. Two pockets from behind: beyond X −366, Z ±45..±122, d 35..80. Between them (Z ±45) eased to r 388 behind d 40, and beyond them (Z ±115..±165) to r 393 all through. Ø12 holes along X at Z ±64.5 and ±102.5, d 57.5, spot-faced Ø26 to X −350 from inside |
| PC-505 Door grab bar | 1 | Ø28 at X 375, d 40, upright, each corner a Ø28 ball at Z ±62; two Ø28 feet along X to X 345 with Ø12 threads 18 deep |
| PC-506 M12 × 40 flush screw | 10 | Head Ø24 × 7 countersunk 90°, hex socket 8 across flats × 5 deep, shank Ø12, 40 long; flush at d 0 in the plate's rim holes |
| PC-507 Hinge barrel | 2 | Axis X −420, d 60, along Z. Ø50, Z 45..122; bore Ø16.5. Strap as long, d 35..80, in to X −366, two Ø12 threads 22 deep at 19 either side of its middle, d 57.5. Behind, two slots 9 wide, from 9.5 to 26.5 either side of the middle. One mesh; the other at Z −45..−122 |
| PC-508 Hinge pin | 4 | Ø16 × 32, ends chamfered 1.5; shows 8 mm beyond each barrel end; Ø8 threaded hole from behind to d 54, 24.5 from its outer end |
| PC-509 Hinge spring | 2 | Coil Ø15, wire 1.6, 9 turns, 29 long, between a barrel's pins |
| PC-510 Finger stud | 4 | Along the depth, from d 54 to 96, Ø8, from d 86 a Ø14 knurled knob. At 22 either side of the barrel's middle |
| PC-511 Window glass | 16 | Two steps, 3 mm each: r 107.5..149, ±17.5°, and r 110.2..149, ±14.9°. Front pane: small step at d 0..3, large d 3..6. The same mesh turned over: large d 14..17, small d 17..20 |
| PC-512 Window gasket | 8 | r 106.5..150, ±18°, d 3..17, hole r 112..146, ±13.5°; a 1 mm lip round both panes' large steps |
| PC-513 Window frame | 8 | d 0..3, r 105.2..150, ±22.3°, less r 110..150, ±15°: a U. At each end, at r 130 on the line ±22.5°, just under half of the shared screw's countersink: Ø16 at d 0, Ø10 at d 3 |
| PC-514 Outer seal | 1 | r 244..266, d −3..10, front edges rounded 4 |
| PC-515 Heart rubber | 1 | r 155..178, d −10..8, front edges rounded 5 |
| PC-540 Snatch crank | 1 | d 8..13.4: hull of r 21.5 and r 7.5 at r 26 both ways, on the line 16.5° and 196.5°. Hole: Ø36 with two flats 28 apart, square to that line. Pins Ø10 at r 26, d −0.5..8 |
| PC-541 Shaft end cap | 1 | Ø34, d 0..8, countersunk Ø24 × 7, hole Ø12 |
| PC-542 Strut rod | 2 | Eye Ø16, hole Ø10, d −0.5..7.9; rod Ø6 at d 4 to 54 from the eye's middle; collar Ø14 at 10..12, flat behind at d 7.9. On the crank's pins, pointing at the plate's dowel |
| PC-543 Strut tube | 2 | Eye Ø19, hole Ø12, same depth; tube Ø9.6, bore Ø6.4, to 54 from the eye's middle; collar Ø14 at 9.5..11.5. On the dowels at r 92, 67.5° and 247.5° |
| PC-544 Strut spring | 2 | Coil Ø15, wire 2.5, 14 turns, between the collars, at d 4: 54.8 long as modelled |
| PC-545 Front cover | 1 | r 104, d −8..0. Behind, 4 deep: the hull of r 41.5 and r 10.5 at r 92 on 67.5/247.5°, dowel holes Ø12 there 2 deeper. Four Ø8 holes countersunk Ø16 × 4 from the front at the plate's four threads |

**Groups,** exact values, both on every piece. Don't copy the CSV's: a range there stands for several groups (`PC-150 latch_1..8` is eight, `PC-150 latch_1` to `PC-150 latch_8`).

| Pieces | `merge_group` | `motion_group` | Moves |
| --- | --- | --- | --- |
| PC-508 and PC-510, `__00k`, k 1 to 4 from the top pin down | `PC-150 hinge_pin_k` | `hinge_pin_k` | 8 mm towards the barrel's middle |
| PC-540, PC-541 | `PC-150 lever` | `lever` | Pivot the axis |
| All others | `PC-150 door` | `door` | Pivot (−0.42, −1.12, 0) in metres, about Z, 0 to 100°, free edge to the rear |

## Form

- The back must look like `door.jpg` once the latch is on: heavy blocks, broken edges 3 to 5 mm on the rim's outside, 1 to 2 on the plate; turned rings on the front face. No text, no extra bolts.
- The front is plain: rubbers, cover, eight amber windows, flush heads.
- Round shapes 96 sides, small ones 24 to 32. **At most 45,000 triangles,** one of each part counted.

## Checks: one script; print PASS or the failing pair

1. Sizes above within 0.5 mm from the mesh; closed solids; counts as the table; of 1000 random points inside each mesh all lie inside its shape. In the script: `import sys; sys.path.insert(0, "design/torso/core"); import door_checks as D`, then `D.holds("PC-511", X, Y, Z)` with the point in this file's metres; true inside any piece of that number or within 0.5 mm of one. It knows both panes; the coils (509, 544) are tubes there.
   The bare shapes, `D.S[part_id][3](u, w, d)`, are in millimetres in the piece's own frame: u, w and d as under Axes; `glass()` alone takes a fourth, `back`, True for the rear pane.
2. No overlap between pieces, screw threads and rubber lips excepted.
3. Nothing beyond r 395 but the hinges, nothing in front of d 0 but the rubbers (to d −3 and −10) and, inside r 105, the cover to d −8. In its hollow the works stand proud too: 540, 542 and 543 to d −0.5, 544 to d −3.5.
4. The other hinge barrel and the turned panes are the same mesh. Export prints PASS.

**Evidence,** one montage a round, at most 1600 px, viewed once: back; front; hinge close; front with cover off; all apart.
