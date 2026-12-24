# Brief 5: calf thruster units and raised engine rings

Open no other docs. Work from the repository root. Size: S, about 45 steps, at most 2
render-compare-fix rounds.

Model the engine that sits twice in the back of the left calf, in the pieces the player
builds it from, and raise the bolt seats on the finished rings that hold it. Cradle, shin,
spar and knee cylinders are finished: never save over them.

## Files

- Append, never save, from `models/leg-3d03/`: `shin.blend` (collections `shin`, `stays`),
  `spar.blend` (`spar`), `cradle.blend` (`cradle`), `knee-drive.blend` (`drive`,
  `cylinder_1`, `cylinder_2`); if one is missing, stop and say so. Also
  `models/leg-3d02/leg-3d02.blend` (`knee`, `calf_armour`, `thigh_armour`). Leave out the old
  `context` collections.
- Look: `design/legs/images/lg01-armor-v3.jpg` (view once; it shows the engine pulled out)
  and the `knee` collection's finish. They decide form; the tables decide size.
- Kit: `models/kit/kit.blend` (materials `K.*`). `finish(mesh)` in
  `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks.
- New: `models/leg-3d03/thruster.blend`. Collections: `unit_1` (upper) and `unit_2` (lower),
  29 objects each; `rings`, 26. Scripts: `models/leg-3d03/src/`.

## Parts

Leg-local metres: +X inner, +Y front, +Z up.

| Unit 1 | Unit 2 | Part |
| --- | --- | --- |
| LG-451__001 | __002 | Engine body |
| LG-452__001 | __002 | Bell nozzle |
| LG-453__001, 002 | __003, 004 | V-band half |
| LG-454__001 | __002 | Valve and igniter block |
| LG-455-A__001, 002 | __003, 004 | Front collar band half |
| LG-455-B__001, 002 | __003, 004 | Rear collar band half |
| H-12040__025, 026; W-12__041, 042 | +6; +10 | (V-band clamps) |
| H-12040__027…030; W-12__043…046 | +6; +10 | (valve and igniter blocks) |
| H-12030__015…018; W-12__047…050 | +4; +10 | (collar bands) |

`rings`: LG-441__001 (upper), __002 (lower); LG-H24100__011…016 and W-24__061…066 (upper),
LG-H24100__017…022 and W-24__067…072 (lower), "(engine retaining rings)".

Model unit 1 only. Unit 2 is the same meshes, moved to the lower seat and turned 180° about
w: its hose ports face the foot. Copy `H-12040__001`, `W-12__001`, `LG-H24100__001` from
`knee` and `H-12030__001` from `calf_armour`. Shank reach below the washer seat: LG-H24100
96 mm, H-12040 37.5, H-12030 27.5.

**Extras on every object:** `instance_id` (= name), `part_id`; `part_name`, `finish`,
`category` and `subassembly`, which your script reads from the part's row in
`design/legs/leg-components-detailed.csv` (fastener rows carry the bracketed name above);
`armor` false, `provisional` true, `motion_group` `shin`, `merge_group` `thruster_unit`
(`rings`: `calf_internal`), `withdrawal`, `owner` (LG-441, LG-451 → `LG-440__001`; bands → the
nozzle; LG-452, 453, 454 → the body; a fastener → the part under its head). Fasteners also
have `seat` and `axis` (out of the hole, = `withdrawal`).

## Axis

`w` = (0, -0.978148, -0.207912): backwards and 12° down. Seat centres, where w is 0: upper
(0, -0.865296, 4.025538), lower (0, -0.865296, 2.875538). In unit 1, `s` is +X and `t` is
(0, -0.207912, 0.978148), up. `r` is the radius from the w axis.

The unit goes into its seat along -w, with LG-441 already round the body: the ring slides on
over the bare body's rear, before the nozzle.

## Sizes

| Part | Dimensions | Comes off |
| --- | --- | --- |
| LG-451 body | Injector head r 0.200, w -0.320 to -0.165; cone to the chamber, r 0.318, w -0.100 to 0.045. Seat flange r 0.352, w 0.0515-0.0965, flat both sides. Behind it r ≤ 0.300, a waist r 0.262 at w 0.118-0.1275, joint flange r 0.290, w 0.1275-0.1395, socket r 0.206 from w 0.120. Valve land: flat at t 0.2149, \|s\| ≤ 0.110, w -0.305 to -0.150, four Ø0.0125 × 0.040 holes at s ±0.088, w -0.285, -0.185 | w |
| LG-452 nozzle | Spigot r 0.205, w 0.126-0.1405. Joint flange r 0.290, w 0.1405-0.1525. Throat r 0.210 at w 0.200, r 0.225 at 0.260, bell to r 0.316 at 0.520. Front band land r 0.322, w 0.530-0.590; rear band land r 0.356, w 0.610-0.670; lip r 0.385 at w 0.700. Open bore: r 0.185 at the throat, 0.300 at w 0.520, 0.309 at 0.595, 0.343 at 0.660, 0.373 at the exit. Wall ≥ 10 mm | w |
| LG-453 V-band half | Channel round both joint flanges: r 0.266-0.330, w 0.1185-0.1615, groove r 0.2905, w 0.1270-0.1530. Ears \|s\| to 0.372, t 0.006-0.020, w 0.1195-0.1605; holes at s ±0.350, w 0.140, seat t 0.020 | ±t |
| LG-454 valve block | Foot t 0.2155-0.235, \|s\| ≤ 0.108, w -0.300 to -0.170, four Ø0.014 holes, seats t 0.235. Body to t 0.283, \|s\| ≤ 0.062. In its top: two hose ports Ø0.034 × 0.020 at s ±0.032, w -0.260; igniter socket Ø0.024 × 0.020 at s 0, w -0.205 | t |
| LG-455-A, -B halves | 0.050 wide, 0.0295 thick: A r 0.3225, w 0.535-0.585; B r 0.3565, w 0.615-0.665. Ears 0.035 high, t 0.006-0.016, seat t 0.016; holes at s ±0.3685 (A), ±0.4025 (B), mid-width | ±t |
| LG-441 ring | The finished mesh from `cradle.blend`, changed only here: at its six holes (r 0.385, 30° from +X, then every 60°) add bosses Ø0.052 up to new seats at w 0.115, blended into the wall inside them. Fill and redrill Ø0.026. At most 4,500 triangles | w |

**Halves:** each covers t ≥ 0.006, with a Ø0.014 clearance hole in its +s ear and Ø0.0125 in
its -s ear. The second half is the same mesh turned 180° about w. So each joint has two
bolts, one from each side: +t at +s, -t at -s.

**Raised rings:** a rerunnable `src/raise_ring_bolts.py` does the ring change and later runs on
`cradle.blend`. In your appended copy, delete LG-441, H-24070__009…020 and W-24__061…072
first. The tall seats bring the heads into sight above the cradle's side columns, so don't
lower them; above w 0.115 they would stop the V-band closing.

Limits: ahead of the flange, nothing of the unit outside r 0.318. Behind it, nothing outside
r 0.340 before w 0.500, except the V-band's ears; nothing outside r 0.425 anywhere. Keep
Ø0.046 clear from each ring bolt's head straight back along w for 0.45: the tool goes there.

## Form

The tables give a profile; don't deliver plain turned shapes.

- **The bell is the main feature,** one smooth curve from throat to lip, no facets, no ribs.
  Outside is `K.Frame`; the lip, from w 0.670 to the exit, and the inside are `K.Bronze`,
  dark at the throat (`K.Gap`).
- **Chamber:** one raised belt, 0.030 wide, inside r 0.318, and a rounded shoulder down to the
  head. Six modelled screw heads on the head's front face.
- **V-band:** flat outer face with 10 mm bevels, `K.Steel`; ears grow from it through fillets.
- **Valve block:** machined, with one step and two port collars, not a plain box.
- Shade and wear with `skin()` as in `models/leg-3d03/src/knee_build.py` (copy it): edges of
  0.53 rad or more are sharp before the weighted normals, and long facets of round parts get
  no edge wear after `finish()`. Large edges break 8-10 mm, small ones 3-5.
  Revolved shapes 96 sides. Triangles at most: body 9,000, nozzle 12,000, others 3,000.

## Checks

`T="/opt/homebrew/bin/blender --background models/leg-3d03/thruster.blend --python models/tools"`;
`O=models/leg-3d03/output`. Both must pass:

1. `$T/fit_check.py -- --parts unit_1 unit_2 rings --context cradle shin stays spar drive cylinder_1 cylinder_2 knee calf_armour --skip paths --json $O/thruster-fit.json`
2. `$T/fit_check.py -- --parts LG-451__001 LG-452__001 LG-454__001 H-12040__027 H-12040__028 H-12040__029 H-12040__030 W-12__043 W-12__044 W-12__045 W-12__046 --travel 600 --sequence LG-454 LG-452 --skip contacts`
3. Your own script, no overlap at any 10 mm step:
   - each half moves 0.6 m along its `withdrawal`, its joint's bolts out, ring on;
   - each ring moves 0.5 m along w off the bare body;
   - each whole unit with its ring, ring bolts out, moves 1.5 m along w past everything but
     `calf_armour`, the other unit seated;
   - each ring bolt moves 0.45 m along w, and its Ø0.046 tool space is clear.
4. Bend the knee about (Y 0, Z 5.100), shin to the rear, 0-75° in 0.5° steps, cylinders
   following their eyes: no thigh or cylinder part touches a unit or ring.
5. Print every radius, hole centre and seat, measured from the mesh: within 0.5 mm.
   Once unit 1 and `rings` pass, save, write CHECKPOINT.md and go straight on to unit 2.
6. Before export, remap every `K.*.00n` material to its base `K.*`. Each must print PASS,
   with `P="--parts design/legs/leg-components-detailed.csv --subset --where"`:
   - `$T/blender_export.py -- --collection unit_1 --out $O/thruster-unit.glb --csv $O/thruster-triangles.csv $P subassembly=thruster-unit`
   - `$T/blender_export.py -- --collection rings --out $O/engine-rings.glb $P subassembly=thruster-cradle`

## Evidence

One montage per round, at most 1600 px, viewed once, lit so dark metal reads. Final six:
both units in the cradle, at the sheet's angle; one unit from the side; its pieces apart
along w; into the bell; valve block and ports; ring bolts from a walkway eye at
(1.95, -1.20, 3.50).

## Working rules

- Run Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`.
  Never poll.
- Rewrite `models/leg-3d03/work/CHECKPOINT.md` each round, at most 15 lines: files, results,
  next. At 180k context, write it and finish the round.
- If numbers conflict, change yours, form sizes first, and report it.
- End with at most 10 lines: files, checks, triangles, deviations.
