# Brief 2: thruster cradle, hangers, rings and heat shield

This brief is self-contained: open no other docs. Work from the repository
root. Size: M, about 60 steps, at most 2 render-compare-fix rounds.

Model the frame bolted to the back of the left shin. It carries two calf engines
and the rear shroud. The shin and calf plates are finished: never edit them.

## Files

- `models/leg-3d02/leg-3d02.blend`: append, never save it. Collections, keeping
  their names: `calf_armour`, `knee`, `calf_context`.
- In `calf_context`, exclude the old `LG-440.thruster-cradle.01 …` and
  `LG-100.structural-shin-beam.01 …`. The two `LG-450.…` engines are placeholders:
  compare only their body and flange (below) and ignore other overlaps.
- `models/leg-3d03/shin.blend`: append collection `shin` (shin and stays).
- Look: `design/legs/images/lg01-structure-v3.jpg` (view once), and the finish of the
  `knee` collection. They decide form; the tables decide size.
- Kit: `models/kit/kit.blend` (materials `K.*`, `Bolt M36`). `finish(mesh)` in
  `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks.
- New: `models/leg-3d03/cradle.blend`, collection `cradle` with your 62 objects, all but
  LG-440__001 in a child collection `fittings`. Scripts: `models/leg-3d03/src/`.

## Parts

Leg-local metres: +X inner, +Y front, +Z up. "±X" means one on each side. Hole
depths are from the face.

| instance_id | part_name |
| --- | --- |
| LG-440__001 | Thruster cradle |
| H-36140__002, 004, 006, 008 | M36x140 bolt (cradle to shin) |
| W-36, one under each of the four bolts | M36 washer (cradle to shin) |
| LG-441__001 (upper), __002 (lower) | Engine retaining ring |
| H-24070__009…020 | M24x70 bolt (engine retaining rings) |
| W-24__061…072 | M24 washer (engine retaining rings) |
| LG-442__001 | Thruster bay heat shield |
| H-12040__009…012 | M12x40 bolt (heat shield) |
| W-12__013…016 | M12 washer (heat shield) |
| LG-444__001 (-X), __002 (+X) | Shroud hanger rail |
| H-24090__029…032 | M24x90 bolt (shroud hangers) |
| W-24__073…076 | M24 washer (shroud hangers) |

One mesh per fastener family. Copy `H-24070__005` and `W-24__045` from
`calf_armour`, and `H-12040__001`, `W-12__001` and `H-24090__017` from `knee`.
From `thigh_armour`, append only `W-36__001` (6 mm). Make H-36140 from
the kit's `Bolt M36`: a collection of six meshes, joined into one mesh.
Shank reach below the washer seat: H-36140 134 mm, H-24090 86, H-24070 66,
H-12040 37.5.

**Extras on every object:** `instance_id` (= name), `part_id`, `part_name`,
`finish` (bolts and washers steel, the rest gunmetal), `subassembly` `thruster-cradle`, `category` (`structure`; fasteners
`hardware`), `armor` false, `provisional` true (LG-440 false), `motion_group`
`shin`, `merge_group` `calf_internal`, `withdrawal`, `owner`. Fasteners also
have `seat` and `axis` (out of the hole); their `withdrawal` = `axis`. Owners:
LG-440 → `LG-100-L__001`; rings, shield and rails → `LG-440__001`; each fastener
→ the part it clamps. `withdrawal` is (0, -1, 0), except the rings and their
bolts, which leave along w.

## Engine axis

`w` = (0, -0.978148, -0.207912): backwards and 12° down. Seat centres: upper
(0, -0.865296, 4.025538), lower (0, -0.865296, 2.875538). "w +0.050" is a
distance along w from the seat centre.

The engine body slides in along -w. It has Ø0.636 through the seat, and a
Ø0.704 flange from w +0.0515 to +0.0965 that rests on the seat face. The
retaining ring goes onto the engine before its nozzle does, so it need not pass
over the bell.

## Form

The tables give boxes; don't deliver boxes. Make one heavy forged frame, as on the sheet.

- **The two rings are the main feature.** Octagonal outside, 0.860 across flats. Four
  corner blocks each, at 45°, tie them into the columns: radius 0.400-0.535, tapering
  outwards, w -0.049 to +0.0495, two modelled Ø0.036 screw heads per block at radius 0.495.
- **Foot arms**, Z 2.70-3.06 and 3.85-4.10, front Y -0.360, meet the columns with their outer front corners cut at 45°, from |X| 0.472
  at Y -0.360 to |X| 0.572 at Y -0.460. Gussets, |X| 0.471-0.529, run 0.18 along the
  column's front face and 0.18 along the arm: above the lower arm, below the upper.
- **Roots grow out of the frame:** receiver bosses through a cone, Ø0.170 at the column to
  Ø0.120 at Y -0.975; hanger lands through slopes from Z ±0.100 to ±0.040.
- Cut the column ends' front edges at 45° by 0.045. At most one pocket per column side,
  clear of every land. No repeated slots.
- **Shield:** one raised pad, |X| ≤ 0.170, Z 3.365-3.515, to Y -0.966. **Rails:** a gusset
  under each finger, 0.060 down the bar, 0.040 along the finger.
- Shade smooth, with sharp edges marked or weighted normals, before `finish()`. Break
  large edges 8-10 mm, small ones 3-5. Round bosses get 24 sides.

## Cradle LG-440

One closed solid: two seat rings on side columns, cross-tied, reaching forward
to eight feet. Lands `K.Steel`, the rest `K.Frame`. At most 25,000 triangles.

| Feature | Dimensions |
| --- | --- |
| Seat rings, both | Bore Ø0.640, w -0.050 to +0.050. Outside at least Ø0.860; nothing beyond w +0.050 inside Ø0.890, so notch the columns there. Six Ø0.0245 × 0.045 holes in the rear face on a Ø0.770 circle, first at 30° from +X |
| Feet | Front faces Y -0.3505 (0.5 mm off the shin lands), seats Y -0.430. Ø0.038 holes at X ±0.240, Z 2.776, 2.976, 3.926, 4.126. Outline inside \|X\| 0.170-0.300, Z 2.70-3.06 and 3.85-4.21 |
| Wrench path | Keep Ø0.100 clear from each foot hole straight back along -Y, through the open seat rings |
| Side columns | \|X\| 0.410-0.572, Y -0.950…-0.720, Z 2.22-4.42. Keep the rear face flat at Y -0.950 for \|X\| 0.425-0.555, Z 3.46-3.60, open behind: crane magnets sit there |
| Cross tie | Z 3.35-3.55 between the columns, rear face Y -0.945: the shield land. Four Ø0.0125 × 0.030 holes at X ±0.240, Z 3.380 and 3.520 |
| Crown | Flat top at Z 4.460; the upper ring is cut flat there. Land \|X\| ≤ 0.150, Y -0.960…-0.800, four Ø0.0125 × 0.030 holes in the top at X ±0.100, Y -0.930 and -0.830 |
| Shroud receivers | Four Ø0.120 bosses, axis Y, rear face Y -1.1935, at (±0.552, 2.296) and (±0.552, 4.354) in X, Z. Ø0.037 hole from the rear face to Y -1.060; the shroud's screws reach Y -1.083 |
| Hanger lands | Faces Y -1.075, \|X\| 0.600-0.654, Z 2.86-2.94 and 3.36-3.44. One Ø0.0245 × 0.050 hole each at X ±0.627, Z 2.900 and 3.400 |
| Limits | \|X\| ≤ 0.572, or 0.655 behind Y -0.900. In front of Y -0.660, nothing above Z 4.100 except the two upper feet (the knee cylinders pass there). Nothing below Z 2.200 |

## Fittings

- **Retaining ring LG-441:** one shape, used twice, Ø0.640-0.860 outside the
  flange. Bolt flange w +0.050 to +0.080 outside Ø0.712, six Ø0.026 holes
  matching the seat; washer seats w +0.080. Inner lip w +0.0975 to +0.1125,
  Ø0.620-0.722, holds the engine flange with a 1 mm gap; the wall outside is no larger
  than Ø0.722, to clear the washers. At most 3,000 triangles.
- **Heat shield LG-442:** plate |X| ≤ 0.300, Z 3.340-3.540 (no higher: the upper
  ring passes over it), front face Y -0.945, 15 mm at the bolts, side edges
  folded back to Y -1.000. Four
  Ø0.014 holes; seats Y -0.960. At most 2,000 triangles.
- **Hanger rail LG-444:** one shape for both sides, symmetric about its own YZ
  plane, centred on X ±0.627 and 54 mm wide. Bar Y -1.121…-1.075, Z 2.48-3.86;
  Ø0.026 holes at Z 2.900 and 3.400, seats Y -1.121. Two fingers run back to
  Y -1.185, tops at Z 2.529 and 3.781, each 30 mm deep, `K.Steel`. The shroud's
  two hooks sit on the fingers (undersides Z 2.530 and 3.782) and stop against
  the bar (hook ends Y -1.122). Chamfer the finger tips 5 mm. At most 2,000
  triangles.

## Checks

`B=/opt/homebrew/bin/blender`

1. Fittings seat and come off; must pass:
   `$B --background models/leg-3d03/cradle.blend --python models/tools/fit_check.py -- --parts fittings --context LG-440__001 LG-100-L__001 --json models/leg-3d03/output/cradle-fit.json`
2. One short script of your own: the cradle with its fittings leaves along -Y
   for 1.2 m past `shin` and `knee`; with `calf_armour` in place they touch the
   shroud only at the four receiver faces (contact: gap ≤ 0.6 mm, no overlap), stay ≥ 8 mm from every other plate
   (bosses 2 mm, rails 0.5 mm), and the four shroud screws lie inside their holes;
   each engine's body and flange clear the cradle except at the
   seat face.
3. Print every hole centre and land plane in the tables, measured from the mesh:
   within 0.5 mm. **Stopping point:** build the cradle first; once it passes this, save
   and write CHECKPOINT.md.
4. Before export, remap every `K.*.00n` material to its base `K.*`. Export, which also
   audits, must print PASS:
   `$B --background models/leg-3d03/cradle.blend --python models/tools/blender_export.py -- --collection cradle --out models/leg-3d03/output/cradle-left.glb --csv models/leg-3d03/output/cradle-triangles.csv --parts design/legs/leg-components-detailed.csv --where subassembly=thruster-cradle --subset`

## Evidence

One montage of at most 1600 px per round, viewed once, lit so dark metal reads. Final
six views: the sheet's angle; rear three-quarter; fitted to the shin, rear; the same with
both engines and rings; shroud on, one side shell off; one hanger hook.

## Working rules

- Run Blender in the foreground: start the exec call with
  `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output.
- Keep `models/leg-3d03/work/CHECKPOINT.md`, at most 15 lines, rewritten each round:
  saved files, what passed with numbers, what is next. At 180k context, write it and
  finish the round.
- If two numbers conflict, keep the finished plates and shin fitting, change your part, and
  report it. The Form sizes give way first.
- End with at most 10 lines: files, checks, triangles, deviations.
