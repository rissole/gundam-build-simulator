# Brief 1: shin beam and calf stays

This brief is self-contained. Don't open AGENTS.md skills, workshop state or
other docs unless named here. Work from the repository root. Size: M, about 60
steps, at most 2 render-compare-fix rounds.

Model the left leg's shin and the four stays that carry the calf armour.
The calf plates, the knee and their fasteners are finished and fixed:
your parts must fit them. Never edit them.

## Files

- Fixed neighbours: `models/leg-3d02/leg-3d02.blend`. Append, never
  save it. Collections, names kept: `calf_armour`, `knee`,
  `calf_context`, `context`; from `thigh_armour` only the two fasteners below.
- In `calf_context`, the object named `LG-100.…` is the old shin beam: use it for
  proportion, then exclude it. `LG-440.…` there and both `LG-346.…` in `context`
  are placeholders; ignore their overlap with the beam. Never reshape the beam
  around them.
- In `context`, `LG-100-L | upper receiver only` is the finished upper end
  of the shin (barrel, bearing bores, two stop faces, kneecap bracket land).
  **Keep that geometry unchanged:** union the copied solids with the box, then
  recut the four kneecap holes, which the box refills.
- Look: `design/legs/images/lg01-structure-v3.jpg` (view once). The sheet decides
  form; the tables decide size.
