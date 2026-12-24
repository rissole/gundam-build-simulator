# Brief 4: knee cylinders, brackets and eye pins

Open no other docs. Work from the repository root. Size: M, about 60 steps, at most 2
render-compare-fix rounds.

Model the two hydraulic cylinders behind the left knee, piece by piece, with their
brackets and pins. Cradle, shin and spar are finished: only drill the holes below.

## Files

- Append, never save, from `models/leg-3d03/`: `shin.blend` at a66cde5 (collections `shin`,
  `stays`), `spar.blend` at 2f222c7 (`spar`), `cradle.blend` at d93ca2c (`cradle`); if one is
  missing, stop and say so. Also `models/leg-3d02/leg-3d02.blend` (`knee`, `calf_armour`,
  `thigh_armour`). Leave out the old `context` collections.
- Look: `design/legs/images/lg01-structure-v3.jpg` (view once) and the `knee`
  collection's finish. They decide form; the tables decide size and place: the sheet's
  cylinders lean outwards, these stand straight, side to side.
- Kit: `models/kit/kit.blend` (materials `K.*`). `finish(mesh)` in
  `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks.
- New: `models/leg-3d03/knee-drive.blend`. Collections: `drive` (brackets, pins, keepers,
  their bolts: 52 objects), `cylinder_1` (-X, 34), `cylinder_2` (+X, 34), `hosts`
  (`LG-100-L__001` and `LG-120-L__001`, moved there and drilled by your rerunnable
  `src/drill_knee_holes.py`, which later runs on `shin.blend` and `spar.blend`; never
  exported). Scripts: `models/leg-3d03/src/`.

## Parts

Leg-local metres: +X inner, +Y front, +Z up. All mirrors in X.

| instance_id | Part |
| --- | --- |
| LG-345-A__001 (-X), LG-345-B__001 (+X) | Upper bracket, outer / inner |
| LG-346-A__001 (-X), LG-346-B__001 (+X) | Lower bracket, outer / inner |
| H-24070__025…032, W-24__087…094 | M24x70 bolt, M24 washer (upper knee cylinder brackets) |
| H-24070__033…040, W-24__095…102 | the same (lower knee cylinder brackets) |
| LG-P95280__001…004 | Eye pin 95x280 |
| LG-K95__001…004 | Eye-pin keeper |
| H-12030__003…006, W-12__017…020 | M12x30 bolt, M12 washer (knee eye-pin keepers) |
| LG-341…344, 349…354, __001 and __002 each | Barrel, gland nut, rod, rod eye; valve block, lock collar, wiper, sensor, index rail, index pin |
| LG-347__001…004, LG-348__001…004 | Spherical eye bearing; its retaining ring |
| H-12030, W-12 per cylinder | as above: 2 (rod-eye lock collars), 2 (position sensors) |
| H-12040, W-12 per cylinder | M12x40 bolt, M12 washer: 4 (knee cylinder valve blocks), 2 (neutral index rails) |

Cylinder fasteners start at H-12030__007, H-12040__013, W-12__021. One shared mesh per
part number: cylinder 2 is cylinder 1 turned 180° about its axis, never mirrored. Copy
`H-24070__001`, `W-24__025`, `H-12040__001`, `W-12__001` from `knee` and `H-12030__001`
from `calf_armour`. Shank reach below the washer seat: H-24070 66 mm, H-12040 37.5,
H-12030 27.5.

**Extras on every object:** `instance_id` (= name), `part_id`; `part_name`, `finish`,
`category` and `subassembly`, which your script reads from the part's row in
`design/legs/leg-components-detailed.csv`; `armor` false, `provisional` true,
`motion_group` (upper drive `thigh`, lower `shin`; barrel pieces `knee_barrel_1`/`_2`, rod
pieces `knee_rod_1`/`_2`), `merge_group` (`thigh_frame`, `shin_frame`,
`knee_cylinder_barrel`, `knee_cylinder_rod`), `withdrawal`, `owner` (the part it sits on).
Rod pieces: LG-343, 344, 350, 353, 354, the lower bearing and ring, and their bolts.
Fasteners also have `seat` and `axis` (out of the hole, = `withdrawal`).

## Cylinder, at neutral length

Upper eye (±0.460, -0.560, 6.550), lower eye (±0.460, -0.380, 4.780). `a` is the distance
from the upper eye along "down", (0, 0.101173, -0.994869); the lower eye is at a 1.779. `out`
is away from the leg's centre plane, `in` towards it. Front and rear are symmetric.

| Part | Dimensions | Comes off |
| --- | --- | --- |
| LG-341 barrel | Eye Ø0.210, 0.100 wide, bore Ø0.150 with an inner stop Ø0.132 at the in end. Neck a 0.05-0.18, 0.100 wide. Tube Ø0.160, a 0.17-0.925, bore Ø0.124 from a 0.190. Valve land in 0.100, a 0.19-0.39, ±0.060. Sensor lands in 0.084. Pin lug out 0.115, a 0.80-0.88, hole Ø0.021 | -Y |
| LG-342 gland | Spigot Ø0.123, a 0.8755-0.935; hex or 8-flat head Ø0.176 to a 0.985; bore Ø0.091; wiper pocket Ø0.110 from a 0.970 | down |
| LG-351 wiper | Ø0.109, bore Ø0.091, a 0.9705-0.985 | down |
| LG-343 rod | Piston Ø0.123, a 0.795-0.865; chrome rod Ø0.090 to a 1.629; threaded end Ø0.070 to a 1.680 | down |
| LG-344 rod eye | Eye as the barrel's, at a 1.779; neck 0.100 wide from a 1.64; collar face Ø0.170 at a 1.6295 with two Ø0.0125 holes 0.066 to front and rear; Ø0.071 socket | down |
| LG-347 bearing, each eye | Outer Ø0.149, 0.070 wide; ball 0.099 wide; bore Ø0.096 | out |
| LG-348 ring | Ø0.149, bore Ø0.132, out 0.0355-0.040 | out |
| LG-350 lock collar | Saddle Ø0.170, a 1.617-1.629, slotted 0.093 on the in side; two Ø0.014 holes, bolts up into LG-344. Arm out 0.093-0.115, a 1.535-1.629, clear of the gland when the rod is in; two Ø0.0125 holes through it at a 1.555, 1.595 | out |
| LG-349 valve block | Foot in 0.1005-0.1195, body to in 0.165, a 0.20-0.38; four Ø0.014 holes at a 0.215, 0.365, ±0.045 | in |
| LG-352 sensor | in 0.0845-0.120, a 0.44-0.87, 0.040 wide; bolts at a 0.455, 0.855, seat in 0.0985 | in |
| LG-353 index rail | out 0.1155-0.1295, a 0.805-1.620, 0.060 wide; Ø0.021 hole at a 0.840; bolts at a 1.555, 1.595, seat out 0.1295 | out |
| LG-354 index pin | Ø0.020 at a 0.840, out 0.0865-0.135; knurled Ø0.036 head to 0.150 | out |

## Brackets, pins and keepers

Each bracket is a fork, open to the rear and at both ends: the eye lies on a rest until it
is pinned. `x` is |X|. Keep Ø0.060 clear straight out from every bracket bolt.

| Feature | Dimensions |
| --- | --- |
| Ears, all | x 0.345-0.405 and 0.515-0.580, radius 0.105 round the eye. Pin bore Ø0.096; keeper-side recess Ø0.131 from x 0.572. Keeper hole Ø0.0125 × 0.022 in the outer ear, 0.055 forward and 0.055 beyond the eye in Z (up on the upper bracket, down on the lower) |
| Rests | Between the ears, 0.5 mm in front of the eye. Upper: face Y -0.4545, Z 6.43-6.575. Lower: face Y -0.2745, Z 4.50-4.74, back to Y -0.105 |
| LG-345 plate | x 0.145-0.4045, Y -0.405…-0.3605, Z 6.245-6.575, 0.5 mm off the spar's rear land. Four Ø0.026 holes at x 0.185, 0.285, Z 6.285, 6.515; seats Y -0.405; off along -Y |
| LG-345 ears | Run from the eye to the plate, joining it at Z 6.40-6.575, under the barrel's swing. The outer ear's root runs forward to Y -0.20 beside the spar, x ≥ 0.434 all the way: the spar flares there |
| LG-346 plate | x 0.4505-0.4955, Y -0.315…-0.065, Z 4.105-4.600, on the shin's side land. The arm to the ears is x 0.345-0.580, Z 4.50-4.74; past the bolt seats (x > 0.4955), nothing below Z 4.44. Four Ø0.026 holes at Y -0.265, -0.115, Z 4.150, 4.410; seats x 0.4955. Off at 45°, outwards and to the rear: `withdrawal` (±0.7071, -0.7071, 0); straight out, the knee fork stops it. Nothing at x < 0.33: the cradle's feet and bolts are there |
| Holes in `hosts` | Ø0.0245 × 0.050 behind each bracket hole: eight in the spar's face Y -0.360, eight in the shin's faces X ±0.450. Rerun `finish()` |
| LG-P95280 pin | Ø0.095, x 0.335-0.600; collar Ø0.130, 0.5722-0.580; pull boss Ø0.060 to 0.615. Off outwards |
| LG-K95 keeper | 8 mm plate, x 0.5805-0.5885, over the collar's edge from the keeper bolt; hole Ø0.014. Off outwards |

## Form

The tables give boxes; don't deliver boxes.

- **Barrel, the main feature:** two raised bands round the tube, 0.030 wide,
  radius 0.084, clear of the lands. The base eye runs into the tube through a cone no
  wider than the neck.
- **Brackets are forgings:** ears taper into the plate at 45°; one 0.050 gusset from each
  plate edge to its inner ear. No pockets.
- Lands and lugs slope into the tube at their ends. Sensor: an end cap and a short lead
  stub. Valve block: two port plugs, Ø0.030.
- Weighted smooth normals before `finish()`. Large edges break 8-10 mm, small ones 3-5.
  Tubes and eyes 64 sides, bosses 24.
- Triangles at most: barrel 9,000, bracket 5,000, other pieces 3,000.

## Checks

`F="/opt/homebrew/bin/blender --background models/leg-3d03/knee-drive.blend --python models/tools/fit_check.py --"`;
`O=models/leg-3d03/output`. All three must pass:

1. `$F --parts drive --context hosts LG-110-L__001 cradle --travel 600 --sequence LG-K95 LG-P95280`
2. `$F --parts cylinder_1 --travel 600 --sequence LG-354 LG-353 LG-352 LG-349 LG-350 LG-348 LG-347 LG-344 LG-351 LG-342 LG-343`
3. `$F --parts drive cylinder_1 cylinder_2 --context hosts shin stays spar cradle knee calf_armour thigh_armour --skip paths --json $O/knee-drive-fit.json`

4. Your own script, pins out: the whole cylinder leaves along -Y for 1.5 m, clear at every
   10 mm step.
5. Bend the knee about (Y 0, Z 5.100), shin to the rear, 0-75° in 0.5° steps, only the index
   pin out, rod sliding (1.779 to 1.176): no overlap with any thigh or shin part.
6. Print every hole centre and seat, measured from the mesh: within 0.5 mm.
   **Stopping point:** once `drive`, `hosts` and `cylinder_1` pass, save and write
   CHECKPOINT.md.
7. Before export, remap every `K.*.00n` material to its base `K.*`. Each must print PASS,
   with `E="… models/tools/blender_export.py --"` on the same .blend and
   `P="--parts design/legs/leg-components-detailed.csv --subset --where"`:
   - `$E --collection drive --out $O/knee-drive-left.glb $P subassembly=knee-drive`
   - `$E --collection cylinder_1 --out $O/knee-cylinder.glb $P subassembly=knee-cylinder`

## Evidence

One montage per round, at most 1600 px, viewed once, lit so dark metal reads. Final six:
the sheet's angle; one cylinder; its pieces apart; upper bracket and pin; lower bracket by
the cradle's feet; knee bent 75°.

## Working rules

- Run Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`.
  Never poll.
- Rewrite `models/leg-3d03/work/CHECKPOINT.md` each round, at most 15 lines: files,
  results, next. At 180k context, write it and finish the round.
- If numbers conflict, change yours, form sizes first, and report it.
- End with at most 10 lines: files, checks, triangles, deviations.
