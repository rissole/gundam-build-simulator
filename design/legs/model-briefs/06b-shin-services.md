# Brief 6b: shin harness, socket, clamps and engine hoses

Open no other docs. Work from the repository root. Size: M, about 45 steps, at most 2
render-compare-fix rounds.

Model the left shin's electrical socket, its harness with three branches, four harness
clamps and both engine hose pairs. Everything else is finished: never save over it.

## Files

- Append, never save, from `models/leg-3d03/thruster.blend`: collections `shin`, `stays`,
  `spar`, `cradle`, `drive`, `cylinder_1`, `cylinder_2`, `knee`, `calf_armour`, `rings`,
  `unit_1`, `unit_2`. Then delete `LG-513__001` from the appended `shin`: it is a stand-in
  that yours replaces. If a collection is missing, stop and say so.
- Mating plug: append object `FA-605__001` from `models/foot-fa02/foot-fa02.blend` into a
  collection `foot`. It is drawn parked; mated, it is 0.034 further along -Y.
- Routes: `models/leg-3d03/src/service_routes.py`, tested centre lines. Import it, don't edit
  it. `fillet(*ROUTES[n])[0]` smooths a route, `RADIUS[n]` is its tube radius. **One change:** in
  `512`, `512x` and `ignL`, use X 0.472 wherever the file says 0.468.
- Look: `design/legs/images/lg01-structure-v3.jpg` (view once) and the `knee` collection's
  finish. They decide form; the tables decide size and place.
