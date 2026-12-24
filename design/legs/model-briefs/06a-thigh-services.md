# Brief 6a: thigh services and knee crossover

Open no other docs. Work from the repository root. Size: M, about 60 steps, at most 2
render-compare-fix rounds.

Model the left thigh's service block, manifolds, pipes, hoses, harness, clamps and cable
guard, with the hoses that cross the knee. Everything else is finished: never save over it.
The shin's harness and the engine hoses are brief 6b.

## Files

- Append, never save, from `models/leg-3d03/`: `thruster.blend` (collections `shin`, `stays`,
  `spar`, `cradle`, `drive`, `cylinder_1`, `cylinder_2`, `knee`, `calf_armour`,
  `thigh_armour`, `rings`, `unit_1`, `unit_2`) and `spar.blend` (`fittings`). If one is
  missing, stop and say so.
- Routes: `models/leg-3d03/src/service_routes.py`, tested centre lines. Import it; don't
  retype or move points. `fillet(*ROUTES[n])[0]` smooths a route, `RADIUS[n]` is its tube
  radius, `s_loop(A, B, length)[0]` gives a knee crossover from `LOOPS[n]`.
- Look: `design/legs/images/lg01-structure-v3.jpg` (view once) and the `knee` collection's
  finish. They decide form; the tables decide size and place.
