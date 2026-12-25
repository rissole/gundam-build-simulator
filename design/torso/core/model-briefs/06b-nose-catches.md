# Brief 6b: power core nose and lid catches

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model two small machines of a robot's power core: its nose (a disc with a keyed plug and a copper contact through it, and a slide-in cover) and one kind of sprung lid catch. Fourteen part types.

## Files

- **Look, view once:** `design/torso/core/shell-apart.svg` (nose, nose cover, catch), `design/torso/core/shell-together.svg` (both in place).
- **Kit:** `models/kit/kit.blend` (materials `K.*`). Finish each mesh with `skin(o)` from `models/kit/src/skin.py`, last and before pieces share it: shading, `Detail` UVs, `COLOR_0` wear masks. Add no wear of your own. Its `material(name)` makes what the kit lacks: `K.Copper`, `K.CoreGlass` (clear amber), `K.CoreGlow` (lit).
- **New:** `models/power-core/06b-nose-catches.blend`, `models/power-core/src/06b-nose-catches.py`, output in `models/power-core/output/`. Collection `06b-nose-catches`.

## Axes and objects

Metres, Z up, X right, Y forward; origin on the core's axis. Every piece in its finished place. Angles from behind (from −Y), anticlockwise from +X. r is the distance from the axis. "Radial" holes point at the axis.
One top-level object per piece, `<part_id>__001` and up, origin at its middle; pieces of one number share one mesh. Extras: `instance_id`; `part_id`, `part_name` and `finish` read in code from the CSV; `merge_group` exactly as in the table; `armor` and `provisional` false.
A piece that moves (here only PC-234) has its origin on its pivot, a merge group of its own and the `motion_group` given; no other piece carries that key. Plain screws, washers and dowels are not modelled: leave their holes. Threads are plain cylinders at their outer size. *Flush M12* is a Ø13 hole with a 90° countersink Ø24.4; *flush M8* Ø9 with Ø16.4.
**All five PC-214 and all twelve PC-235 are built here,** each in its place, one mesh a number; four of each stand alone, in the front contact another run models.

## Parts

