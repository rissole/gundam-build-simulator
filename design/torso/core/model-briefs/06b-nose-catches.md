# Brief 6b: power core nose and lid catches

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model two small machines of a robot's power core: its nose (a disc with a keyed plug and a copper contact through it, and a slide-in cover) and one kind of sprung lid catch. Fourteen part types.

## Files

- **Look, view once:** `design/torso/core/shell-apart.svg` (nose, nose cover, catch), `design/torso/core/shell-together.svg` (both in place).
- **Kit:** `models/kit/kit.blend` (materials `K.*`); `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks. Copy `skin()` from `models/leg-3d03/src/knee_build.py`: sharp edges from 0.53 rad before weighted normals, no edge wear on long facets of round parts.
- **New:** `models/power-core/06b-nose-catches.blend`, `models/power-core/src/06b-nose-catches.py`, output in `models/power-core/output/`. Collection `06b-nose-catches`.

## Axes and objects

Metres, Z up, X right, Y forward; origin on the core's axis. Every piece in its finished place. Angles from behind (from −Y), anticlockwise from +X. r is the distance from the axis. "Radial" holes point at the axis.
One top-level object per piece, `<part_id>__001` and up, origin at its middle; pieces of one number share one mesh. Extras: `instance_id`; `part_id`, `part_name` and `finish` read in code from the CSV; `merge_group` = the sub-assembly named below; `armor` and `provisional` false.
A piece that moves has its origin on its pivot and `motion_group` from the CSV. Plain screws, washers and dowels are not modelled: leave their holes. Threads are plain cylinders at their outer size.

## Parts

| Part | Count, group | Shape |
| --- | --- | --- |
| PC-207 Nose disc | 1, PC-100 | r 0.30, Y +0.54..+0.57; notch in its top 0.400 wide, floor at Z 0.15. Lip behind it r 0.300..0.335, Y +0.528..+0.540, 226..314°, joined by a root from r 0.285, with flush M12 holes at r 0.318, 235, 258, 282 and 305°. Bore Ø112.4. Key slot X 0.08..0.11, Z ±0.0202, through; behind, a recess 6 deep for the key's head |
| PC-208 Nose plug | 1, PC-100 | Ø0.180, Y +0.57..+0.65, front edge chamfered 8 mm. Neck Ø0.112 back to Y +0.515. Keyway X 0.08..0.09, Z ±0.0201, full length of the Ø0.180. Bore Ø44.4; in its front a counterbore Ø60.4 × 10 |
| PC-209 Plug key | 1, PC-100 | X 0.08..0.11, Z ±0.020, Y +0.54..+0.65; head at its rear end, Y +0.540..+0.546, X 0.072..0.118, Z ±0.028 |
| PC-210 Plug ring nut | 1, PC-100 | r 0.056..0.125, Y +0.515..+0.540, eight round finger notches in its rim, 8 mm deep |
| PC-211 Plug bush | 2, PC-100 | Flange Ø60 × 10, sleeve Ø44 to 0.062 overall, bore Ø32.4. Front one's flange Y +0.64..+0.65, rear one's +0.505..+0.515; sleeves towards each other |
| PC-212 Plug stud | 1, PC-100 | Ø32, Y +0.478..+0.650; front flange Ø44 × 10, flush with the plug, let into the front bush's flange. A flat on top at Z 0.013 behind Y +0.515 |
| PC-213 Plug fork | 1, PC-100 | Plate X ±0.030, Z −0.030..+0.080, Y +0.495..+0.505, D-shaped hole for the stud. From it two jaws to Y +0.440, Z +0.030..+0.080, X ±(0.004..0.008), mouths flared at the top |
| PC-214 M32 thin nut | 5: 1 PC-100, 4 PC-170 | 42 across flats, 12 thick, chamfered. Here only the plug's: Y +0.483..+0.495. The other four belong to the next run: model no copies |
| PC-271 Cover plate | 1, PC-115 | X ±0.199, Y +0.54..+0.57, from Z 0.150 up to r 0.299. Groove in its bottom edge 14 wide × 6 deep, X ±0.18. In its top edge at 70 and 110° recesses Ø22.4 × 8 with Ø12 × 10 holes, along the radius. Behind, a finger hollow 0.10 × 0.03 × 12 deep |
| PC-272 Cover gasket | 1, PC-115 | X ±0.180, 14 wide less 0.4, 8 high, two rounded lips. In the groove, 2 mm proud before it is pressed |
| PC-228 Catch keeper | 8, PC-110 | Plate r 0.390..0.398, 40.5..46.4°, 0.060 along Y. At its upper edge a lip leaning in: a level underside at Z 0.2707, inner edge X 0.268, top corner (0.2680, 0.2757) with its top sloping up at 45°. Two M8 countersinks at 42.5°, 0.020 either side. At Y +0.37, −0.03, −0.43, −0.83, and mirrored in X |
| PC-233 Catch body | 8, PC-112 | On the lid's inside, 50..60°, same four Y, both sides. Two cheeks 6.25 thick, 12.5 apart, r 0.366..0.390, cross hole Ø12 through both at (0.2252, 0.3030). Flanges r 0.384..0.390, 0.020 to each side along Y, M8 holes at 57.5°, 0.0225 either side. Open floor over the spring at 56.7° |
| PC-234 Catch hook | 8, PC-112 | 12 thick along Y. Eye Ø22 round the pin; arm to the nose, whose outline (X, Z) is (0.2670, 0.2790) (0.2670, 0.2702) (0.2720, 0.2702) (0.2720, 0.2675) (0.2670, 0.2627) (0.2590, 0.2627) (0.2590, 0.2790). Tail past the eye to 58.5°, flat where the spring presses at r 0.384. Nowhere inside r 0.365. Pivot (0.2252, Y, 0.3030), about Y |
| PC-235 Small spring | 12: 8 PC-112, 4 PC-170 | Real wire Ø2, outside Ø14, six turns, ends flat. In the lid along the radius at 56.7°, r 0.384..0.402. The other four belong to the next run |

## Form

The plug is the one part with presence: a heavy turned boss, chamfer and key crisp. Everything else is small, exact machine work: chamfers 1 mm, no text. The catch must read as a latch at arm's length: eye, arm, nose, spring behind.
**Finish:** `K.Ivory` disc and cover; `K.Frame` plug, key, catch body; `K.Grey` ring nut; `K.Rubber` bushes, gasket; `K.Copper` stud, fork (if the kit lacks it, make it: metallic 1, colour 0.72 0.42 0.26, roughness 0.38); `K.Chrome` thin nut, keeper, hook, spring. Curves 64 sides or more. At most 25,000 triangles, each part type once.

## Checks (one script; print PASS or the failing pair)

1. Every size above within 0.5 mm, from the mesh. Closed solids. 2. No overlaps, rubber and threads excepted. 3. A catch raised 1 to 60 mm straight up with its hook turned 8° inwards passes the keeper; home and unturned, the nose lies 4 mm under the lip with 0.5 mm to spare.
4. A blade 8 thick at X 0, Z +0.030..+0.078, Y to +0.485 drops into the fork from above. 5. The cover slides straight down its notch. 6. `/opt/homebrew/bin/blender --background models/power-core/06b-nose-catches.blend --python models/tools/blender_export.py -- --collection 06b-nose-catches --out models/power-core/output/06b-nose-catches.glb --parts design/torso/core/core-components.csv --subset` prints PASS.

## Evidence

One montage a round, at most 1600 px, viewed once. Final: the nose from its front; from behind with fork and ring nut; the plug pulled apart; one catch open and shut on its keeper; the catch pulled apart.

## Working rules

- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`. Run shared scripts, unread.
- Rewrite `models/power-core/work/06b-nose-catches/CHECKPOINT.md` each round, at most 15 lines. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