- Kit: `models/kit/kit.blend` (materials `K.*`). `finish(mesh)` in
  `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks.
- New: `models/leg-3d03/shin-services.blend`. Collections: `socket` (LG-513 and bolts, 9
  objects), `services` (LG-512, 521, 506 and bolts, 15), `parked` (2). Scripts:
  `models/leg-3d03/src/`.

## Parts

Leg-local metres: +X inner, +Y front, +Z up.

| instance_id | Part | Fasteners |
| --- | --- | --- |
| LG-513__001 | Shin socket | H-12030__033…036, W-12__085…088 (shin socket) |
| LG-521__001…004 (Z 1.640, 1.980, 3.000, 3.800) | Shin harness clamp, one mesh | H-12030__037…040, W-12__089…092 (shin harness clamps) |
| LG-512__001 | Shin harness, every branch connected | |
| LG-506-A__001 | Upper engine hose pair | |
| LG-506-B__001 | Lower engine hose pair, pushed home | |
| LG-512__001_parked | The harness as first fitted | |
| LG-506-B__001_parked | The same hoses, end block 0.080 lower | |

Copy `H-12030__001` from `calf_armour` and `W-12__001` from `knee`. H-12030's shank reaches
27.5 mm below the washer seat.

**Pieces** are vertex groups; every vertex is in exactly one. LG-512__001: `trunk`, `x`,
`ign_u`, `ign_l`, `ign_u_wait`. Its parked twin: `trunk`, `hank`. LG-521: `body`, `latch`.
The game shows, hides or turns them.

**Extras on every object:** `instance_id` (= name), `part_id`; `part_name`, `finish`,
`category`, `subassembly`, read by script from the part's row in
`design/legs/leg-components-detailed.csv` (a fastener's row carries the bracketed name);
`armor` false, `provisional` true, `motion_group` `shin`, `merge_group` `shin_frame` (LG-506,
LG-512: `flex`), `withdrawal`, `owner` (the part it is fixed to; a fastener: the part under
its head). Fasteners also have `seat` and `axis` (= `withdrawal`). LG-521 also has
`latch_pivot`, `latch_axis` and `latch_open_deg`.

## Sizes

**LG-513** comes off along +X.

| Feature | Dimensions |
| --- | --- |
| Foot | X 0.150-0.166, Y -0.066…0.028, Z 1.481-1.589. Four Ø0.014 holes at Y -0.049, 0.011, Z 1.495, 1.565; seats X 0.166 |
| Arm | Y -0.036…-0.002, inside this X, Z outline: (0.152, 1.500), (0.152, 1.575), (0.176, 1.575), (0.330, 1.440), (0.330, 1.392), (0.306, 1.392) |
| Sleeve | Axis Y at X 0.343, Z 1.410, Ø0.064, Y -0.075…-0.002 |
| Bores | Ø0.034 from the front to Y -0.040, for the foot's plug; Ø0.034 from the rear to Y -0.048, for LG-512. A wall between |

**LG-521** in its own frame: origin at the shin hole's centre on the land, n out of the land,
b from the bolt to the harness, z = leg Z. The lower two holes are at (0.100, -0.100): n = -Y,
b = +X. The upper two are at (0.450, -0.260): n = +X, b = +Y. It comes off along n.

| Feature | Dimensions |
| --- | --- |
| Foot | b -0.018…0.016, n 0-0.010, z ±0.030; Ø0.014 hole at b 0, z 0; seat n 0.010. Keep Ø0.030 clear over it |
| Saddle | b 0.012-0.054, n to 0.046, z ±0.030, open to the land; a round-topped channel over the harness, centred b 0.030, n 0.022, radius 0.0135 |
| Latch | Lever 0.020 wide (b 0.022-0.042), pivot at n 0.050, z -0.015, axis b. Drawn shut: flat along +z, 0.060 long, top at most n 0.062. Open, it stands along n: `latch_open_deg` 90 |

**LG-512** comes off along +X, once its lower plug is drawn 0.060 along -Y.

| Piece | Dimensions |
| --- | --- |
| `trunk` | `512`. Lower plug: body 0.048 square at most, Y -0.150…-0.0755, nose Ø0.030 to Y -0.050. Upper end capped at Z 3.860. A moulded Y at Z 2.860 and 3.240 |
| `x` | `512x`, to the blank port in the feed manifold's turret, face Y -0.700 at (0.140, 4.600). A Y at Z 4.100 |
| `ign_u` | `ignU`, to the upper engine's igniter socket; plug with a grip 0.10 long, at t 0.283-0.385 |
| `ign_l` | `ignL`, into LG-506-B's side socket; plug body X 0.085-0.155 |
| `ign_u_wait` | `ign_u` waiting while the upper engine goes in: (0.14, -0.42, 4.10), (0.09, -0.42, 4.07), (0.09, -0.42, 3.55), bend 0.03, plug Ø0.024 at the end |
| `hank` | All three branches folded and strapped along the trunk: inside X 0.488-0.548, Y -0.262…-0.202, Z 3.10-3.72 |

**LG-506-A, LG-506-B.** Engine frame: s along X, w = (0, -0.978148, -0.207912), t from the
unit's centre toward its valve block. Centres (0, -0.865296, 4.025538) and (0, -0.865296,
2.875538). Upper: t = (0, -0.207912, 0.978148); lower: the opposite. Both blocks: two noses Ø0.030 at s ±0.032, w -0.260,
t 0.265-0.285, into the engine's ports.

| Part | Dimensions |
| --- | --- |
| LG-506-A | `506A1`, `506A2`, from the noses to the feed manifold's side ports at X ±0.150. Collar plate s ±0.055, w -0.290…-0.180, t 0.320-0.364, with a slot for `ign_u`'s plug. Comes off 0.029 along +t, 0.13 along +Y, then out along ±X, sloping 1 in 5 toward the foot |
| LG-506-B | `506B1`, `506B2`, from the front ports (±0.029, Y -0.700, Z 4.560). Rigid end block: noses' stems t 0.285-0.385, grip s ±0.055, t 0.385-0.470, w -0.290…-0.180. Igniter contact Ø0.022 at s 0, w -0.205, t 0.265-0.385. Socket on the grip's +X face, s to 0.080, t 0.435, w -0.240. `withdrawal` = +t; it is fed in along its own route |
| Parked twin | The block moved 0.080 along +t; the hoses reach it by easing their last 0.35 m, length within 5 mm |

## Form

The tables give boxes and tubes; don't deliver those.

- **LG-506-B's end block, the main feature:** a forged two-pronged handle with a knurled or
  ribbed grip a gloved hand can push. It is all the player sees of a hidden joint.
- **Socket:** one casting, its arm webbed into the foot, with a machined ring at each mouth
  and pin contacts inside both bores.
- **Clamp:** a pressed saddle with a rubber liner and a sprung lever with a turned-up tip.
- **Harness:** `K.Rubber`, bound every 0.15 but not within 0.04 of a clamp, moulded Y joints, ribbed boots at the plugs.
- **Hoses:** `K.Rubber`, a steel ferrule, hex and collar at each end, two `K.Frame` bands.
- **Hank:** visibly folded cable with its three plugs and two straps, not a solid block.
- Castings and blocks `K.Frame`, machined faces `K.Steel`. Shade and wear with `skin()` as in
  `models/leg-3d03/src/knee_build.py` (copy it). Large edges break 5-8 mm, small ones 2-4.
  Tubes 16 sides, a ring every 8° of bend.
- Triangles at most: LG-512 and its twin 9,000 each; LG-506 6,000 each; LG-513 4,000; LG-521
  1,500.

## Checks

`T="/opt/homebrew/bin/blender --background models/leg-3d03/shin-services.blend --python models/tools"`;
`O=models/leg-3d03/output`; `X="shin stays spar cradle drive cylinder_1 cylinder_2 knee calf_armour rings unit_1 unit_2"`
(zsh: write `${=T}`, `${=X}`, `${=P}`).

1. `$T/fit_check.py -- --parts socket services --context $X --skip paths --json $O/shin-services-fit.json`
   must pass, and again with `--parts parked --json $O/shin-parked-fit.json`.
2. Your own script, no overlap at any 10 mm step. With only LG-100-L and `foot`: LG-513, each
   LG-521 and each bolt move 0.3 m along `withdrawal`, with Ø0.030 clear behind each head;
   LG-512's parked twin moves 0.060 along -Y, then 0.5 m along +X. With everything but
   `calf_armour`, LG-480, LG-482 and LG-483: LG-506-B's block slides 0.080 to its parked place; LG-506-A
   comes off as in its row.
3. Each engine, with its ring, moves 1.0 m along -Y past both parked twins, `ign_u_wait` and
   `x`: no overlap.
4. The foot's plug, moved 0.034 along -Y, enters LG-513 without overlap.
5. Print every hole centre, seat, bore and nose, measured from the mesh: within 0.5 mm.
   Once `socket` passes, save, write CHECKPOINT.md and go straight on.
6. Before export, remap every `K.*.00n` material to its base `K.*`. Each must print PASS, with
   `P="--parts design/legs/leg-components-detailed.csv --subset --where"`:
   - `$T/blender_export.py -- --collection socket --out $O/shin-socket.glb $P subassembly=shin-frame`
   - `$T/blender_export.py -- --collection services --split LG-512 LG-521 --out $O/shin-services.glb --csv $O/shin-services-triangles.csv $P subassembly=services`
   - `$T/blender_export.py -- --collection parked --split LG-512 --out $O/shin-services-parked.glb $P subassembly=services`

## Evidence

One montage per round, at most 1600 px, viewed once, lit so dark metal reads. Final six,
armour and stays hidden: socket with the foot's plug mated; a clamp, latch shut and open;
inner side with the harness parked; the same connected; LG-506-B's block parked and home,
from (-1.9, -1.9, 2.3) or nearby; LG-506-A from behind.

## Working rules

- Run Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`.
  Never poll.
- Rewrite `models/leg-3d03/work/CHECKPOINT.md` each round, at most 15 lines: files, results,
  next. At 180k context, write it and finish the round.
- If numbers conflict, change yours, form sizes first, and report it.
- End with at most 10 lines: files, checks, triangles, deviations.