- Kit: `models/kit/kit.blend` (materials `K.*`, `Bolt M24`, `Washer M24`).
  `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and
  `COLOR_0` masks.
- New: `models/leg-3d03/shin.blend`. Collection `shin` holds the beam and a child
  collection `stays` with the other 20 objects. Scripts go in
  `models/leg-3d03/src/`.

## Parts

Leg-local metres: +X inner, +Y front, +Z up. Ankle Z 1.000, knee axis Z 5.100.
"±X" means one on each side. Hole depths are from the face.

| instance_id | part_name | finish | subassembly |
| --- | --- | --- | --- |
| LG-100-L__001 | Structural shin beam with integral transport pads | gunmetal | shin-frame |
| LG-482-L__001 | Calf outer shell stay | gunmetal | calf-armor |
| LG-483-L__001 | Calf inner shell stay | gunmetal | calf-armor |
| LG-480__001 (−X), LG-480__002 (+X) | Shin front plate stay | gunmetal | calf-armor |
| H-24090__021…028 | M24x90 bolt (calf and shin stay feet) | steel | calf-armor |
| W-24__053…060 | M24 washer (calf and shin stay feet) | steel | calf-armor |

Bolts and washers: 021/022 and 053/054 on LG-482-L, 023/024 and 055/056 on
LG-483-L, 025/026 and 057/058 on LG-480__001, 027/028 and 059/060 on
LG-480__002, lower one first. Reuse one mesh per family, copied from
`thigh_armour`'s `H-24090__001` and `W-24__001`: 4 mm washer, and the shank
reaches 86 mm below the washer seat.

**Extras on every object:** `instance_id` (= name), `part_id`, `part_name`,
`finish`, `subassembly`, `category` (`structure`; fasteners `hardware`), `armor`
false, `provisional` true (LG-100-L false), `motion_group` `shin`, `merge_group`
`shin_frame`, `withdrawal` (beam +Z, LG-482-L −X, LG-483-L +X, LG-480 +Y).
Stays: `owner` `LG-100-L__001`. Fasteners: `owner`
(their stay), `seat`, `axis` (out of the hole), `withdrawal` = `axis`.

## Shin beam LG-100-L

Fabricated beam, open machined pockets, 5–12 mm edge breaks. One closed solid.

| Feature | Dimensions |
| --- | --- |
| Ankle flange | 0.540 X × 0.440 Y, Z 1.380–1.410. Four Ø0.038 holes at (±0.200, ±0.150). Key pocket 0.182 X × 0.102 Y through the flange at its centre |
| Lower beam | 0.300 X × 0.200 Y, Z 1.410–2.100. Keep 0.080 X × 0.120 Y open above each flange hole, Z 1.410–2.050, for the socket |
| Main box | Flares to 0.640 X × 0.620 Y by Z 2.420, constant to Z 4.680, back to 0.480 X × 0.300 Y by Z 4.920. Keep the front flat at Y 0.100 for \|X\| ≤ 0.090 up to Z 2.180: a crane magnet sits there |
| Limits | \|X\| ≤ 0.450 and −0.350 ≤ Y ≤ 0.350, except the pad lugs. Above Z 4.500 stay inside the old beam plus the copied upper end |
| Pad lugs, ±X | Same block and strut as the old beam: \|X\| 0.665–0.800, Y ±0.170, Z 2.660–2.940; steel face at \|X\| 0.800, Y ±0.140, Z 2.690–2.910. Outer (−X) only: blind bore Ø0.100 × 0.065 at (−0.800, 0, 2.800) along X |
| Kneecap bracket land | Face Y 0.326, from the copied upper end. Four Ø0.026 holes at X ±0.163, Z 4.550 and 4.718, to Y 0.268 |
| Front stay lands | Faces Y 0.350, \|X\| 0.290–0.450, Z 3.04–3.41. Two holes each, Ø0.0245 × 0.050, at (±0.3648, 3.138) and (±0.3732, 3.312) in X, Z |
| Side stay lands | Faces X ±0.450, Y −0.140…+0.060, Z 3.33–3.67. Two holes each, Ø0.0245 × 0.050, at Y −0.040, Z 3.413 and 3.587 |
| Cradle lands | Rear faces Y −0.350, \|X\| 0.160–0.330, Z 2.70–3.06 and 3.85–4.21. Eight holes Ø0.0365 × 0.060 at X ±0.240, Z 2.776, 2.976, 3.926, 4.126 |
| Knee cylinder lands | Flat faces X ±0.450, Y −0.320…−0.060, Z 4.10–4.46. No holes: they are drilled in a later run |
| Socket land | Flat face X +0.150, Y −0.069…+0.031, Z 1.480–1.590. Four Ø0.0125 × 0.025 holes at Y −0.049 and +0.011, Z 1.495 and 1.565 |
| Harness clamp lands | Ø0.060 faces, one Ø0.0125 × 0.025 hole each: facing −Y at (+0.100, −0.100, 1.640) and (+0.100, −0.100, 1.980); facing +X at (+0.450, −0.260, 3.000) and (+0.450, −0.260, 3.800) |

Lands are `K.Steel`, the rest `K.Frame`. Drop the old beam's front and side
armour arms and its ankle electrical sleeve; these parts replace them.

## Front stays LG-480 ×2

One casting, symmetric about its own long plane, placed twice: the centreline runs from (±0.322, 2.245) to (±0.416, 4.205) in
X, Z, a 2.75° lean.

- **Receivers:** Ø0.120 bosses, front face Y 0.5435, axis Y, at both ends of that
  line. Ø0.037 hole right through: the plate's M36 screws reach Y 0.433.
- **Foot:** 46 mm thick, back face Y 0.350, on the front land above. Ø0.026
  holes on the centreline at the land's hole positions; washer seats Y 0.396,
  axis +Y.
- **Post:** at most 0.150 wide, Y 0.430–0.535. Cut a 0.080 × 0.300 window over
  the foot so a wrench reaches both bolts straight from +Y.

## Side stays LG-482-L (−X) and LG-483-L (+X)

LG-483-L is the exact mirror of LG-482-L in X. One casting each: a post, two
arms, a foot and two rests. Values are |X|.

- **Receivers:** four Ø0.120 bosses, axis X, Ø0.037 hole right through.
  Outer face |X| 0.798 at Z 2.427, and 0.8495 at Z 4.166; each at Y −0.810 and
  +0.035. The screws reach 111 mm behind those faces.
- **Foot:** 46 mm thick, |X| 0.450–0.496, on the side land above, inside Y
  −0.130…+0.050, Z 3.34–3.66. Ø0.026 holes at Y −0.040, Z 3.413 and 3.587;
  washer seats |X| 0.496, axis out of the leg. Keep Ø0.060 clear outward from
  each. Join foot and post forward of Y −0.190 until |X| ≥ 0.640.
- **Post:** Y −0.300…−0.205, Z 2.367–4.226. |X| 0.640–0.740 below Z 2.50 and
  0.640–0.790 above. It must stay in that Y band: the shell's side hatch opens
  behind it, and the holder's pad corridor passes in front.
- **Lower arm:** Z 2.367–2.487, |X| 0.650–0.750, Y −0.870…+0.095.
- **Upper arm:** Z 4.030–4.160, |X| 0.650–0.815, Y −0.870…+0.095. Nothing above
  Z 4.170 between Y −0.640 and −0.360: a knee pin comes out there.
- **Rests:** two fingers that carry the shell's front lip while it is loose.
  Tops face +Y at Y 0.3385, `K.Steel`, outer edge chamfered 5 mm so the lip
  slides on: |X| 0.780–0.810 × Z 3.16–3.24, and |X| 0.780–0.800 × Z 4.01–4.09.
  Their arms run forward from the post at |X| 0.700–0.795, clear of the foot
  bolts, and stop at Y 0.331.
- **Keep clear:** |Y| ≤ 0.200, Z 2.60–3.00 for all |X| > 0.450 (the leg holder
  grips there), and |X| < 0.620 behind Y −0.190 (engine cradle).

## Checks

Budgets: beam ≤ 30,000 triangles, each stay ≤ 3,500. Run the shared scripts; don't
read, copy or rewrite them. `B=/opt/homebrew/bin/blender`

1. Stays seat and come off with the plates removed; must pass:
   `$B --background models/leg-3d03/shin.blend --python models/tools/fit_check.py -- --parts stays --context LG-100-L__001 knee --sequence LG-482-L LG-483-L LG-480 --json models/leg-3d03/output/fit.json`
2. One short script of your own. With `calf_armour` in place, stays touch the
   plates only at the 12 receiver faces (contact: gap ≤ 0.5 mm, no overlap) and
   stay ≥ 8 mm away elsewhere (bosses 2 mm, rests 1 mm); all 12 plate screws lie
   inside their Ø0.037 holes. The beam is one closed solid and meets `knee` only
   where the copied upper end does.
3. Print every hole centre and land plane in the tables, measured from the mesh:
   within 0.5 mm. **Stopping point:** build the beam first. Once it passes this
   check, save, write CHECKPOINT.md and go on; the run can be split there.
4. Export, which also audits, must print PASS:
   `$B --background models/leg-3d03/shin.blend --python models/tools/blender_export.py -- --collection shin --out models/leg-3d03/output/shin-left.glb --csv models/leg-3d03/output/triangles.csv --parts design/legs/leg-components-detailed.csv --where subassembly=shin-frame,calf-armor --subset`

## Evidence

One contact sheet of at most 1600 px per round, viewed once. Final set, 6 views
in one montage: beam front three-quarter; beam rear three-quarter; stays fitted,
plates off, front three-quarter; the same from the rear; calf plates on with
LG-410-L removed; close-up of one side foot with both bolts.

## Working rules

- Run Blender in the foreground: start the exec call with
  `// @exec: {"yield_time_ms": 600000}`. Chain a render and its check in one
  command. Never poll a background job.
- Trim output (`| tail -20`). Don't re-read your scripts. Write code only for
  geometry and check 2.
- Keep `models/leg-3d03/work/CHECKPOINT.md`, at most 15 lines, rewritten at each
  round end and before long renders: saved files, what passed with numbers, what
  is next. At 180k context, write it and finish the round.
- If two numbers here conflict, keep the finished plates and knee fitting,
  change the shin or stay, and report it.
- Stop after the deliverable. End with at most 10 lines: files, check results,
  triangle counts, deviations.
