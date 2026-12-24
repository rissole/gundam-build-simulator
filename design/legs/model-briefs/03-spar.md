# Brief 3: thigh spar, hip-cylinder lugs and neck collar

This brief is self-contained: open no other docs. Work from the repository
root. Size: M, about 60 steps, at most 2 render-compare-fix rounds.

Model the left thigh's spar with its hip ball, three lug carriers for the hip
cylinders, and the two-piece neck collar. The thigh plates, brackets and knee fork are
finished: never edit them.

## Files

- `models/leg-3d02/leg-3d02.blend`: append, never save it. Collections, keeping
  their names: `thigh_armour`, `knee`, `context`.
- In `context`, exclude the old versions `LG-120.spar-…`, `LG-240.…`, `LG-242.…` and
  `LG-244.…`, and the placeholders `LG-230.…`, `LG-250.…`, `LG-340.…`, `LG-345.…` and
  `LG-346.…`, which will move.
- Look: `design/legs/images/lg01-structure-v3.jpg` (view once), and the finish of
  the `knee` collection. They decide form; the tables decide size.
- Kit: `models/kit/kit.blend` (materials `K.*`). `finish(mesh)` in
  `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks.
- New: `models/leg-3d03/spar.blend`, collection `spar` with your 26 objects, all but
  LG-120-L__001 in a child collection `fittings`. Scripts: `models/leg-3d03/src/`.

## Parts

Leg-local metres: +X inner, +Y front, +Z up. Hole depths are from the
face.

| instance_id | part_name |
| --- | --- |
| LG-120-L__001 | Spar with integral hip neck and ball |
| LG-125__001 (+X), __002 (-X) | Neck collar half with stop tongue |
| H-24070__021…024 | M24x70 bolt (neck collar clamp) |
| W-24__077…080 | M24 washer (neck collar clamp) |
| LG-240-L__001 | Hip cylinder lug carrier outer front |
| LG-242-L__001 | Hip cylinder lug carrier inner front |
| LG-244-L__001 | Hip cylinder lug carrier inner rear |
| LG-H24100__005…010 | M24x100 lug carrier bolt |
| W-24__081…086 | M24 washer (lug carriers) |

Bolts run in part order (240, 242, 244), lower one first. One mesh per family,
copied from `knee`: `H-24070__001`, `LG-H24100__001`, `W-24__025`. Shank reach
below the washer seat: LG-H24100 96 mm, H-24070 66.

**Extras on every object:** `instance_id` (= name), `part_id`, `part_name`,
`finish` (bolts and washers steel, the rest gunmetal), `subassembly` `thigh-frame`,
`category` (bolts and washers hardware, LG-125 joint, the rest structure), `armor` false, `provisional`
(true for LG-125 and the bolts and washers, else false), `motion_group`
`thigh`, `merge_group` `thigh_frame`, `withdrawal`, `owner`. Fasteners also have
`seat` and `axis` (out of the hole); their `withdrawal` = `axis`. Owners:
LG-120-L → `LG-110-L__001`; carriers and collar halves → `LG-120-L__001`; each
fastener → the part it clamps. Withdrawal: LG-120-L +Z, LG-240-L -X, LG-242-L +X,
LG-244-L -Y, LG-125__001 +X, LG-125__002 -X.

## Form

The tables give boxes; don't deliver boxes. Make one stout beam, stepped by slopes.

- **Slopes, not ledges.** Side gussets, |Y| ≤ 0.090, run from |X| 0.330 at Z 5.960 to
  0.400 at Z 6.140. The lower box slopes in from |X| 0.300 at Z 7.180 to the waist at
  Z 7.250; the upper box slopes out from the waist over Z 7.640-7.720.
- **One raised front feature:** a spine, |X| ≤ 0.160, face Y 0.325, Z 6.180-7.140, open
  for the magnet at |X| ≤ 0.100, Z 6.480-6.700. A rib carries it up the waist:
  |X| ≤ 0.120, face Y 0.230, Z 7.170-7.600, ends sloped back into the boxes.
- At most two pockets a side, unequal, none cut by a land.
- Taper each land's root into the box; keep its face. Round bosses get 24 sides. Model 12
  Ø0.036 screw heads along the spine, part of the solid.
- **Carriers** read as one forged block each: foot, arm and fork flow together, corners
  cut at 45°. The arm fills Z 7.255-7.310. A 34 mm gusset climbs the foot's edge nearest
  the fork, from 0.065 out at Z 7.260 to nothing at Z 7.450.
- Shade smooth, with sharp edges marked or weighted normals, before `finish()`. Break
  large edges 8-10 mm, small ones 3-5.

## Spar LG-120-L

One closed solid, at most 32,000 triangles. Lands and ball `K.Steel`, rest `K.Frame`.

| Feature | Dimensions |
| --- | --- |
| Fork flange | 0.680 X × 0.600 Y, Z 5.9205-5.960, flat underside. Four Ø0.026 holes at (±0.250, ±0.200) |
| Foot of the spar | Z 5.960-6.140: \|X\| ≤ 0.210 where \|Y\| > 0.090: the fork bolts leave there |
| Lower box | Z 6.140-7.180, \|X\| ≤ 0.420, Y -0.360…+0.310. Front flat at Y +0.310 for \|X\| ≤ 0.090, Z 6.50-6.68, for a crane magnet |
| Waist | Z 7.180-7.640, \|X\| ≤ 0.235, Y -0.172…+0.170 |
| Upper box | Z 7.640-8.160, \|X\| ≤ 0.300, Y -0.300…+0.160 |
| Neck and ball | Neck plain Ø0.300 from Z 8.180, ball Ø0.900 at (0, 0, 9.200). Two key pockets at X ±0.150: 12 mm deep, 0.080 Y, Z 8.340-8.420 |
| Front bracket lands | Faces Y +0.3145, \|X\| 0.320-0.420, Z 6.19-7.03. Four holes each at X ±0.370, Z 6.233, 6.407, 6.813, 6.987 |
| Side bracket lands | Faces X ±0.4195, Y -0.265…-0.165, Z 6.73-6.99. Holes at Y -0.215, Z 6.771 and 6.945 |
| Rear bracket lands | Faces Y -0.4045, \|X\| 0.375-0.455, Z 6.625-6.885. Holes at X ±0.416, Z 6.668 and 6.842 |
| Carrier saddles | X ±0.235 with Y -0.095…+0.135, and Y -0.172 with X -0.150…+0.090; all Z 7.250-7.600. One shear key each, 20 mm proud, Z 7.395-7.455: Y -0.060…+0.100, or X -0.110…+0.050 on the rear saddle |
| Carrier holes | Ø0.0245 × 0.060. -X saddle: Y +0.035, Z 7.310 and 7.540. +X saddle: Y -0.045, same Z. Rear saddle: X +0.050, same Z |
| Service arm | Plate X -0.230…+0.070, Y 0.440-0.490, Z 8.100-8.420, front face the land; no part of the arm beyond X +0.085. Four holes at X -0.205 and +0.045, Z 8.125 and 8.395. A sloped bracket, 0.24 wide, Z 8.000-8.300, joins it to the upper box |
| Knee cylinder lands | Blank flat faces, no holes: X ±0.420, Y -0.300…-0.050, and Y -0.360, \|X\| 0.130-0.420; both Z 6.24-6.58 |
| M12 lands (Ø0.040 or larger) | Rear face Y -0.360: (±0.110, 6.790), (±0.110, 6.990), (±0.060, 6.180), (±0.060, 6.660), (±0.060, 7.120), (+0.170, 7.130), (+0.290, 7.130) in X, Z. Upper box, face X +0.300: Y -0.020 and +0.080, Z 7.900. Lower box, face X +0.420: Y +0.110 and +0.230, Z 7.050. Upper box front, face Y +0.160: X +0.150 and +0.210, Z 7.750 and 8.050 |

The bracket and service holes are Ø0.0245 × 0.050. M12 holes are Ø0.0125 × 0.030.

## Lug carriers

Each is a bolted foot 46 mm thick with a key slot, an arm, and an eye fork: two
Ø0.170 ears 50 mm thick, 94 mm apart, Ø0.062 bore along Y. At most 4,000
triangles each.

| Part | Eye centre | Foot on | Washer seats |
| --- | --- | --- | --- |
| LG-240-L | (-0.339, +0.339, 7.400) | -X saddle | X -0.281, axis -X |
| LG-242-L | (+0.464, +0.124, 7.400) | +X saddle | X +0.281, axis +X |
| LG-244-L | (-0.124, -0.464, 7.400) | Rear saddle | Y -0.218, axis -Y |

- Nothing between the ears above Z 7.310: the cylinder eye drops in from the top.
- Above Z 7.400 trim both ears to a radius about the pin axis: 0.042 for the inner
  23 mm of their thickness, opening to 0.052 over the next 10 mm, then 0.052. Below, keep
  the full Ø0.170. The cylinder leans into the rest as the hip moves.
- Keep the pin path clear, Ø0.160 along Y: from the ears of LG-240-L and
  LG-242-L forwards (+Y), and of LG-244-L backwards (-Y), 0.340 m. Ignore LG-260-A
  here: it goes on later.
- Keep Ø0.060 clear from every carrier bolt straight out along its axis.

## Collar LG-125

One shape used twice, the second turned 180° about Z, meeting at X = 0 with a
2 mm gap. Bore Ø0.300 with one key for the neck pocket.

- Clamp band Z 8.190-8.295, everything inside radius 0.215. At Y +0.186 a 30 mm
  lug with two Ø0.026 holes, washer seats X +0.031, axis +X. Cut the band flat at
  Y +0.162 from the seats outwards, to clear bolts and washers. At Y -0.186 a
  threaded lug with two Ø0.0245 × 0.045 holes. Both Z 8.217 and 8.269. Coordinates
  are for half 001.
- Sleeve Z 8.295-8.480, outside radius 0.160, with one stop tongue at +X out to
  radius 0.220, Z 8.440-8.480, 0.060 wide.
- At most 3,000 triangles.

## Hip cylinders

Only the carrier itself may come within 0.150 m of these lines:
(-0.339, 0.339, 7.400) to (-0.780, 0, 8.600); (0.464, 0.124, 7.400) to
(0.390, 0.6755, 8.600); (-0.124, -0.464, 7.400) to (0.390, -0.6755, 8.600).

## Checks

`B=/opt/homebrew/bin/blender`

1. Fittings seat and come off; must pass:
   `$B --background models/leg-3d03/spar.blend --python models/tools/fit_check.py -- --parts fittings --context LG-120-L__001 --json models/leg-3d03/output/spar-fit.json`
2. One short script of your own: with `thigh_armour` in place, the spar touches
   only the six brackets, at their lands (gap ≤ 0.6 mm, no overlap), and stays ≥ 20 mm from every plate;
   the 16 bracket bolts lie inside their holes; it meets the fork only at
   the flange; the four fork bolts lift 105 mm, then leave to ±Y with the brackets
   off; the hip-cylinder lines are clear.
3. Print every hole centre and land plane in the tables, measured from the mesh:
   within 0.5 mm. **Stopping point:** build the spar first; once it passes this, save
   and write CHECKPOINT.md.
4. Before export, remap every `K.*.00n` material to its base `K.*`. Export, which also
   audits, must print PASS:
   `$B --background models/leg-3d03/spar.blend --python models/tools/blender_export.py -- --collection spar --out models/leg-3d03/output/spar-left.glb --csv models/leg-3d03/output/spar-triangles.csv --parts design/legs/leg-components-detailed.csv --where subassembly=thigh-frame --subset`

## Evidence

One montage of at most 1600 px per round, viewed once, lit so dark metal reads. Final
six views: the sheet's angle; rear three-quarter; on the fork with six brackets; the same
with plates on, LG-200 off; collar; one carrier.

## Working rules

- Run Blender in the foreground: start the exec call with
  `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output.
- Keep `models/leg-3d03/work/CHECKPOINT.md`, at most 15 lines, rewritten each round:
  saved files, what passed with numbers, what is next. At 180k context, write it and
  finish the round.
- If two numbers conflict, keep the finished plates and fork fitting, change your
  part, and report it. The Form sizes give way first.
- End with at most 10 lines: files, checks, triangles, deviations.
