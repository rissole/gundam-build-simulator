# Run 3a: the shoulder motor's body

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open other documents. RUN is `arms_motor_body`.

**What it is.** The outside and frame of the shoulder motor: an electric screw jack between two ball eyes, built three times per arm. One mesh set serves all three.

**Look.** View once each: `design/arms/images/hero-rams.jpg` (the slim dark motors with bright rods at the shoulder), `design/arms/parts/motor-together.jpg`, `models/boosters/output/boosters_thrust_forged.jpg` (metal: this depth, these edges and wear).

**Motor axes, not the arm's.** Millimetres. **Z runs along the motor: the fixed eye's ball at 0, the rod eye's ball at 820** (run in). X is along the two pins. **+Y is the side with the cover strip, switches and lead**, -Y the guide key.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 126 | Motor tube | 3 | Frame | 184 × 100 × 100 | 7 | 1600 | Blackened steel tube, R50 outside, wall only 3: **never cut into it.** Cooling fins: six rings, 2.5 high (R52.5), 4 wide, every 14, from Z 218 to 300. Z 150 to 168 (pin) and 318 to 333.5 (six screw heads) stay R50 |
| 135 | Guide tube | 3 | Frame | 347 × 140 × 140 | 26 | 2800 | Extrusion, R70/R55. Full rings at Z 347 to 372 and 668 to 694 (M8 ends) and a mid band Z 515 to 525. Between, four long pockets turned to R63 (7 deep), leaving full spines: **+Y, \|X\| to 20** (strip groove, windows, wire), **-Y, \|X\| to 14** (key groove reaches R60.5; two sunk screws), ±X ribs \|Y\| to 7 |
| 142 | Nose | 3 | Frame | 140 × 140 × 44 | 9 | 1600 | Disc R70 (Z 694 to 706) and boss R38 (to 738). Scallop the disc rim to R64, about 36 wide, at 0, 90, 180 and 270°, between the four screws (45°). The nipple at X 50 and its flat stay. A 4 deep waist on the boss, Z 711 to 721. Bore mouth, seal groove and bush seat exact |
| 118 | Rear plate | 3 | Frame | 93 × 93 × 21 | 14 | 1800 | Face +Z (204): three curved pockets R14 to 30, 4 deep, between the feet. Face -Z (193): flat inside R34, the brake bears there; outside it, 3 deep arcs between the six holes. Rim R46.6 is the tube's fit |
| 110 | Gear plate | 3 | Frame | 93 × 93 × 13 | 18 | 2000 | Face -Z (268): three pockets R17 to 32, 5 deep, at 0, 120, 240° (three sunk screws are at 60, 180, 300°). Face +Z (281): pockets R16 to 27, 3 deep, at 60, 180, 300°, short of the pillars' seats (R29 to 43). Keep the pin spots at 0, 120, 240° flat |
| 128 | Fixed eye | 3 | Steel | 211 × 90 × 28 | 3 | 1800 | Forged eye, ring R45, 16 wide (X ±8). **The ball enters edge-on through two notches 62.4 wide (Z ±31.2) across the shaft, on the ±Y sides, radius 39.05, from the open face +X to the middle, then turns a quarter. Keep both notches and the round seat (Ø78, Ø76.3 at both faces) exactly.** Shank Ø28: waist to Ø22, Z 65 to 115, generous radii; two spanner flats 24 apart, Z 120 to 135; thread grooves 1 deep on the Ø24, Z 141 to 153 |
| 129 | Eye ball | 6 | Chrome | 78 × 78 × 78 | 3 | 900 | **As drawn:** Ø77.8 ball, flats 62 apart, Ø40 bore |
| 131 | Slide | 3 | Frame | 108 × 108 × 16 | 7 | 1400 | Disc R54. Kidney pockets R38 to 48, 4 deep, on both faces (nut and rod flanges reach R36). None within 12 of the key slot (-Y) or 10 of the magnet (+Y). Ring groove Z 371 to 377 and rim exact |
| 139 | Cover strip | 3 | Frame | 342 × 24 × 5 | 8 | 1000 | Outer face Y 72: three long pockets 2.5 deep, X ±7, at Z 362 to 396, 424 to 616, 644 to 676. Full pads round the screws (Z 410, 630). Ends rounded in the face's outline only |

## Datums and faces that must not move

- Both ball centres on the Z axis. Tube Z 150 to 333.5, guide tube 347 to 694, nose 694 to 738.
- Ball, eye seat, notches, bearing bores, the slide's rim and ring groove, the tube's inside, seal grooves and threads' outer diameters stay exact.
- The ends of 126, 135 and 142 and the rims of 118 and 110 are seats on neighbours.
- **The motor swings close past the arm bone and the other motors.** Nothing stands out past the drawn faces, except 126's fins (2.5).

## Edges

One 45° facet. 2 on the end rims of 135 and both rims of 142's disc and boss; 1.5 on 126's ends; 1 on the eye ring's outer rim, 110, 118, 131; 0.8 on the long outer edges of 139. **Square:** the eye's seat mouths and notches, the ball's flats, 139's inner edges (they sit in the groove).

## In this run

- **No relieve.** Paint `K.Steel`: 135's two end faces (whole face), 142's face at Z 738. **`r.as_drawn(129, 'a hardened ball, ground all over')`.** No `r.plain`.
- **Order:** 135, look at it; 142, 126, 139; then 128, 129; then 131, 118, 110.
- **Budget:** triangles as listed, use 60 to 90%. **Export at most 900 KB** (15,000 triangles at 60 bytes).

## Rounds and evidence

`start.jpg` and `facts.txt` are in `models/arms/work/arms_motor_body/`. Each round: `python3 models/arms/src/run.py arms_motor_body`. At most two full rounds, a third only for a failed hard check. View `output/arms_motor_body.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_motor_body look 128 135 126`.

**Pass:** the runner prints PASS for all nine, and `python3 models/arms/src/accept.py arms_motor_body 900` prints PASS.

**Stop and report** when two numbers here or in `facts.txt` contradict each other, a check still fails after round three, the context passes 180k, or a fix needs a file other than `models/arms/src/arms_motor_body.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines.
