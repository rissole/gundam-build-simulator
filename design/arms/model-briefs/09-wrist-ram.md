# Run 9: the wrist ram

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open other documents. RUN is `arms_wrist_ram`.

**What it is.** One of the two oil rams that tip and bend the hand: a Ø240 barrel between a fork head with a ball eye and a chrome rod whose mushroom end two jaws join to a ball on the hand. The arm carries two from one mesh set.

**Look.** View once each: `design/arms/images/hero-rams.jpg` (dark barrels, bright rods), `design/arms/parts/wram-together.jpg`, `models/boosters/output/boosters_thrust_forged.jpg` (metal: this depth, these edges and wear).

**Ram axes, not the arm's.** Millimetres. **Z runs along the ram: the upper pin at 0, the hand's ball at 1010** (run in). The upper pin lies along Y. **-Y is the pin head's side** (port A, jaw B, the jaw screw heads), +Y the far side (port B, jaw A).

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 511 | Mushroom rod | 2 | Chrome | 830 × 64 × 64 | 0 | 1500 | **As drawn.** Ø64 sliding rod, Ø28 neck Z 895 to 924, Ø64 head to 942. Only thread grooves 1 deep on the Ø36 end, Z 112 to 124 |
| 512 | Short piston | 2 | Frame | 139 × 139 × 12 | 0 | 1800 | Six kidney pockets a face: -Z radius 36 to 56, 4 deep; +Z radius 38 to 56, 3.5 deep, turned 30°. Outer lands, seal grooves and bore exact |
| 515 | Drilled barrel | 2 | Frame | 524 × 240 × 240 | 27 | 6000 | Cast cylinder, bore Ø140. **Full Ø240 flanges Z 111 to 152 and 594 to 635** (M8 taps 34 deep; V blocks), a 6 wide, 3 deep groove round each. Between, turn down to Ø216 with 45° shoulders, leaving two Ø228 strap bands 24 wide at Z 250 and 490, and a rib \|X\| to 12 out to R118 along +Y over the Ø8 oil drilling (at Y 93) |
| 517 | Fork head | 2 | Frame | 240 × 240 × 151 | 29 | 5600 | Plate Ø240, Z 100 to 111; neck Ø28; eye R40, 32 wide. Face Z 100: four pockets 4.5 deep, radius 32 to 92, leaving spokes 36 wide at ±Y (ports at Y ±93, oil slot at -Y) and 16 wide at ±X. Flare the neck from Ø28 at Z 80 to Ø60 at Z 100. **A flat Ø32 land round each port.** Eye exact: its wall is 3 |
| 518 | Pivot race | 4 | Bronze | 74 × 74 × 16 | 1 | 900 | Spherical bore and Ø74 press fit exact. Outer face (Y -16): a ring groove 1.5 deep between radius 32.5 and 35 |
| 519 | Pivot ball | 2 | Chrome | 68 × 68 × 52 | 1 | 720 | **As drawn:** Ø68 ball, 52 across the flats, Ø40.4 bore |
| 526 | Wrist oil line | 4 | Rubber | 335 × 335 × 96 | 0 | 4000 | **As drawn:** four turns of Ø16 hose, a blank until cut |
| 527-A | Threaded jaw | 2 | Bronze | 125 × 120 × 60 | 7 | 2600 | Half stem R46 (Z 895 to 959), half socket R60 (to 1019.5). **Two turned waists:** stem to R42, Z 903 to 938; socket to R57.5, Z 965 to 990 (no deeper: B's front counterbores open there), with radiused ends. **Z 995 to 1019.5 stays a full R60 ring:** it holds the ball |
| 527-B | Counterbored jaw | 2 | Frame | 125 × 120 × 60 | 11 | 3000 | The same outside, so the two close into one round socket. Counterbores stay as drawn. Its dark finish beside A's bronze is meant |

## Datums and faces that must not move

- Upper ball centre 0, lower ball centre 1010. Barrel Z 111 to 635.
- **Jaws:** seat Ø100.1 about Z 1010, the lip 9.5 past the ball's middle (ends at Z 1019.5), split face Y 0, bores Ø28.2 and Ø64.2. The stud that leaves the mouth has a Ø20 neck and swings 66.7°, clearing the mouth by 0.73: add nothing there.
- **Jaws stay round. Nothing stands out past R60** (a rubber boot fold lies 0.4 away), nor past R120 on barrel and head.
- Sliding faces (rod, piston rim), sealing faces (both barrel ends and their 2 deep recesses), balls, race bores, threads' outer diameters stay exact.

## Edges

One 45° facet. 4 on the barrel's two end rims; 2.5 on the fork plate's rim; 2 on the jaws' stem end, socket end and step (outer circles only); 0.5 on the race's outer rim, 1 on the piston's faces inside the lands. **Square:** the jaws' mouth and split edges, the piston's lands and grooves, the eye, the races' meeting faces.

## In this run

- **No relieve.** Paint `K.Steel`: both end faces of 515, each whole.
- **`r.plain(517, 'the gasket seals on this face', '+Z')`.**
- **`r.as_drawn(511, 'a ground chrome rod and its head')`, `r.as_drawn(519, 'a ground ball')`, `r.as_drawn(526, 'hose cut from stock')`.**
- **Order:** 527-A and 527-B together with one helper, look; then 515, 517; then 512, 518; then 511. Leave 519 and 526 alone.
- **Budget:** triangles as listed, use 60 to 90% (the as drawn parts: whatever they are). **Export at most 1600 KB** (26,660 triangles at 60 bytes).

## Rounds and evidence

`start.jpg` and `facts.txt` are in `models/arms/work/arms_wrist_ram/`. Each round: `python3 models/arms/src/run.py arms_wrist_ram`. At most two full rounds, a third only for a failed hard check. View `output/arms_wrist_ram.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_wrist_ram look 527-A 515 517`.

**Pass:** the runner prints PASS for all nine, and `python3 models/arms/src/accept.py arms_wrist_ram 1600` prints PASS.

**Stop and report** when two numbers here or in `facts.txt` contradict each other, a check still fails after round three, the context passes 180k, or a fix needs a file other than `models/arms/src/arms_wrist_ram.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines.

## Installed contacts

Use the listed 6,000 on AR-515 to keep the drilled flanges and bore intact. Keep the file limit above.

Use 1,800 on AR-512 to retain the piston lands around the oil pockets and 5,600 on AR-517 for the through-eye, neck and screw seats. Narrow the AR-518 face groove to radii 32.6–33.4 mm to preserve the spherical wall and press contact. Put interior hose seams 0.24 mm toward the outgoing chord to bridge the outside of the bend without changing either end.
