# Brief 2: thruster cradle, hangers, rings and heat shield

This brief is self-contained. Don't open AGENTS.md skills, workshop state or
other docs unless named here. Work from the repository root. Size: M, about 60
steps, at most 2 render-compare-fix rounds.

Model the frame bolted to the back of the left shin. It carries two calf engines
and the rear shroud. The shin and the calf plates are finished and fixed: your
parts must fit them. Never edit those collections.

## Files

- `models/leg-3d02/leg-3d02.blend`: append, never save it. Collections, keeping
  their names: `calf_armour`, `knee`, `calf_context`.
- In `calf_context`, `LG-440.thruster-cradle.01 …` is the old cradle: use it for
  proportion, then exclude it, and exclude `LG-100.structural-shin-beam.01 …`. The
  two `LG-450.…` engines stay as neighbours.
- `models/leg-3d03/shin.blend`: append collection `shin` (the finished shin and
  stays).
- Look: `design/legs/images/lg01-structure-v3.jpg` (view once).
- Kit: `models/kit/kit.blend` (materials `K.*`, `Bolt M36`). `finish(mesh)` in
  `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks.
- New: `models/leg-3d03/cradle.blend`, collection `cradle` with your 62 objects.
  Put everything except LG-440__001 in a child collection `fittings`. Scripts go
  in `models/leg-3d03/src/`.

## Parts

Leg-local metres: +X inner, +Y front, +Z up. "±X" means one on each side. Hole
depths are from the face.

| instance_id | part_name | finish |
| --- | --- | --- |
| LG-440__001 | Thruster cradle | gunmetal |
| H-36140__001…008 | M36x140 bolt (cradle to shin) | steel |
| W-36__037…044 | M36 washer (cradle to shin) | steel |
| LG-441__001 (upper), __002 (lower) | Engine retaining ring | gunmetal |
| H-24070__009…020 | M24x70 bolt (engine retaining rings) | steel |
| W-24__061…072 | M24 washer (engine retaining rings) | steel |
| LG-442__001 | Thruster bay heat shield | gunmetal |
| H-12040__009…012 | M12x40 bolt (heat shield) | steel |
| W-12__013…016 | M12 washer (heat shield) | steel |
| LG-444__001 (−X), __002 (+X) | Shroud hanger rail | gunmetal |
| H-24090__029…032 | M24x90 bolt (shroud hangers) | steel |
| W-24__073…076 | M24 washer (shroud hangers) | steel |

One mesh per fastener family. Copy `H-24070__005` and `W-24__045` from
`calf_armour`, and `H-12040__001`, `W-12__001` and `H-24090__017` from `knee`.
From `thigh_armour`, append only `W-36__001` (6 mm). Make H-36140 from the kit's `Bolt M36`.
Shank reach below the washer seat: H-36140 134 mm, H-24090 86, H-24070 66,
H-12040 37.5.

**Extras on every object:** `instance_id` (= name), `part_id`, `part_name`,
`finish`, `subassembly` `thruster-cradle`, `category` (`structure`; fasteners
`hardware`), `armor` false, `provisional` true (LG-440 false), `motion_group`
`shin`, `merge_group` `calf_internal`, `withdrawal`, `owner`. Fasteners also
have `seat` and `axis` (out of the hole); their `withdrawal` = `axis`. Owners:
LG-440 → `LG-100-L__001`; rings, shield and rails → `LG-440__001`; each fastener
→ the part it clamps. `withdrawal` is (0, −1, 0), except the rings and their
bolts, which leave along w.

## Engine axis

`w` = (0, −0.978148, −0.207912): backwards and 12° down. Seat centres: upper
(0, −0.865296, 4.025538), lower (0, −0.865296, 2.875538). "w +0.050" is a
distance along w from the seat centre.

The engine body slides in along −w. It has Ø0.636 through the seat, and a
Ø0.704 flange from w +0.0515 to +0.0965 that rests on the seat face.

## Cradle LG-440

One closed solid: two seat rings on side columns, cross-tied, reaching forward
to eight feet. Sturdy machined frame, 5–12 mm edge breaks. Lands `K.Steel`, the
rest `K.Frame`. At most 25,000 triangles.

| Feature | Dimensions |
| --- | --- |
| Seat rings, both | Bore Ø0.640, w −0.050 to +0.050. Outside at least Ø0.860, hexagonal corners allowed towards ±X; nothing beyond w +0.050 inside Ø0.900. Six Ø0.0245 × 0.045 holes in the rear face on a Ø0.770 circle, first at 30° from +X |
| Feet | Front faces Y −0.350, 80 mm thick, seats Y −0.430. Ø0.038 holes at X ±0.240, Z 2.776, 2.976, 3.926, 4.126. Outline inside \|X\| 0.170–0.300, Z 2.70–3.06 and 3.85–4.21 |
| Wrench path | Keep Ø0.100 clear from each foot hole straight back along −Y, through the open seat rings |
| Side columns | \|X\| 0.410–0.572, Y −0.950…−0.720, Z 2.22–4.42 |
| Cross tie | Z 3.35–3.55 between the columns, rear face Y −0.945: the shield land. Four Ø0.0125 × 0.030 holes at X ±0.240, Z 3.380 and 3.520 |
| Crown | Flat top at Z 4.460; the upper ring is cut flat there. Land \|X\| ≤ 0.150, Y −0.960…−0.800, four Ø0.0125 × 0.030 holes in the top at X ±0.100, Y −0.930 and −0.830 |
| Shroud receivers | Four Ø0.120 bosses, axis Y, rear face Y −1.194, at (±0.552, 2.296) and (±0.552, 4.354) in X, Z. Ø0.037 hole right through; the shroud's screws reach Y −1.083 |
| Hanger lands | Faces Y −1.075, \|X\| 0.600–0.654, Z 2.86–2.94 and 3.36–3.44. One Ø0.0245 × 0.050 hole each at X ±0.627, Z 2.900 and 3.400 |
| Limits | \|X\| ≤ 0.572, or 0.655 behind Y −0.900. In front of Y −0.660, nothing above Z 4.100 except the two upper feet (the knee cylinders pass there). Nothing below Z 2.200 |

## Fittings

- **Retaining ring LG-441:** one shape, used twice, Ø0.640–0.860 outside the
  flange. Bolt flange w +0.050 to +0.080 outside Ø0.712, six Ø0.026 holes
  matching the seat; washer seats w +0.080. Inner lip w +0.0975 to +0.1125,
  Ø0.620–0.730, holds the engine flange with a 1 mm gap. At most 2,500
  triangles.
- **Heat shield LG-442:** plate 0.600 × 0.240 centred on Z 3.450, front face
  Y −0.945, 15 mm at the bolts, folded or ribbed edges back to Y −1.000. Four
  Ø0.014 holes; seats Y −0.960. At most 2,000 triangles.
- **Hanger rail LG-444:** one shape for both sides, symmetric about its own YZ
  plane, centred on X ±0.627 and 54 mm wide. Bar Y −1.121…−1.075, Z 2.48–3.86;
  Ø0.026 holes at Z 2.900 and 3.400, seats Y −1.121. Two fingers run back to
  Y −1.185, tops at Z 2.529 and 3.781, each 30 mm deep, `K.Steel`. The shroud's
  two hooks sit on the fingers (undersides Z 2.530 and 3.782) and stop against
  the bar (hook ends Y −1.122). Chamfer the finger tips 5 mm. At most 2,000
  triangles.

## Checks

Run the shared scripts; don't read, copy or rewrite them.
`B=/opt/homebrew/bin/blender`

1. Fittings seat and come off; must pass:
   `$B --background models/leg-3d03/cradle.blend --python models/tools/fit_check.py -- --parts fittings --context LG-440__001 LG-100-L__001 --json models/leg-3d03/output/cradle-fit.json`
2. One short script of your own: the cradle with its fittings leaves along −Y
   for 1.2 m past `shin` and `knee`; with `calf_armour` in place they touch the
   shroud only at the four receiver faces, stay ≥ 8 mm from every other plate
   (bosses 2 mm, rails 0.5 mm), and the four shroud screws lie inside their holes;
   each engine's body and flange clear the cradle except at the
   seat face. Ignore the old engines' cables and collar lugs; they will change.
3. Print every hole centre and land plane in the tables, measured from the mesh:
   within 0.5 mm.
4. Export, which also audits, must print PASS:
   `$B --background models/leg-3d03/cradle.blend --python models/tools/blender_export.py -- --collection cradle --out models/leg-3d03/output/cradle-left.glb --csv models/leg-3d03/output/cradle-triangles.csv --parts design/legs/leg-components-detailed.csv --where subassembly=thruster-cradle --subset`

## Evidence

One contact sheet of at most 1600 px per round, viewed once. Final set, 6 views
in one montage: cradle front three-quarter; rear three-quarter; fitted to the
shin, rear; the same with both engines and rings; shroud on, one side shell off;
close-up of one hanger hook.

## Working rules

- Run Blender in the foreground: start the exec call with
  `// @exec: {"yield_time_ms": 600000}`. Chain a render and its check. Never poll.
- Trim output (`| tail -20`). Don't `cat` whole files or re-read your scripts.
- Write code only for geometry and check 2.
- Keep `models/leg-3d03/work/CHECKPOINT.md`, at most 15 lines, rewritten at each
  round end: saved files, what passed with numbers, what is next. At 180k
  context, write it and finish the round.
- If two numbers conflict, keep the finished plates and shin fitting, change your
  part, and report it.
- Stop after the deliverable: no extra notes, hashing or tools. End with at most
  10 lines: files, check results, triangle counts, deviations.
