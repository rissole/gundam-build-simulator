# Brief 7: rear ring, front contact and lifting pad

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model a quarter of a heavy steel ring with its fittings, a block of four sprung copper contacts, and a crane pad for a robot's power core. Fifteen part types. Everything sits where it belongs in the finished core.

## Files

- **Look, view once:** `design/torso/core/images/door.jpg` (steel of the ring; ignore its raised bolt heads), `design/torso/core/shell-apart.svg` (pieces).
- **Kit:** `models/kit/kit.blend` (materials `K.*`). Finish each mesh with `skin(o)` from `models/kit/src/skin.py`, last and before pieces share it: shading, `Detail` UVs, `COLOR_0` wear masks. Add no wear of your own. Its `material(name)` makes what the kit lacks: `K.Copper`, `K.CoreGlass` (clear amber), `K.CoreGlow` (lit).
- **New:** `models/power-core/07-ring.blend`, `models/power-core/src/07-ring.py`, output in `models/power-core/output/`. Collection `07-ring`.

## Axes and objects

Metres, Z up, X right, Y forward; origin on the core's axis. Every piece in its finished place. Angles from behind (from −Y), anticlockwise from +X. r is the distance from the axis. "Radial" holes point at the axis.
One top-level object per piece, `<part_id>__001` and up, origin at its middle; pieces of one number share one mesh. Extras: `instance_id`; `part_id`, `part_name` and `finish` read in code from the CSV; `merge_group` exactly as in the table; `armor` and `provisional` false.
A piece that moves has its origin on its pivot, the merge group and the `motion_group` given; no other piece carries that key. Plain screws, washers and dowels are not modelled: leave their holes. Threads are plain cylinders at their outer size.
**Not here:** the contact's four M32 nuts (PC-214, Y +0.300..+0.312 on the holders) and four springs (PC-235, Ø14, Y +0.299..+0.324 inside them). Another run, `06b-nose-catches`, builds them in place; leave their room.

## Parts

