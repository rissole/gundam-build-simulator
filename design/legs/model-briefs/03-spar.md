# Brief 3: thigh spar, hip-cylinder lugs and neck collar

This brief is self-contained. Don't open AGENTS.md skills, workshop state or
other docs unless named here. Work from the repository root. Size: M, about 60
steps, at most 2 render-compare-fix rounds.

Model the left thigh's structural spar with its hip ball, three lug carriers
for the hip cylinders, and the two-piece neck collar. The thigh plates with
their brackets, and the knee fork, are finished and fixed. Never edit those
collections.

## Files

- `models/leg-3d02/leg-3d02.blend`: append, never save it. Collections, keeping
  their names: `thigh_armour`, `knee`, `context`.
- In `context`, these are the old versions: use them for proportion, then
  exclude them: `LG-120.spar-…`, `LG-240.…`, `LG-242.…`, `LG-244.…`. Also exclude
  `LG-230.…`, `LG-250.…`, `LG-340.…`, `LG-345.…` and `LG-346.…`; those will move.
- Look: `design/legs/images/lg01-structure-v3.jpg` (view once).
- Kit: `models/kit/kit.blend` (materials `K.*`). `finish(mesh)` in
  `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks.
- New: `models/leg-3d03/spar.blend`, collection `spar` with your 26 objects. Put
  everything except LG-120-L__001 in a child collection `fittings`. Scripts go
  in `models/leg-3d03/src/`.

## Parts

Leg-local metres: +X inner, +Y front, +Z up. Hip ball centre Z 9.200. "±X"
means one on each side. Hole depths are from the face.

| instance_id | part_name | finish | category |
| --- | --- | --- | --- |
| LG-120-L__001 | Spar with integral hip neck and ball | gunmetal | structure |
| LG-125__001 (+X), __002 (−X) | Neck collar half with stop tongue | gunmetal | joint |
| H-24070__021…024 | M24x70 bolt (neck collar clamp) | steel | hardware |
| W-24__077…080 | M24 washer (neck collar clamp) | steel | hardware |
| LG-240-L__001 | Hip cylinder lug carrier outer front | gunmetal | structure |
| LG-242-L__001 | Hip cylinder lug carrier inner front | gunmetal | structure |
| LG-244-L__001 | Hip cylinder lug carrier inner rear | gunmetal | structure |
| LG-H24100__005…010 | M24x100 lug carrier bolt | steel | hardware |
| W-24__081…086 | M24 washer (lug carriers) | steel | hardware |

Bolts run in part order (240, 242, 244), lower one first. One mesh per family,
copied from `knee`: `H-24070__001`, `LG-H24100__001`, `W-24__025`. Shank reach
below the washer seat: LG-H24100 96 mm, H-24070 66.

**Extras on every object:** `instance_id` (= name), `part_id`, `part_name`,
`finish`, `subassembly` `thigh-frame`, `category`, `armor` false, `provisional`
(true for LG-125 and the bolts and washers, else false), `motion_group`
`thigh`, `merge_group` `thigh_frame`, `withdrawal`, `owner`. Fasteners also have
`seat` and `axis` (out of the hole); their `withdrawal` = `axis`. Owners:
LG-120-L → `LG-110-L__001`; carriers and collar halves → `LG-120-L__001`; each
fastener → the part it clamps.

## Spar LG-120-L

One closed solid, fabricated look, open machined pockets, 5–12 mm edge breaks.
Lands `K.Steel`, ball `K.Steel`, the rest `K.Frame`. At most 32,000 triangles.

| Feature | Dimensions |
| --- | --- |
| Fork flange | 0.680 X × 0.600 Y, Z 5.920–5.960, flat underside. Four Ø0.026 holes at (±0.250, ±0.200) |
| Foot of the spar | Z 5.960–6.140: \|X\| ≤ 0.210 so the four fork bolts lift out and leave towards ±Y |
| Lower box | Z 6.140–7.180, \|X\| ≤ 0.420, Y −0.360…+0.310 |
| Waist | Z 7.180–7.640, \|X\| ≤ 0.235, Y −0.172…+0.170 |
| Upper box | Z 7.640–8.160, \|X\| ≤ 0.300, Y −0.300…+0.160 |
| Neck and ball | Neck Ø0.300 from Z 8.180, ball Ø0.900 at (0, 0, 9.200). Two key pockets at X ±0.150: 12 mm deep, 0.080 Y, Z 8.340–8.420 |
| Front bracket lands | Faces Y +0.315, \|X\| 0.320–0.420, Z 6.19–7.03. Four holes each at X ±0.370, Z 6.233, 6.407, 6.813, 6.987 |
| Side bracket lands | Faces X ±0.420, Y −0.265…−0.165, Z 6.73–6.99. Holes at Y −0.215, Z 6.771 and 6.945 |
| Rear bracket lands | Faces Y −0.405, \|X\| 0.375–0.455, Z 6.625–6.885. Holes at X ±0.416, Z 6.668 and 6.842 |
| Carrier saddles | X ±0.235 with Y −0.095…+0.135, and Y −0.172 with X −0.150…+0.090; all Z 7.250–7.600. One shear key each, 20 mm proud, 0.060 × 0.220 |
| Carrier holes | Ø0.0245 × 0.060. −X saddle: Y +0.035, Z 7.310 and 7.540. +X saddle: Y −0.045, same Z. Rear saddle: X +0.050, same Z |
| Service arm | From the upper box to a plate X −0.070…+0.230, Y 0.440–0.490, Z 8.100–8.420, front face the land. Four holes at X −0.045 and +0.205, Z 8.125 and 8.395 |
| Knee cylinder lands | Blank flat faces, no holes: X ±0.420, Y −0.300…−0.050, and Y −0.360, \|X\| 0.130–0.420; both Z 6.24–6.58 |
| M12 lands (Ø0.040 or larger) | Rear face Y −0.360: (±0.110, 6.790), (±0.110, 6.990), (±0.060, 6.180), (±0.060, 6.660), (±0.060, 7.120), (+0.170, 7.130), (+0.290, 7.130) in X, Z. Upper box, face X +0.300: Y −0.020 and +0.080, Z 7.900. Lower box, face X +0.420: Y +0.110 and +0.230, Z 7.050. Upper box front, face Y +0.160: X +0.150 and +0.210, Z 7.750 and 8.050 |

The bracket and service holes are Ø0.0245 × 0.050. M12 holes are Ø0.0125 × 0.030.

## Lug carriers

Each is a bolted foot 46 mm thick with a key slot, an arm, and an eye fork: two
Ø0.170 ears 50 mm thick, 94 mm apart, Ø0.062 bore along Y. At most 4,000
triangles each.

| Part | Eye centre | Foot on | Washer seats |
| --- | --- | --- | --- |
| LG-240-L | (−0.339, +0.339, 7.400) | −X saddle | X −0.281, axis −X |
| LG-242-L | (+0.464, +0.124, 7.400) | +X saddle | X +0.281, axis +X |
| LG-244-L | (−0.124, −0.464, 7.400) | Rear saddle | Y −0.218, axis −Y |

- The arm meets the fork from below: nothing between the ears above Z 7.350, so
  the cylinder eye drops in from the top.
- Keep the pin path clear, Ø0.160 along Y: from the ears of LG-240-L and
  LG-242-L forwards (+Y), and of LG-244-L backwards (−Y), 0.340 m.
- Keep Ø0.060 clear from every carrier bolt straight out along its axis.

## Collar LG-125

One shape used twice, the second turned 180° about Z, meeting at X = 0 with a
2 mm gap. Bore Ø0.300 with one key for the neck pocket.

- Clamp band Z 8.190–8.295, outside radius ≤ 0.215. At Y +0.178 a 30 mm lug with
  two Ø0.026 holes, washer seats X +0.031, axis +X; at Y −0.178 a threaded lug
  with two Ø0.0245 × 0.045 holes. Both Z 8.217 and 8.269. Coordinates are for
  half 001; turning it gives half 002.
- Sleeve Z 8.295–8.480, outside radius 0.160, with one stop tongue at +X out to
  radius 0.220, Z 8.440–8.480, 0.060 wide.
- At most 3,000 triangles.

## Hip cylinders

Nothing but the carrier's own fork may come within 0.150 m of these lines:
(−0.339, 0.339, 7.400) to (−0.780, 0, 8.600); (0.464, 0.124, 7.400) to
(0.390, 0.6755, 8.600); (−0.124, −0.464, 7.400) to (0.390, −0.6755, 8.600). The
first 0.150 m from each eye is exempt.

## Checks

Run the shared scripts; don't read, copy or rewrite them.
`B=/opt/homebrew/bin/blender`

1. Fittings seat and come off; must pass:
   `$B --background models/leg-3d03/spar.blend --python models/tools/fit_check.py -- --parts fittings --context LG-120-L__001 --json models/leg-3d03/output/spar-fit.json`
2. One short script of your own: with `thigh_armour` in place, the spar touches
   only the six brackets, at their lands, and stays ≥ 20 mm from every plate;
   the 16 bracket bolts lie inside their holes; it touches the fork only at
   Z 5.920; the four fork bolts lift 105 mm, then leave towards their own ±Y side
   with the brackets off; the hip-cylinder lines are clear.
3. Print every hole centre and land plane in the tables, measured from the mesh:
   within 0.5 mm.
4. Export, which also audits, must print PASS:
   `$B --background models/leg-3d03/spar.blend --python models/tools/blender_export.py -- --collection spar --out models/leg-3d03/output/spar-left.glb --csv models/leg-3d03/output/spar-triangles.csv --parts design/legs/leg-components-detailed.csv --where subassembly=thigh-frame --subset`

## Evidence

One contact sheet of at most 1600 px per round, viewed once. Final set, 6 views
in one montage: spar front three-quarter; rear three-quarter; on the fork with
the six brackets; the same with plates on and LG-200 off; collar close-up; one
carrier close-up.

## Working rules

- Run Blender in the foreground: start the exec call with
  `// @exec: {"yield_time_ms": 600000}`. Chain a render and its check. Never poll.
- Trim output (`| tail -20`). Don't `cat` whole files or re-read your scripts.
- Write code only for geometry and check 2.
- Keep `models/leg-3d03/work/CHECKPOINT.md`, at most 15 lines, rewritten at each
  round end: saved files, what passed with numbers, what is next. At 180k
  context, write it and finish the round.
- If two numbers conflict, keep the finished plates and fork fitting, change your
  part, and report it.
- Stop after the deliverable: no extra notes, hashing or tools. End with at most
  10 lines: files, check results, triangle counts, deviations.