- Kit: `models/kit/kit.blend` (materials `K.*`). `finish(mesh)` in
  `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks.
- New: `models/leg-3d03/thigh-services.blend`. Collections: `block` (LG-250-L, LG-255,
  LG-256 and bolts, 20 objects), `channel` (LG-500, 501, 502, 503, 510, 520, 230 and
  bolts, 42), `crossover` (LG-504, 505, 511 and bolts, 11). Scripts: `models/leg-3d03/src/`.

## Parts

Leg-local metres: +X inner, +Y front, +Z up.

| instance_id | Part | Fasteners |
| --- | --- | --- |
| LG-250-L__001 | Service block with its five pipes | H-24070__041…044, W-24__103…106 (service block) |
| LG-255__001 | U-loop, parked | |
| LG-256__001 (Z 8.050), __002 (Z 7.750) | U-loop clip | H-12030__023…026, W-12__061…064 (U-loop clips) |
| LG-500__001 | Knee manifold | H-12040__037…040, W-12__065…068 (knee manifold) |
| LG-505__001 | Feed manifold | H-12040__041…044, W-12__069…072 (feed manifold) |
| LG-520-A__001 (upper), LG-520-B__001 (lower), LG-520-C__001 (rear) | Run clamp block | H-12030__027…032, W-12__073…078 (run clamp blocks) |
| LG-230__001 | Cable guard | LG-H12230__001…006, W-12__079…084 (cable guard) |
| LG-501-L__001, LG-503-L__001 | Rigid pipe pair | |
| LG-502-A__001 (outer, -X), LG-502-B__001 (inner, +X) | Cylinder hose pair, mirrored | |
| LG-504__001, LG-511__001 | Crossover feed pair; crossover harness | |
| LG-510__001 | Thigh harness, two sensor branches | |

Copy `H-24070__001`, `W-24__025`, `H-12040__001`, `W-12__001` from `knee` and `H-12030__001`
from `calf_armour`. Shank reach below the washer seat: H-24070 66 mm, H-12040 37.5, H-12030
27.5. LG-H12230 is H-12040 with its shank lengthened to reach 227.5.

**Extras on every object:** `instance_id` (= name), `part_id`; `part_name`, `finish`,
`category`, `subassembly`, read by script from the part's row in
`design/legs/leg-components-detailed.csv` (a fastener's row carries the bracketed name);
`armor` false, `provisional` true, `motion_group` `thigh` (LG-505 and its bolts: `shin`),
`merge_group` `thigh_services` (LG-505: `calf_internal`; LG-255, 502-A, 502-B, 504, 511: `flex`),
`withdrawal`, `owner` (the part it is fixed to; a fastener: the part under its head).
Fasteners also have `seat` and `axis` (= `withdrawal`).

## Sizes

| Part | Dimensions | Comes off |
| --- | --- | --- |
| LG-250-L | X -0.230…0.070, Y 0.4905-0.690, Z 8.100-8.420. Four Ø0.026 holes at X -0.205, 0.045, Z 8.125, 8.395, through corner feet; seats Y 0.532. One Ø0.070 port in front at (-0.080, 8.300) in X, Z. Pipes: the first part of `503a`, `503b`, `510` to Y 0.150 on the inner side, and of `501a`, `501b` to Y 0.290, each ending in a Ø0.034 socket, 0.040 long | +Y |
| LG-255 | `255_parked`, a ribbed sleeve Ø0.050; plug Ø0.066 × 0.070 at the block, capped socket at the free end, Ø0.057 at most | +Y 0.025, +Z 0.26, then +Y: its tail hangs behind the block's pipes. Goes on after both clips |
| LG-256 | Foot X 0.130-0.230, Y 0.1605-0.180, 0.040 high; Ø0.014 holes at X 0.150, 0.210; a hook round the sleeve, open to +Y between the bolts | +Y |
| LG-500 | X ±0.145, Y -0.435…-0.3605, Z 6.750-7.095. Ø0.014 holes at X ±0.110, Z 6.790, 6.990; seats Y -0.380 in open corner notches. Ports: +X face, `501` ends; both X faces, `502` starts | -Y |
| LG-501-L | The rest of `501a`, `501b` | (0.707, -0.707, 0) |
| LG-503-L | The rest of `503a`, `503b` | -Y |
| LG-510 | The rest of `510`, and `510o`, `510i`. Each branch leaves its route for a sensor plug: grip at (±0.225, -0.527, 6.157), body down to (±0.318, -0.510, 6.058), then square onto the inner face of LG-352 at X ±0.340. The route's own end point meets the sensor's top bolt | -Y |
| LG-502-A, -B | `502o1`, `502o2` (-X); `502i1`, `502i2` (+X). Each cylinder-end fitting runs back to X ±0.210: the grip there is what the player sees | -Y |
| LG-520-A | X 0.3005-0.360, Y -0.210…0.100, Z 7.800-7.920; holes Y -0.020, 0.080, Z 7.900; round 503a, 503b, 510 | +X |
| LG-520-B | X 0.4205-0.480, Y 0.090-0.225 (to 0.235 at Z 7.03-7.07), Z 7.010-7.100; holes Y 0.110, 0.230, Z 7.050, the second in an ear; round 501a, 501b | +X |
| LG-520-C | X 0.150-0.310, Y -0.440…-0.3605, Z 7.110-7.250; holes X 0.170, 0.290, Z 7.130; round 503a, 503b, 510 | -Y |
| LG-230 | Cover X ±0.185, Y -0.568 (raised centre) and -0.559 (border), Z 6.100-7.120, edges folded forward 0.020 at most. Both sides open to X ±0.152 over Z 6.200-6.430, for the sensor branches and the moving hoses. Six bosses Ø0.036 to Y -0.3605 at (±0.060; 6.180, 6.660, 7.120), Ø0.014 through; seats Y -0.566 | -Y |
| LG-505 | Base X ±0.150, Y -0.960…-0.815, Z 4.4605-4.525; Ø0.014 holes at X ±0.100, Y -0.930, -0.830, seats Z 4.480 in open notches. Front step Y -0.815…-0.700, to Z 4.580. Turret X 0.100-0.160, same Y, to Z 4.625: three sockets in its -X face at the `LOOPS` B points. Blank Ø0.022 ports for 6b: front face (±0.029, 4.560); sides X ±0.150 at (Y -0.790, Z 4.500); turret front (0.140, 4.600) | +Z |
| LG-504, LG-511 | `LOOPS`, drawn at 0° bend; a rigid 0.050 fitting along X at each end | -Y |

Pipes, hoses and harness must be split from the block's pipes at the planes above, with a
0.5 mm gap. Each clamp is one saddle, fitted over its runs with its bores open towards the spar.

**The hoses LG-502-A/-B and the two sensor branches bend with the knee.** Their far ends ride
on the cylinder barrels, up to 0.018 and 0.027. `follow()` in `services_geometry.py` gives each
point's share of the barrel's motion; the mesh stores it as the attribute `follow`. The GLB
splits them into pieces: `hose_*` and `branch_*` bend, `valve_*` and `plug_*` move with the
barrel. The GLB doesn't carry the shares: the game must work them out from `follow()`.

**The crossovers fold into an S.** At 0° each hangs in a long shallow S; at 75° it is three
stacked passes, X ±0.325, bend radius 0.126. Straight-down hoses were tried and crimp to
under 0.01, or meet the shroud. Keep their three depths apart in Y: they pass 5 mm apart.
Upper ends: a Ø0.034 bulkhead collar on each rigid line at (-0.100, Z 6.060), facing +X.

## Form

The tables give boxes and tubes; don't deliver those.

- **Service block, the main feature:** a stack of three machined modules, unequal in height,
  with 6 mm parting grooves and four round couplings underneath.
- **Hoses:** `K.Rubber`, with a steel ferrule, a hex and a collar at each end. LG-255
  gets modelled ribs, 12 mm pitch. Others stay smooth, with two bands of `K.Frame` each.
- **Pipes:** `K.Steel`, collars at each joint. **Harness:** `K.Rubber`, bound every 0.15.
- **Manifolds:** machined blocks with one step, port bosses and plugs. **Guard:** one pressed
  panel with a raised centre and a turned edge, no louvres.
- Shade and wear with `skin()` as in `models/leg-3d03/src/knee_build.py` (copy it). Large
  edges break 8-10 mm, small ones 3-5. Tubes 16 sides, a ring every 8° of bend.
- Triangles at most: LG-250-L and LG-255 9,000; hose pairs, harness and pipes 6,000; others
  3,000.

## Checks

`T="/opt/homebrew/bin/blender --background models/leg-3d03/thigh-services.blend --python models/tools"`;
`O=models/leg-3d03/output`.

1. `$T/fit_check.py -- --parts block channel crossover --context shin stays spar fittings cradle drive cylinder_1 cylinder_2 knee calf_armour thigh_armour rings unit_1 unit_2 --skip paths --json $O/thigh-services-fit.json`
   must pass.
2. Your own script, no overlap at any 5 mm step, engines and armour out: LG-250-L moves
   0.8 m along +Y; LG-501 0.8 m along (0.707, -0.707, 0); LG-503 and 510 0.8 m along -Y, clamps
   and guard out; LG-255 along its path above; every other part and bolt 0.3 m along
   `withdrawal`, with Ø0.030 clear behind each M12 head for the tool.
3. Bend the knee with `pose()` and `kind()` from `models/leg-3d03/src/knee_motion.py`, 0-75°
   in 0.5° steps, all collections in, LG-354 out. Rebuild LG-504 and LG-511 at each step
   from `s_loop(A, shin @ B, length)`, and bend LG-502-A/-B and LG-510's branches with `follow()`: no contact with anything or each other, radius ≥
   0.120, length constant within 1 mm.
4. Print every hole centre, seat and port, measured from the mesh: within 0.5 mm.
   Once `block` passes, save, write CHECKPOINT.md and go straight on.
5. Before export, remap every `K.*.00n` material to its base `K.*`. Each must print PASS, with
   `P="--parts design/legs/leg-components-detailed.csv --subset --where subassembly=services"`:
   - `$T/blender_export.py -- --collection block --out $O/service-block.glb --csv $O/thigh-services-triangles.csv $P`
   - `$T/blender_export.py -- --collection channel --split LG-502-A LG-502-B LG-510 --piece-motion valve_outer=knee_barrel_1 plug_outer=knee_barrel_1 valve_inner=knee_barrel_2 plug_inner=knee_barrel_2 --out $O/thigh-channel.glb $P`
   - `$T/blender_export.py -- --collection crossover --out $O/knee-crossover.glb $P`

## Evidence

One montage per round, at most 1600 px, viewed once, lit so dark metal reads. Final six, thigh
armour hidden: front at the sheet's angle; inner side; rear with the guard off; rear with
it on; crossovers at 0° and at 75°.

## Working rules

- Run Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`.
  Never poll.
- Rewrite `models/leg-3d03/work/CHECKPOINT.md` each round, at most 15 lines: files, results,
  next. At 180k context, write it and finish the round.
- If numbers conflict, change yours, form sizes first, and report it.
- End with at most 10 lines: files, checks, triangles, deviations.
