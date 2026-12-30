# Run 8a: the wrist's twist drive

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open other documents. RUN is `arms_wrist_drive`.

**What it is.** The oil motor that twists the forearm's end: a stack of flat rings on one axis, from a Ø870 frame plate to a Ø510 gland, with a rotor, a vane and a dam inside. Seven numbers, seven pieces. The player builds it on the mast, ring by ring.

**Look.** View once each: `design/arms/images/arm-mix.jpg` (HAND panel: dark, stacked, round), `design/arms/parts/wrist-together.jpg` (what stacks on what; block-out only), `models/boosters/output/boosters_thrust_forged.jpg` (accepted metal, edges and wear).

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 461 | Twist plate | 1 | Frame | 870 × 870 × 20 | 32 | 6000 | Cast flange. **−Z face:** R 80 to 262 stays flat and exact (chamber roof, rotor and housing seats, two seal grooves). Sink R 262 to 410 by 5, leaving a boss R 20 round each M16 (R 400, every 30° from 0°). Rim: twelve scallops from R 435 in to R 420, 14° wide, centred on 15° + 30°; rim stays full from 172° to 188° (a clip on the frame touches it at 177°). **+Z face (relieved):** one ring pocket R 95 to 135, 6 deep; twelve sector pockets R 258 to 375, 6 deep, ribs 24 wide on the screw angles. **R 222 to 248 stays full: twelve M12 tips end 2 under +Z.** Full too round the two M6 and two dowel ends (4 under +Z) and the two ferrule bores |
| 463 | Vane housing | 1 | Frame | 510 × 510 × 40 | 13 | 3600 | Cast ring R 200 to 255. Both end faces seal and the bore is wiped by the vane: exact. Outer wall: twelve bays centred on 0° + 30° (between screws), 16° wide, Z −4302 to −4278, floor R 242, rounded corners. The full wall left at each screw reads as its bolt column |
| 465 | Oil divider | 1 | Frame | 58 × 58 × 40 | 5 | 800 | Machined dam along 225°, R 136 to 200, 18 wide. Top, bottom and both ends seal: exact. One pocket in each long flank, R 157 to 177 (between the screw counterbores), Z −4302 to −4278, **3 deep** |
| 466 | Rotor | 1 | Steel | 272 × 272 × 82 | 11 | 2300 | Turned titanium. Both outer diameters (R 136, R 116), the +Z face and the keyway are exact. Bore: recess to **R 86 from Z −4340 to −4282**, leaving a 12 land at each end (the cart's mandrel guides on them). Sleeve below the gland: a groove to R 112, Z −4348 to −4338. Tapped holes at R 100 limit both |
| 467 | Drive vane | 1 | Bronze | 68 × 68 × 40 | 1 | 720 | Vane along 45°, R 122 to 200, 18 wide; R 122 to 136 sits in the rotor's slot. Top, bottom and outer end seal: exact. One pocket in each flank, R 140 to 170, Z −4302 to −4278, **3 deep**. **R 175 to 195 stays flat: the stop dowels strike there** |
| 468 | Thrust liner | 1 | Bronze | 272 × 272 × 4 | 0 | 700 | R 116 to 136, 4 thick. Both faces and both diameters run on oil or sit in the gland's rebate. **As drawn** |
| 469 | Gland | 1 | Frame | 510 × 510 × 24 | 14 | 3700 | Cast ribbed cover. +Z face (Z −4310) is the chamber floor and the housing's seat: exact. **−Z face:** hub ring to R 140 round the seal's counterbore; twelve ribs 14 wide on 15° + 30°, each ending in a boss R 16 round its screw (R 235); bays between them R 140 to 246, **12 deep**, rounded corners; rim R 246 to 255 full |

All numbers are millimetres in arm axes. R is measured from the axis X 0, Y 0; angles run from +X towards +Y; +Z looks at the shoulder.

**Where `facts.txt` says "AR-478 Hand lead" sits in a ring groove or rebate, it is wrong:** R 216 to 222 and R 118 to 124 hold seals, R 136 by 4 holds the liner, R 125 by 7 holds the shaft seal.

## Datums and faces that must not move

- Axis X 0, Y 0. Plate Z −4270 to −4250, housing −4310 to −4270, gland −4334 to −4310, rotor −4352 to −4270.
- Bore R 80 through plate and rotor. Gland bore R 116 on the rotor's sleeve R 116.
- Screws: M16 on R 400. M12 on R 235 from 15° every 30°, through gland and housing into the plate. M12 on R 100 every 36° into the rotor's −Z end.
- The plate's +Z face seats on the frame's wrist seat AR-345. Relieved: lands 10 wide at its edges and round its holes.
- **Nothing stands out past a drawn face.** These parts turn and seal against each other.
- **Walls:** none under 6. The liner is 4 thick because it is drawn so: the shared page allows a wall that thin where the design is. Don't thicken or cut it. No hole or piece is added, moved, merged or left out.

## Edges

One 45° facet. The others are on seals and stay square.

| AR- | Break | Leave square |
| --- | --- | --- |
| 461 | 4 on both rim edges, 1.5 on both bore mouths | Groove edges |
| 463 | 4 on both outer edges | Both bore mouths: the vane's corners seal there |
| 469 | 4 on both outer edges | Edges of the +Z rebate |
| 466 | 1.5 on both bore mouths and the sleeve's −Z end | Both R 136 edges |
| 465, 467, 468 | Nothing | All: every edge seals |

## In this run

- **Relieve:** 461 only. **Paint `K.Steel`:** 461's −Z disc R 80 to 262 and its bore; 463's bore and both end faces; 469's +Z face. Whole faces, never patches.
- **`r.as_drawn(468, 'a thrust washer: every face runs on oil or seats')`.** No `r.plain`.
- **Order:** 461, look at it; then 469 and 463 with the same helpers; then 466, 465, 467, 468.
- **Budget:** triangles as listed, use 60 to 90% on 461, 463, 469. **Export at most 1100 KB** (18,300 triangles at 60 bytes).

## Rounds and evidence

`start.jpg` and `facts.txt` are in `models/arms/work/arms_wrist_drive/`; if missing, `python3 models/arms/src/run.py arms_wrist_drive start` makes them. Each round: `python3 models/arms/src/run.py arms_wrist_drive`. At most two full rounds, a third only for a failed hard check. View `output/arms_wrist_drive.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_wrist_drive look 461 463 469`.

**Pass:** the runner prints PASS for all seven, and `python3 models/arms/src/accept.py arms_wrist_drive 1100` prints PASS.

**Stop and report** when two numbers here or in `facts.txt` contradict each other, a check still fails after round three, the context passes 180k, or a fix needs a file other than `models/arms/src/arms_wrist_drive.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines.

## Installed contacts

Use the listed 6,000 for AR-461 and 3,700 for AR-469 instead of the generic plate limits. Retain the screw lands at all 32 cuts and the gland seal. Keep the file limit above.
