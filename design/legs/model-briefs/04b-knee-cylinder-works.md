# Brief 4b: the knee cylinder's works

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

A robot's knee cylinder is finished and in the game. The player builds it by hand on a bench, piece by piece, so it now gains what a real one has inside: seals, wear rings, a check valve, port plugs and grease nipples. Eleven new part numbers, 15 pieces a cylinder; five finished pieces get the grooves and holes they sit in. Look once at `models/leg-3d03/output/knee-drive.jpg` (top middle and top right) for form and finish.

## Files, axes, objects

- **Work on** `models/leg-3d03/knee-drive.blend`, collections `cylinder_1` and `cylinder_2` only. `drive` and `hosts` stay exactly as they are. New rerunnable script `models/leg-3d03/src/cylinder_works.py`: it opens that file, removes what an earlier run of it made, builds, checks, saves.
- **How the finished pieces were made:** `models/leg-3d03/src/knee_build.py`. Read lines 17-107 (helpers `raw`, `loft`, `extr`, `box`, `cyl`, `turn`, `cut`, `join`, `skin`, `put`) and 153-200 (the cylinder's parts), nothing else. Don't import or run it: it rebuilds everything. Copy what you need, and rebuild the five changed pieces from their own lines plus the changes below.
- **Axes:** cylinder 1's local frame, as in that script's `R` and `origin`: x outward from the leg, a along the cylinder from the upper eye towards the rod eye, y across (y = down cross out, towards the leg's front). All sizes in millimetres.
- **Origins** stay on the upper eye for every piece, as now (the second nipple's too), with the same location and rotation as `LG-341__001`. Fasteners are untouched.
- **Objects:** one top-level object per piece, one shared mesh per part number. Cylinder 2 is cylinder 1 turned 180 deg about its axis, never mirrored: make it with the script's `spin`, lines 239-257. A changed mesh reaches `cylinder_2` too.
- **Extras** as `put` writes them; `part_name`, `finish`, `category` read from the part's row in `design/legs/leg-components-detailed.csv` (rows are in). `merge_group` `knee_cylinder_barrel` or `_rod` and `motion_group` `knee_barrel_1/_2` or `knee_rod_1/_2`: on the rod side LG-355, 356, 357 and the rod eye's nipple, all others barrel.

## New pieces

"y-" and "a-" give the way out. Instances: cylinder 1 first, then cylinder 2.

| Part | Per cylinder | Material | Shape | Comes off, sits on |
| --- | --- | --- | --- | --- |
| LG-355 Piston wear ring | 2 | K.Bronze | Band, bore 116, outside 123.6, at a 801.25..812.25 and 847.75..858.75; one slanted 3 mm gap, corners broken 1 | a-, LG-343 |
| LG-356 Position magnet ring | 1 | K.Frame | Band, bore 108, outside 122.6, a 816.25..826.25; one straight 3 mm gap, and 12 round K.Steel magnets, dia 6, flush in its outside | a-, LG-343 |
| LG-357 Piston seal | 1 | K.Rubber | Bore 106, outside 123.8, a 830.5..843.5; a V groove 4 deep in each end face, corners rounded 1.5 | a-, LG-343 |
| LG-358 Rod seal | 1 | K.Rubber | Bore 91, outside 107.4, a 876.5..889.5; a V groove 5 deep in the face towards the piston | a+, LG-343 |
| LG-359 Gland O-ring | 1 | K.Rubber | Round section 9, bore 123.6, outside 141.6, a 925.5..934.5 | a-, LG-342 |
| LG-360 Check-valve poppet | 1 | K.Chrome | On the axis x -139, a 290, along y: body dia 22, y -26..0, its lower end a 45 deg cone 7 long; spigot dia 12, y 0..6; two flat cross holes dia 6 in the body | y+, LG-349 |
| LG-361 Check-valve spring | 1 | K.Steel | Same axis, y 0..38: a real coil, wire 3.2, outside 20, six turns, ends flat | y+, LG-360 |
| LG-362 Check-valve plug | 1 | K.Steel | Same axis: thread dia 23.6, y 38..52; hexagon 27 across flats, y 52..60, corners chamfered, flats square to a | y+, LG-349 |
| LG-363 Valve port plug | 2 | K.Steel | At a 265 and 315, y 0: head dia 30, x -165..-160, hexagon socket 12 across flats, 4 deep; thread dia 20, x -160..-152 | x-, LG-349 |
| LG-364 Valve port seal | 2 | K.Rubber | At a 265 and 315, y 0: O-ring, section 4, outside 26, x -100.5..-96.5 | x-, LG-341 |
| LG-365 Grease nipple | 2 | K.Bronze | On each eye's rim, see below: thread dia 8, r 83..90; hexagon 14 across flats, r 90..95; stem dia 6 and ball end dia 8, to r 102 | outwards, its eye |

**Nipples** stand on a line from the eye's middle, x 0, at 45 deg between +y and the cylinder's free end: direction (y, a) = (0.7071, -0.7071) on the base eye, (0.7071, +0.7071) on the rod eye, whose middle is a 1779. r is the distance from the eye's middle.

## Changes to finished pieces

Nothing else on them changes: same outline, same holes, same origins.

| Part | Change |
| --- | --- |
| LG-343 Rod | Four grooves round the piston: a 801..812.5 down to dia 115.6; 816..826.5 to 107.6; 830..844 to 105.6; 847.5..859 to 115.6. Groove edges broken 0.5 |
| LG-342 Gland | Pocket for the rod seal at the piston end: dia 108, a 875.5..890. The wall round it stays 7.5 less the chamfer |
| LG-341 Barrel | Two port holes dia 12 at a 265 and 315, y 0, from the valve land into the bore, each with a counterbore dia 26.4, x -100..-96.5. Nipple pocket in the base eye's rim: dia 26, flat floor at r 90; hole dia 8.4 to r 82, then dia 4 into the bearing bore |
| LG-344 Rod eye | The same nipple pocket on its own rim |
| LG-349 Valve block | The two drawn port plugs go. Each port: recess dia 32 to x -160, hole dia 20.4 to x -151.5, then dia 12 right through to the foot's underside. Check-valve hole: dia 24, on x -139, a 290, from the +y face to y -26, flat floor, its mouth broken 1 |

## Form

- **Small precise machine parts,** each telling its job at arm's length: soft black lips, bright bronze bands, a chrome poppet with a clear cone, a spring that is a spring. Break machined edges 0.5-1; rubber edges are round.
- **The gaps in the split rings must show:** 3 mm open, right through.
- **Pockets and grooves are real:** clean floors and walls, no overlapping shells, no z-fighting.
- Rings 64 sides, O-ring section 12, spring wire 8 and 20 steps a turn, small round parts 24.
- `skin()` on every new or changed mesh, as copied. Materials come from the file; if `K.Bronze` is missing, append it from `models/kit/kit.blend`.
- **Triangles at most:** barrel 7,500; rod, gland, rod eye, valve block 3,500 each; spring 2,500; any other new piece 1,500.

## Checks (in your script, except 3; print PASS or the failing pair)

1. Every size above within 0.3 mm, measured from the mesh. Closed solids. Each cylinder has 49 objects; `drive` still 52.
2. Seated, nothing overlaps; faces that touch are fine. The new pieces and the changed ones stay inside the old outline, except LG-359, which stays inside dia 142: no point of LG-349 or LG-362 beyond y +-60 or x -165, no nipple beyond r 105.
3. The build order in reverse, straight ways out:
   `/opt/homebrew/bin/blender --background models/leg-3d03/knee-drive.blend --python models/tools/fit_check.py -- --parts cylinder_1 --travel 600 --sequence LG-354 LG-353 LG-352 LG-363 LG-362 LG-361 LG-360 LG-349 LG-364 LG-350 LG-365 LG-348 LG-347 LG-344 LG-341 LG-355 LG-356 LG-357 LG-359 LG-351 LG-342 LG-358`
   The barrel now comes off the rod: give `LG-341__001` the way out a- (its `cylinder_2` copy keeps the one it has) and the owner `LG-343__001`. The four rings on the piston are sprung or stretched over its lands: for these alone, a path that touches only LG-343 is right. Everything else must be clear, the O-ring too (it passes the bare piston with 0.3 to spare).
4. `cylinder_2`: every piece's mesh is `cylinder_1`'s, and turning cylinder 1 by 180 deg about its axis lands on it within 0.05 mm.
5. **Export:** first remap every `K.*.00n` material to its base `K.*`. Then, in one Blender call on the saved file, run `models/leg-3d03/src/export_cylinders.py` and after it
   `models/tools/blender_export.py -- --collection cylinder_1 --out models/leg-3d03/output/knee-cylinder.glb --parts design/legs/leg-components-detailed.csv --subset --where subassembly=knee-cylinder`. It must print PASS with 98 pieces.

## Evidence

One montage a round, at most 1600 px, viewed once, lit so dark metal reads: `models/leg-3d03/output/knee-cylinder-works.jpg`. Final five views: all 49 pieces pulled apart along their ways; the piston with its rings on, barrel off; the gland end cut lengthwise; the valve block with its valve, spring and plugs pulled out; the whole cylinder.

## Working rules

- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Chain a render and its check in one command. Trim output with `| tail -20`. Run shared scripts, unread; don't re-read your own.
- Rewrite `models/leg-3d03/work/cylinder-works/CHECKPOINT.md` each round, at most 15 lines: saved files, what passed with numbers, what is next. After round 1 save, then go straight on. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
