# Run 3b: the shoulder motor's inside

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open other documents. RUN is `arms_motor_core`.

**What it is.** What the player stacks inside the shoulder motor: three twin gears on pillars, the stator and its six coils, the shaft, and a spring brake. Small parts, each picked up alone. Built three times per arm from one mesh set.

**Look.** View once each: `design/arms/images/hero-rams.jpg` (the motors at the shoulder), `design/arms/parts/motor-together.jpg`, `models/boosters/output/boosters_thrust_forged.jpg` (metal: this depth, these edges and wear).

**Motor axes, not the arm's.** Millimetres. **Z runs along the motor: the fixed eye's ball at 0, the rod end at higher Z.** X is along the two pins, +Y the lead's side. The brake is at low Z (168 to 193), then stator (214 to 268), gears (281 to 317).

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 108 | Twin gear | 9 | Chrome | 41 × 41 × 32 | 0 | 1800 | 36 teeth (Z 284.5 to 295.5) and 18 (to 316.5) on one bore Ø13.6, centre X 26. **Teeth and bore exact.** Big wheel: a web pocket 3.5 deep in each face, between radius 11 and 16 from its own axis; hub and rim stay |
| 109 | Pillar | 9 | Steel | 36 × 14 × 14 | 0 | 480 | Turned spacer, Ø14, bore Ø6, Z 281 to 317.5, centre X 18, Y 31.2. Collars 6 long at both ends, waist Ø10.5 between, radiused. End faces exact |
| 112 | Stator core | 3 | Frame | 93 × 93 × 54 | 6 | 2400 | Glued sheets: ring R46.6/R38, Z 214 to 254, six teeth inward, three feet to 268. Six long weld channels on the rim, 2.5 deep, 10 wide, one behind each tooth (0, 60 ... 300°). Sheet lines: grooves 1.2 deep, 1.5 wide, every 6 along Z. Teeth and inside exact |
| 113 | Coil | 18 | Copper | 55 × 24 × 10 | 1 | 400 | Box X 26.5 to 36.5, Y ±12.2, Z 206.5 to 261.5, round its tooth slot (exact). Round off the two end turns (Z beyond 214 and 254) to R4; winding grooves 1 deep every 4 across the +X face and flanks. **Nothing past the box** |
| 115 | Motor shaft | 3 | Chrome | 124 × 20 × 20 | 0 | 1000 | **As drawn:** bearing seats, magnet seat and 12-tooth end exact. Round steps at 24 sides or more |
| 120 | Brake hub | 3 | Steel | 16 × 14 × 6 | 1 | 340 | **As drawn:** six drive flats, bore, two faces |
| 121 | Brake disc | 3 | Ochre | 68 × 68 × 5 | 1 | 700 | Lined disc R34, Z 187.5 to 192.8, hex bore exact. Six radial slots in each face, 3 wide, 1.2 deep, from radius 16 out, splitting the lining into pads; turn the faces' slots 30° apart |
| 122 | Brake plate | 3 | Steel | 89 × 89 × 4 | 3 | 760 | Armature R44.5, Z 183.2 to 187.3. Six rim notches 2.5 deep, 8 wide, at 0, 60 ... 300° (holes at 90, 210, 330°; springs at 30, 150, 270°). A ring 1.5 deep, radius 16 to 32, in the -Z face |
| 123 | Brake pot | 3 | Frame | 89 × 89 × 15 | 11 | 1800 | Iron cup R44.5, Z 167.5 to 182.2; coil groove opens +Z, floor at 171.5. Flutes 3 deep on the rim at 0, 60 ... 300°, between spring and screw holes. Back face: a ring 5 deep, radius 10 to 18; **at most 1.5 behind the coil groove** (radius 20 to 33) |
| 124 | Brake coil | 3 | Copper | 65 × 65 × 10 | 0 | 640 | Ring R32.5/R20.5, Z 171.7 to 181.8, in resin. +Z face: three ring grooves 1 deep, 2 wide, crossed by four tape slots. Both diameters exact |

## Datums and faces that must not move

- The motor axis is X 0, Y 0. Gear axes on radius 26, pillars on radius 36.
- Gear teeth, bores, bearing seats, the hex drive, and every face that rubs or stacks stay exact.
- Brake stack: pot, coil, plate, disc and rear plate sit 0.2 to 1 apart. **Nothing stands out past the drawn faces on any part here;** all form is cut in.

## Edges

One 45° facet, 0.5 to 1: the outer rims of 121, 122, 123, 112 and the pillar's collars. **Square:** gear teeth (108, 115), the stator's inner teeth, the hub.

## In this run

- **`r.relieve(112, 121, 124)`:** their fitted faces need the grooves; keep 35% of each seat touching.
- Paint `K.Steel`: the friction face of 123 at Z 182.2 (the whole face).
- **`r.as_drawn(115, 'a hardened shaft, ground for bearings and magnets')`, `r.as_drawn(120, 'a hex driver, every face working')`.** No `r.plain`.
- **Order:** 112, look at it; 123, 122, 121, 124; then 113, 108, 109; then 120, 115.
- **Budget:** triangles as listed, use 60 to 90%. Coil and gear stand 18 and 9 times: spend nothing extra on them. **Export at most 620 KB** (10,330 triangles at 60 bytes).

## Rounds and evidence

`start.jpg` and `facts.txt` are in `models/arms/work/arms_motor_core/`. Each round: `python3 models/arms/src/run.py arms_motor_core`. At most two full rounds, a third only for a failed hard check. View `output/arms_motor_core.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_motor_core look 108 112 113`.

**Pass:** the runner prints PASS for all ten, and `python3 models/arms/src/accept.py arms_motor_core 620` prints PASS.

**Stop and report** when two numbers here or in `facts.txt` contradict each other, a check still fails after round three, the context passes 180k, or a fix needs a file other than `models/arms/src/arms_motor_core.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines.

## Installed contacts

AR-108 takes 3,000 to preserve both tooth profiles and the bush. Use the listed 480 for the pillar bore on AR-109, 2,400 for the stator feet and tube seat on AR-112, and 1,800 for the fluted cup around the winding on AR-123. Keep the file limit above.
