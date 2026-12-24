# Brief 8: the heart's works

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model the inner works of a robot's power cell, seen through its glass and handled piece by piece: 17 part types, 40 pieces. Think of the inside of a giant street-lamp bulb or radio valve: a frosted arc tube between two bright electrodes, held in a stack of rings on three copper posts with white ceramic spacers.
The case is another run (`heart`). `design/torso/core/heart-together.svg` shows it all cut open; view once. **Finish reference:** `design/torso/core/images/heart.jpg`, view once, for copper and dark metal only.

## Files, axes, objects

- **Kit:** `models/kit/kit.blend` (materials `K.*`); `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks. Copy `skin()` from `models/leg-3d03/src/knee_build.py`: sharp edges from 0.53 rad before weighted normals, no edge wear on long facets of round parts.
- **New:** `models/power-core/heart-works.blend`, script `models/power-core/src/heart-works.py`, output in `models/power-core/output/`, one collection `heart-works`.
- **Axes:** model in metres, Z up, X right, Y forward; origin on the core's axis. Every piece in its finished place. Sizes below are millimetres: r is the distance from the axis, "r 90..130, Y 235..245" a ring. Angles from behind (from -Y), anticlockwise from +X.
- **Objects:** one top-level object per piece, `<part_id>__001` and up, pieces of one number sharing one mesh, turned or moved into place. No children. Origin at the middle of the piece's length, on the heart's axis, or on its own centre line if it stands off the axis.
  Extras: `instance_id`, `part_id`; `part_name`, `finish` and `merge_group` read in code from its row in `design/torso/core/core-components.csv`; `motion_group` "heart"; `armor` and `provisional` false.
- **Not modelled:** screws and washers. Leave their holes, blind where a depth is given. Threads are plain cylinders at their outer size, no helix, no text.

## Parts

Posts stand at r 80 at 30, 150 and 270 deg. "At 90s" means 90, 210, 330 deg.

| Part | Qty | Material | Shape |
| --- | --- | --- | --- |
| PC-402 Carrier | 1 | Copper | Foot ring r 104..135, Y -775..-763, 13 dia holes at 90s, r 118. Hub r 30..100, Y -710..-690, 16 dia holes at the posts, three windows between them: r 42..94, 64 deg wide, at 90s. Three legs at the posts' angles join ring and hub: r 90..112, 18 deg wide, Y -763..-710 |
| PC-403 Rear electrode | 1 | Chrome | Shank r 30, Y -710..-690; flange r 60, Y -690..-676; body r 34 on to Y -600, its tip rounded 5. Pocket in the tip 26 dia, back to Y -645 |
| PC-404 Sodium capsule | 1 | Red | 26 dia, Y -645..-597, domed ends, one 2 deep groove round its middle |
| PC-405 Graphite ring | 2 | Grey | r 34..46, 4 thick, at Y -676..-672 and -70..-66 |
| PC-406 Post | 3 | Copper | 16 dia, Y -710..+40, ends chamfered 2 |
| PC-407 Spacer | 12 | Ivory | r 8.5..14 round each post, 140 long, starting at Y -690, -530, -370, -210; five shallow grooves round it, 1.5 deep, like an insulator |
| PC-408 Iron ring | 2 | Frame | r 48..130, 20 thick, at Y -540 and -220 (middles); 18 dia holes at the posts |
| PC-409 Getter ring | 1 | Chrome | r 45.5..100, 20 thick, middle at Y -380; 18 dia holes at the posts, windows r 56..92, 64 deg wide, at 90s |
| PC-410 Front plate | 1 | Ivory | r 48..100, Y -70..-50; 18 dia holes at the posts |
| PC-411 Post spring | 3 | Chrome | On each post, Y -50..-20: a real coil, wire 4 dia, r 9.5..14, five turns, ends flat |
| PC-412 Post nut | 3 | Chrome | Hexagon 24 across flats, Y -20..-6, bore 16 dia, corners chamfered |
| PC-413 Arc tube | 1 | CoreGlow | r 36..45, Y -672..-70, ends square |
| PC-414 Front electrode | 1 | Chrome | Body r 34, Y -140..-66, its rear tip rounded 5; flange r 46, Y -66..-52; stem r 11, Y -52..-10 |
| PC-417 Electrode spring | 1 | Copper | Round that stem, Y -52..+5: a real coil, wire 5 dia, r 12.5..18, six turns, ends flat |
| PC-418 Post sleeve | 3 | Copper | On each post's tip, r 8..13, Y +5..+35, six lengthwise slots 2 wide from its front end, 22 long |
| PC-430 Gas flask | 1 | Chrome | At r 118, 30 deg: neck 28 dia, Y +35..+55; 24 dia to +86; body 50 dia, Y +86..+180, front end domed 12, rear shoulder rounded 8; two flats 40 apart, 12 long, on the body's front end for a grip |
| PC-431 Contact pillar | 3 | Copper | At 90s, r 110: stud 16 dia, Y +39..+55; body 26 dia, Y +55..+235; 12 dia hole in the front, 17 deep; a 2 mm groove round it at Y +75 and +215 |

## Form

- **Instrument work, not plumbing:** crisp turned edges broken 1, polished electrodes, clean white ceramic, satin copper. No bolts, wires, labels or text beyond the table.
- **What must read through amber glass from 1.5 m:** white spacers against copper posts, two dark solid rings either side of one bright open ring, the frosted tube down the middle.
- **Parts must look different where their numbers differ:** iron ring solid and dark, getter ring open and bright, front plate white.
- **Arc tube** uses `K.CoreGlow`, frosted and opaque. The game raises it when the cell is lit.
- Make `K.Copper` in the kit's style if the kit lacks it: metallic 1, colour 0.72 0.42 0.26, roughness 0.38. The same for `K.CoreGlow`: colour 1.0 0.50 0.08, metallic 0, roughness 0.6 (frosted; the only `K.CoreGlow` in this file), emission the same colour, strength 0.6.
- Rings and tubes 64 sides, posts, spacers and nuts 16 to 24, spring wire 8. **At most 25,000 triangles,** each part type counted once.

## Checks (one script; it prints PASS or the failing pair)

1. Every size above within 0.5 mm, from the mesh. Closed solids. Counts as the table: 40 pieces.
2. The stack adds up along each post, face to face: hub -690, spacer -550, iron -530, spacer -390, getter -370, spacer -230, iron -210, spacer -70, plate -50, spring -20, nut -6.
3. Nothing overlaps; faces that touch are fine. The case's room: behind Y +3 all lies inside r 137; from Y +3 to +30 only posts and sleeves (inside 26 dia round each post's line) and the electrode spring's end (inside r 18).
4. Ways in from the front (+Y), 10 mm steps, each past the pieces before it in this order: carrier, rear electrode, capsule, graphite, posts, stack in the order of check 2, arc tube (700 long travel, 3 clear in the iron rings), graphite, front electrode, electrode spring, sleeves. Pillars and flask go in last, from the front too, once the case is on.
5. All pieces of one number are one mesh.

## Working rules

- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Chain a render and its check in one command. Trim output with `| tail -20`. Run shared scripts, unread; don't re-read your own.
- Rewrite `models/power-core/work/heart-works/CHECKPOINT.md` each round, at most 15 lines: saved files, what passed with numbers, what is next. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
- **Export:** `/opt/homebrew/bin/blender --background models/power-core/heart-works.blend --python models/tools/blender_export.py -- --collection heart-works --out models/power-core/output/heart-works.glb --parts design/torso/core/core-components.csv --subset`; it must print PASS. It keeps plain values only: viewport colour, metallic, roughness, and for `K.CoreGlow` the Principled node's emission colour and strength.

## Evidence

One montage a round, at most 1600 px, viewed once, lit so dark metal reads. Final, five views: the standing works from the front left; the same from the rear left; the middle close up, ring, spacers and arc tube; cut lengthwise at 30 deg; all 40 pieces pulled apart along Y.