| Part | Count, group | Shape |
| --- | --- | --- |
| PC-241 Ring quarter body | 4, PC-120_1..4; one mesh turned 0, 90, 180, 270° | The one centred on 0°, −45..+45°, Y −1.14..−1.03. Floor r 0.19..0.40, Y −1.06..−1.03. Wall r 0.40..0.47 back to Y −1.14; nothing beyond r 0.42 within 7° of each end. Floor laps, both out to r 0.42: at +45° its rear 17 mm runs on to 50°, at −45° its front 13 mm runs on to −50°; the matching halves are cut away to r 0.42, under the wall too |
| – its holes | | On ±45° at r 0.33: Ø17 in the rear lap, M16 in the front lap, counterbore Ø28 × 10 from the rear. On ±45° at r 0.29: dowel hole Ø12, Y −1.060..−1.033. At r 0.36, ±22°: Ø17, counterbore Ø28 × 13. Dock hole Ø17 at r 0.445, 0°: counterbore Ø30 × 20 from the rear, relief Ø28 × 26 from the front |
| – its pockets | | Two hinge pockets through the wall, 0.043..0.124 either side of the middle, floor Y −1.092; in their end walls bush seats Ø22 × 8 on the hinge line (X 0.42, Y −1.12, along Z). Two latch bores Ø46 at ±22.5°, axis Y −1.10, r 0.400..0.439, one side flat (14 wide) towards the front; each with a 16 mm slot to the rear face |
| PC-242 Latch sleeve | 8, their quarter's | Outside Ø46, inside Ø38, r 0.400..0.439, a flat to match its bore, a 16 mm slot along its rear side; inner end cut to the well's curve, mouth chamfered 1.5 |
| PC-243 Bolt keeper | 4, `PC-120.bolt_1..4`, motion `dock_bolt_1..4` | Ø26 × 4 round the dock bolt at Y −1.034..−1.030; hole Ø20 with six sprung teeth, 4 wide, in to Ø15.6. Moves with the bolt, 0..−0.020 m along Y |
| PC-H16-CAPTIVE dock bolt | 4, `PC-120.bolt_1..4`, motion `dock_bolt_1..4` | Ø16 × 110, head Ø24 × 16, hex socket 14 across flats × 9; under-head face Y −1.12. Moves with its keeper |
| PC-244 Hinge bush | 4, PC-120_3 | Outside Ø22, socket Ø16.5, 8 long, a 45° ramp cut from its mouth to the rear. In the quarter centred on 180° only: X −0.42, Y −1.12, Z ±0.035..0.043 and ±0.124..0.132 |
| PC-251 Contact plate | 1, PC-170 | Y +0.262..+0.290. Disc r 0.150; stem X ±0.090 down to Z −0.352; lug 0.060 wide at 45° to r 0.250. Four holes Ø32.4 at the axis and at r 0.110, 45, 165, 285°; round each, from behind, Ø42.4 × 6. Holes Ø13 at X ±0.05, Z −0.30 |
| PC-252 Contact foot | 1, PC-170 | Upright X ±0.080, Z −0.378..−0.250, Y +0.290..+0.314, M12 at X ±0.05, Z −0.30. Base r 0.378..0.390, 258..282°, Y +0.290..+0.400, Ø13 holes at X ±0.05, Y +0.356, each with a flat Ø26 seat at Z −0.37288. Boss Ø29.6 × 4.5 under it at 270°, Y +0.345. Two gussets in the corner, 10 thick at X ±0.070, 30 high, 30 along Y: no bigger, or they hide the screws |
| PC-253 Contact holder | 4, PC-170 | Flange Ø42, Y +0.262..+0.268; body Ø32 to +0.330. Bore Ø24.5 from behind to +0.324; ring groove Ø28.2, 2.4 wide, middle at +0.266 |
| PC-254 Contact pin | 4, `PC-170.pin`, motion `contact_pin` | Copper. Ø20 with a domed tip at Y +0.239; from +0.267 to +0.312 Ø24. Bore Ø15 from the front end back to +0.299. Moves 0..+0.006 m along Y |
| PC-255 Snap ring | 4, PC-170 | Ø28 × 2, inside Ø21, a gap at the top with two eyelets, 6 across, holes Ø2.5; Y +0.265..+0.267 |
| PC-256 Ring bar | 1, PC-170 | Copper, 10 thick. Y +0.290..+0.300: arc r 0.095..0.125 from −75 to 165°, widened to Ø44 round three holes Ø32.4; tail 0.044 wide at 45° out to r 0.260. There bent forward: r 0.250..0.260 to Y +0.424, M8 through at Y +0.355 and +0.415. Bend radius 6 |
| PC-257 Plug link | 1, PC-170 | Copper. Eye Ø70, hole Ø32.4, Y +0.290..+0.300 on the axis. Blade X ±0.004, Z +0.030..+0.078, forward to Y +0.485, lower edge and end chamfered |
| PC-258 Lead terminal | 1, PC-170 | Copper, at 45°, 0.044 wide. Block r 0.260..0.300, Y +0.366..+0.404, socket Ø26 × 22 deep from r 0.300 at Y +0.385, mouth chamfered 2. Ears r 0.260..0.272 out to Y +0.346 and +0.424, holes Ø9 at +0.355 and +0.415 |
| PC-281 Pad body | 2, PC-160_1 near, _2 far | r 0.420..0.455, 0.110 wide across 46.8° (and 133.2°), Y +0.05..+0.25; underside follows the drum, top flat but for its border. Seat for the face 6 deep. Two Ø13 holes 4.5° either side of its middle, Y +0.15, Ø20 counterbores down to r 0.442. In the seat two blind M8 × 14 at Y +0.09 and +0.21. Edges rounded 6 |
| PC-282 Pad face | 2, PC-160_1 near, _2 far | 0.080 × 0.160 × 6 plate, top flush with the body at r 0.455, two round notches Ø20 in its long edges over the bolts, 0.036 either side of its middle; two M8 countersinks Ø16.4, 90°, holes Ø9, at Y +0.09 and +0.21 |

## Form

The ring is heavy forged steel, turned faces finely brushed, edges broken 2 to 4 mm, no raised heads. The sleeves shine against it. The front contact is the jewel: thick copper with soft bends, clean black board, bright holders. No text.
**Finish:** `K.Frame` ring, foot, keeper, dock bolt, snap ring, pad face; `K.Chrome` sleeves, holders; `K.Bronze` hinge bushes; `K.Copper` pins, bars, terminal; `K.Rubber` contact plate; `K.Ochre` pad body.
Curves 96 sides on the ring, 32 or more on small parts. At most 30,000 triangles, each part type once.

## Checks (one script; print PASS or the failing pair)

1. Every size above within 0.5 mm, from the mesh. Closed solids. 2. No overlaps, threads excepted. 3. Four quarters close the ring; each slides 0.2 m outwards along its middle. 4. Behind Y +0.262 nothing of PC-170 lies inside r 0.19 but the four tips; pins pushed 6 mm touch nothing.
5. Ring bar and plug link come nowhere nearer each other than 10 mm. 6. The finished PC-170 lifts 0.8 m straight up past the ring. 7. No `merge_group` holds two `motion_group` values. 8. `/opt/homebrew/bin/blender --background models/power-core/07-ring.blend --python models/tools/blender_export.py -- --collection 07-ring --out models/power-core/output/07-ring.glb --parts design/torso/core/core-components.csv --subset` prints PASS.

## Evidence

One montage a round, at most 1600 px, viewed once. Final: a quarter from the rear and from the well; the whole ring from behind; the front contact from behind and from its front right; pad; all pulled apart.

## Working rules

- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`. Run shared scripts, unread.
- Rewrite `models/power-core/work/07-ring/CHECKPOINT.md` each round, at most 15 lines. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