| Part | Count, group | Shape |
| --- | --- | --- |
| PC-207 Nose disc | 1, PC-100 | r 0.30, Y +0.54..+0.57; notch in its top 0.400 wide, floor at Z 0.15. Lip behind it r 0.300..0.335, Y +0.528..+0.540, 226..314°, joined by a root from r 0.285, with flush M12 holes, sunk from behind, at r 0.318, 235, 258, 282 and 305°. Bore Ø112.4. Key slot X 0.08..0.11, Z ±0.0202, through; behind, a recess 6 deep for the key's head |
| PC-208 Nose plug | 1, PC-100 | Ø0.180, Y +0.57..+0.65, front edge chamfered 8 mm. Neck Ø0.112 back to Y +0.515. Keyway X 0.08..0.09, Z ±0.0201, full length of the Ø0.180. Bore Ø44.4; counterbores Ø60.4, 16 deep in its front, 6 deep in the neck's rear end |
| PC-209 Plug key | 1, PC-100 | X 0.08..0.11, Z ±0.020, Y +0.54..+0.65; head at its rear end, Y +0.540..+0.546, X 0.072..0.118, Z ±0.028 |
| PC-210 Plug ring nut | 1, PC-100 | r 0.056..0.125, Y +0.515..+0.540, eight round finger notches Ø28 in its rim, 8 mm deep; its bore is the thread, plain |
| PC-211 Plug bush | 2, PC-100 | Flange Ø60 × 16, sleeve Ø44, 0.062 overall, bore Ø32.4. In the flange's outer face a recess Ø44.4 × 10, so a floor 6 thick joins rim and sleeve. Front one's flange Y +0.634..+0.650, rear one's +0.505..+0.521 (its recess stays empty); sleeves towards each other |
| PC-212 Plug stud | 1, PC-100 | Ø32, Y +0.478..+0.650; front flange Ø44 × 10, flush with the plug's face, on the floor of the front bush's recess; edge broken 0.5. A flat on top at Z 0.013 behind Y +0.515 |
| PC-213 Plug fork | 1, PC-100 | Plate X ±0.030, Z −0.030..+0.080, Y +0.495..+0.505, hole Ø32.4 with a flat at Z 0.0132 for the stud. From it two jaws to Y +0.440, Z +0.030..+0.080, X ±(0.004..0.008), mouths flared at the top |
| PC-214 M32 thin nut | 5: 1 PC-100, 4 PC-170 | 42 across flats, 12 thick, bore Ø32, corners chamfered. The plug's: Y +0.483..+0.495 on the axis. The contact's: Y +0.300..+0.312, on the axis and at r 0.110, 45, 165 and 285° |
| PC-271 Cover plate | 1, PC-115 | X ±0.199, Y +0.54..+0.57, from Z 0.150 up to r 0.299. Groove in its bottom edge 14 wide × 6 deep, X ±0.18. In its top edge at 70 and 110° recesses Ø22.4 × 8 with Ø12 × 10 holes, along the radius. Behind, a finger hollow 0.10 × 0.03 × 12 deep |
| PC-272 Cover gasket | 1, PC-115 | X ±0.180, 14 wide less 0.4, 8 high, two rounded lips. In the groove, 2 mm proud before it is pressed |
| PC-228 Catch keeper | 8: 4 PC-110_1, 4 PC-110_2 | Plate r 0.390..0.398, 40.5..46.4°, 0.060 along Y. At its upper edge a lip leaning in: a level underside at Z 0.2707, inner edge X 0.268, top corner (0.2680, 0.2757) with its top sloping up at 45°. Two flush M8 at 42.5°, 0.020 either side, countersunk in the inner face (r 0.390). At Y +0.37, −0.03, −0.43, −0.83, and mirrored in X |
| PC-233 Catch body | 8, PC-112 | On the lid's inside, 50..60°, same four Y, both sides. Two cheeks 6.25 thick, 12.5 apart, r 0.366..0.390, cross hole Ø12 through both at (0.2252, 0.3030). Flanges r 0.384..0.390, 0.020 to each side along Y, Ø9 holes at 57.5°, 0.0225 either side. Hole Ø15 in the floor over the spring at 56.7° |
| PC-234 Catch hook | 8: near (+X) `PC-112.hook_1`, motion `catch_1`; far `PC-112.hook_2`, `catch_2` | 12 thick along Y. Eye Ø22, bore Ø12.4; arm to the nose, whose outline (X, Z) is (0.2670, 0.2790) (0.2670, 0.2702) (0.2720, 0.2702) (0.2720, 0.2675) (0.2670, 0.2627) (0.2590, 0.2627) (0.2590, 0.2790). Tail past the eye to 58.5°, flat where the spring presses at r 0.384. Nowhere inside r 0.365. Pivot (0.2252, Y, 0.3030), about Y |
| PC-235 Small spring | 12: 8 PC-112, 4 PC-170 | Real wire Ø2, outside Ø14, 25 long, six turns, ends flat. In the lid along the radius at 56.7° and 123.3°, r 0.384..0.409, at the catches' four Y. In the contact along Y, +0.299..+0.324, on the nuts' four axes |

## Form

The plug is the one part with presence: a heavy turned boss, chamfer and key crisp. Everything else is small, exact machine work: chamfers 1 mm, no text. The catch must read as a latch at arm's length: eye, arm, nose, spring behind.
**Finish:** `K.Ivory` disc and cover; `K.Frame` plug, key, catch body, ring nut; `K.Rubber` bushes, gasket; `K.Copper` stud, fork; `K.Chrome` thin nut, keeper, hook, spring. Curves 64 sides or more. At most 25,000 triangles, each part type once.

## Checks (one script; print PASS or the failing pair)

1. Every size above within 0.5 mm, from the mesh. Closed solids. 2. No overlaps, rubber and threads excepted. 3. A catch raised 1 to 60 mm straight up with its hook turned 8° inwards passes the keeper; home and unturned, the nose lies 4 mm under the lip with 0.5 mm to spare.
4. A blade 8 thick at X 0, Z +0.030..+0.078, Y to +0.485 drops into the fork from above. 5. The cover slides straight down its notch. 6. No `merge_group` holds two `motion_group` values. 7. `/opt/homebrew/bin/blender --background models/power-core/06b-nose-catches.blend --python models/tools/blender_export.py -- --collection 06b-nose-catches --out models/power-core/output/06b-nose-catches.glb --parts design/torso/core/core-components.csv --subset` prints PASS.

## Evidence

One montage a round, at most 1600 px, viewed once. Final: the nose from its front; from behind with fork and ring nut; the plug pulled apart; one catch open and shut on its keeper; the catch pulled apart.

## Working rules

- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`. Run shared scripts, unread.
- Rewrite `models/power-core/work/06b-nose-catches/CHECKPOINT.md` each round, at most 15 lines. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
