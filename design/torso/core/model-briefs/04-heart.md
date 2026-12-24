# Brief 4: the heart's case and ends

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model the outside of a robot's power cell and its two ends, as the player bolts them together: 18 part types, 27 pieces. It is a drum 0.36 across and 1.30 long: a dark front end with two copper contacts, an amber glass tube behind six flat bars and three hoops, a dark rear end with a hollow, amber glass at its bottom and an ochre grab bar.
Its inner works are another run (`heart-works`); leave their room as given. **Look:** `design/torso/core/images/heart.jpg`, view once, for metal, cage and glow only. Ignore its six ochre pins, lock ring and DOCKED view. `design/torso/core/heart-together.svg` shows this heart cut open; view once.

## Files, axes, objects

- **Kit:** `models/kit/kit.blend` (materials `K.*`); `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks. Copy `skin()` from `models/leg-3d03/src/knee_build.py`: sharp edges from 0.53 rad before weighted normals, no edge wear on long facets of round parts.
- **New:** `models/power-core/heart.blend`, script `models/power-core/src/heart.py`, output in `models/power-core/output/`, one collection `heart`.
- **Axes:** model in metres, Z up, X right, Y forward; origin on the core's axis. Every piece in its finished place. Sizes below are millimetres: r is the distance from the axis, "r 90..130, Y 235..245" a ring. Angles from behind (from -Y), anticlockwise from +X.
- **Objects:** one top-level object per piece, `<part_id>__001` and up, pieces of one number sharing one mesh, turned or moved into place. No children. Origin at the middle of the piece's length, on the heart's axis, or on its own centre line if it stands off the axis.
  Extras: `instance_id`, `part_id`; `part_name`, `finish` and `merge_group` read in code from its row in `design/torso/core/core-components.csv`; `motion_group` "heart"; `armor` and `provisional` false.
- **Not modelled:** screws and washers. Leave their holes, blind where a depth is given. Threads are plain cylinders at their outer size, no helix, no text.

## Parts

Six bar places: 30, 90, 150, 210, 270, 330 deg. "At the bars" means those six; "at 90s" means 90, 210, 330.

| Part | Qty | Material | Shape |
| --- | --- | --- | --- |
| PC-401 Rear drum | 1 | Frame | Outside r 180, Y -1055..-775. Inside, from the rear: r 150 to Y -950; ledge r 132, Y -950..-935, with a groove r 137..140, 6 deep, in its rear face; r 155 to -835; r 125 to -775. Front face: groove r 137..151, 20 deep. Three lugs at 90s: r 103..125, 16 deg wide, Y -800..-775, hole 12 dia x 17 deep at r 118. At the bars, slots open outwards: neck 24 wide, r 163.5..180, Y -792..-775, then 46 wide, r 159.5..180, Y -815.5..-792. Four holes along X, two a side, at Y -1035, Z +-22: 13 dia through, 26 dia from outside in to X +-162. Rear rim r 150..180 flat and plain |
| PC-416 Glass tube | 1 | CoreGlow | r 140..150, Y -790..+20 |
| PC-415 Glass seal | 3 | Rubber | Ring r 140..149 x 5 thick with a lip r 137..140 that runs on 6 further. At Y -795..-790, lip forward to -784; at +20..+25, turned over, lip back to +14; at -955..-950, lip forward to -944 |
| PC-419 Front head | 1 | Frame | Rim r 146..180, Y +5..+78. Web r 52..146, Y +30..+55, 5 thicker from r 131 out (from Y +25): the glass seal's whole width bears on it. Lip r 131..137, Y +15..+25, makes the glass's groove (r 137..151, open to the rear, flat floor at Y +25). Three bosses behind the web at 30, 150, 270 deg, r 80: 36 dia, back to Y +3, blind bore 26 dia, Y +3..+45. At the bars: pocket 46 wide, r 154.5..180, Y +5..+42, open outwards and to the rear; hole 13 dia at r 164 through its front wall, opened to 26 dia from Y +60 forward. In the web's front: at 90s, blind 12 dia x 14 at r 75 and blind 16 dia x 16 at r 110; at 30 deg, r 118, blind 28 dia x 20 with a 6 dia hole on through |
| PC-420 Tie bar | 6 | Frame | At the bars. Body r 164..180, 14 deg wide (44), Y -775..+5. Rear: neck 23 wide, Y -792..-775, then hook 44 wide, r 160..180, Y -815..-792. Front: block 44 wide, r 155..180, Y +5..+42, M12 hole (12 dia) at r 164, 30 deep from its front. Three notches across the outside, 8 deep, 24.2 long, at Y -540, -380, -220, each with two blind 8 dia holes, 9.6 deep, 11 either side of the middle |
| PC-421 Hoop | 3 | Frame | r 172..180, 24 wide, at Y -220, -380, -540. Split 2 mm wide at the middle of the bar at 30, 150 and 270 deg in that order; a 9 dia hole, 16 dia for the outer 0.5 and countersunk below that, 11 either side of the split |
| PC-427 Rear glass | 1 | CoreGlow | r 149.5, Y -973..-955 |
| PC-428 Rear glass ring | 1 | Chrome | r 138..150, Y -985..-973; four notches 15 wide x 6 deep in its rear face at 45 deg and so on |
| PC-429 Heart grab bar | 1 | Ochre | 26 x 26 along X at Y -1035, X +-132; at each end a foot 26 along Y, 70 high, from X 132 out to r 149, rounded to that radius. Two 12 dia holes in each foot along X, Z +-22, 15 deep from outside. Fillets of 10 where bar meets foot, edges rounded 4 |
| PC-422 Feed-through | 1 | Ivory | Shank r 50, Y +3..+55; flange r 90, Y +55..+70; neck r 50 to Y +195. Bore r 20 to Y +92, then r 42 to +195, with a groove r 45.2 at Y +180..+183. Under the flange a groove r 54..64, 4 deep. Three 13 dia holes at 90s, r 75 |
| PC-423 Feed-through seal | 1 | Rubber | r 54..64, Y +55..+59 |
| PC-424 Starter socket | 1 | Copper | Stem r 18, Y +5..+96; cup r 38, Y +96..+180, bore r 31 from +106; mouth rim r 41.5, Y +172..+180. Two bayonet slots in the bore, r 36.5: straight in at 90 and 270 deg, 18 deg wide, from the mouth to Y +158; from there 90 deg anticlockwise (from behind), Y +158..+170 |
| PC-425 Socket seal | 1 | Rubber | r 22..36, Y +92..+96 |
| PC-426 Socket spring ring | 1 | Chrome | r 37..45, Y +180..+183, a 12 deg gap, an eye 5 dia at each end |
| PC-432 Front sleeve | 1 | Frame | r 160..180, Y +78..+221; r 166..180 on to +245; web r 134..160, Y +78..+84; spigot r 134..145.8, Y +60..+78. Open inside r 134: the gas flask goes in through it |
| PC-433 Front face | 1 | Grey | r 165.5, Y +221..+245, bore r 31.5 with two keyways to r 36.5 at 90 and 270 deg, 18 deg wide. Front groove r 90..130, 10 deep. Three 26.4 dia holes at 90s, r 110 |
| PC-434 Ring contact | 1 | Copper | r 90..130, Y +235..+245; at 90s, r 110, 13 dia holes countersunk 90 deg to 24 dia at the front |
| PC-435 Starter cartridge | 1 | Grey, face Copper | r 30, Y +108..+245, its last 12 a copper button; two pins out to r 36, 8 long along Y at Y +160..+168, 14 deg wide, at 0 and 180 deg. Two finger holes 10 dia x 8 deep in the button at r 20, 90 and 270 deg |

## Form

- **Outside:** heavy, plain, turned metal, flush at r 180. Fine turning marks as surface only. Break outer edges 1.5; seams between drum, bars, hoops, head and sleeve show as thin dark lines. No bolt heads, ribs, panel lines or text beyond this table.
- **Cage:** bars and hoops the same gunmetal as the ends, their outer faces curved to r 180.
- **Glass** is one clean tube, ends ground flat. Both glass pieces use `K.CoreGlow`: base colour amber, viewport alpha 0.35, emission dim, so the game can show the works through them.
- **Copper** is satin, not mirror. **Ceramic** (`K.Ivory`) is smooth with 2 mm rounded edges.
- Make `K.Copper` in the kit's style if the kit lacks it: metallic 1, colour 0.72 0.42 0.26, roughness 0.38. The same for `K.CoreGlow`: colour 1.0 0.50 0.08, metallic 0, roughness 0.25, emission the same colour, strength 0.6.
- Large turned shapes 64 to 96 sides, small ones 24 to 32. **At most 25,000 triangles,** each part type counted once.

## Checks (one script; it prints PASS or the failing pair)

1. Every size above within 0.5 mm, from the mesh. Closed solids. Counts as the table: 27 pieces.
2. Nothing outside r 180.0 or Y -1055..+245. Nothing overlaps; faces that touch are fine.
3. Ways in, 10 mm steps: tube and head from the front (+Y, 300); bars straight outwards, 80; rear glass, ring and grab bar from the rear, 200; starter from the front with its pins at 90 and 270 deg, then turned 90 deg anticlockwise from behind.
4. All six bars are one mesh turned 60 deg; the three seals one mesh, the front one turned over.
5. Keep clear for the works: everything inside r 137 from Y -775 to +3; past that only the three boss bores, and r under 18 on to Y +5. Bosses and feed-through begin at Y +3, the socket's stem at Y +5.

## Working rules

- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Chain a render and its check in one command. Trim output with `| tail -20`. Run shared scripts, unread; don't re-read your own.
- Rewrite `models/power-core/work/heart/CHECKPOINT.md` each round, at most 15 lines: saved files, what passed with numbers, what is next. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
- **Export:** `/opt/homebrew/bin/blender --background models/power-core/heart.blend --python models/tools/blender_export.py -- --collection heart --out models/power-core/output/heart.glb --parts design/torso/core/core-components.csv --subset`; it must print PASS. It keeps plain values only: viewport colour, metallic, roughness, and for `K.CoreGlow` the Principled node's emission colour and strength.

## Evidence

One montage a round, at most 1600 px, viewed once, lit so dark metal reads. Final, five views: the finished heart from the front left; from the rear right, with hollow and grab bar; the front face straight on; cut lengthwise at 30 deg; all 27 pieces pulled apart along Y.
