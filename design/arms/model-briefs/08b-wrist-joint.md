# Run 8b: the wrist's joint

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open other documents. RUN is `arms_wrist_joint`.

**What it is.** Below the twist drive: a forked spider for the two ram tops, a 1.1 m neck, a ball in a split socket, two feet for the ram bottoms, and the rubber boot over them. Seven numbers, ten pieces.

**Look.** View once each: `design/arms/images/arm-mix.jpg` (HAND panel: dark stacked rubber folds at the wrist), `design/arms/parts/wrist-together.jpg` (what stacks on what; block-out only), `models/boosters/output/boosters_thrust_forged.jpg` (accepted metal, edges and wear).

**First.** `python3 models/arms/src/run.py arms_wrist_joint start` makes `start.jpg` and `facts.txt` in `models/arms/work/arms_wrist_joint/`. **Stop and report if it fails on AR-472's guide slots, or if AR-480's folds are a single skin with no 3 mm wall.** Don't work round either.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 470 | Fork spider | 1 | Frame | 700 × 700 × 80 | 22 | 3600 | Forged. Disc R 80 to 220 (Z −4390 to −4352), clevis arms along +X and −Y. **+Z:** R 80 to 124 stays as the rotor's seat; step the disc outside it down 3 (arms stay full), then eight bays R 132 to 182, 12 deeper, ribs 16 wide on 22.5° + 45°. **−Z (relieved):** eight bays R 136 to 184, 5 deep; step the arms' faces down 3 outside R 224 so the disc stands as one seat. **Arms:** a pocket 12 deep in both faces, 232 to 325 out from the axis, 34 each side of the arm's centre line. **Cheeks:** cut the top corner at 340 out by 24 at 45°; a 6 deep pocket in each outer face, 362 to 398 out, Z −4378 to −4322. Full within R 36 of each pin |
| 471 | Hollow neck | 1 | Frame | 1105 × 440 × 440 | 16 | 4800 | Tube R 165 to 180 between flanges. **Tube:** eight long bays centred on 0° + 45°, 34° wide, floor R 172 (8 deep, wall 7), at Z −4440 to −4770, −4830 to −5130, −5190 to −5440. Two ring bands stand 5 proud (R 185) at Z −4770 to −4830 and −5130 to −5190. **Top flange, −Z:** eight pockets 8 deep, R 186 to 212, 20° wide, on 0° + 45°, between the screw heads |
| 472 | Wrist ball | 1 | Steel | 440 × 440 × 322 | 27 | 6000 | Ball R 122 about (0, 0, −5600), stem R 38, flange R 220 (Z −5800 to −5765). **Exact:** whole ball, both guide slots, mouth, stem (the socket's lip passes it). **Flange +Z:** eight bays R 52 to 138, 10 deep, between ribs 14 wide on 22.5° + 45°. R 166 to 194 stays full: the M16 taps end 5 under +Z. **−Z (relieved):** bays R 45 to 135, 12 deep, four ribs 14 wide |
| 473 | Socket half | 2 | Bronze | 310 × 155 × 121 | 6 | 2400 | Cast half ring R 104 to 155 (Z −5616 to −5495), sawn on X 0. Ball seat R 122.3, sawn faces, top face and key hole exact. **Outer wall:** two bays, centred ±45°, 24° wide, Z −5598 to −5510, floor R 141. Full within 30 of the key head at (155, 0, −5600) |
| 475 | Ram foot | 2 | Frame | 243 × 88 × 81 | 5 | 800 | Forged, drawn on +X. Base X 145 to 388, Y ±44, Z −5765 to −5739; web up to −5704; boss R 40 leaning 13° to the axis. **Underside:** pocket X 228 to 372, Y ±26, 16 deep. **Flanks:** a window each, 10 deep, X 245 to 368, from Z −5757 to 8 under the web's outline. **Sloped face:** pocket 8 deep, X 228 to 288, Y ±24. Cut both corners at X 145 by 12 at 45°. **Boss top:** ring recess 4 deep, R 22 to 34 about the stud. Base top X 145 to 205 stays full: screw taps end 4 under it |
| 477 | Upper pivot | 2 | Steel | 112 × 60 × 60 | 0 | 1200 | Turned pin along Y at X 440, Z −4350. Ø40, Y −52 to 52; head Ø60, Y −60 to −52. Y −52 to 34 exact: ram eye and cheeks ride it. **Thread** on Y 34 to 52: four square-cut rings 1.5 deep, 2 wide, pitch 4.5. A 2 deep turned dish R 18 in the head's face. **Add no socket:** none is drawn |
| 480 | Wrist boot | 1 | Rubber | See wrist.boot | 0 | 1500 | **As drawn.** Five 35 mm folds, shallow end runs, 3 mm wall. Use the closed moulded section and preserve the AR-747 bond. |

All numbers are millimetres in arm axes. R is measured from the axis X 0, Y 0; angles run from +X towards +Y; +Z looks at the shoulder. Pockets and bays get rounded corners.

**Where `facts.txt` says "AR-478 Hand lead" sits in the socket's round bore, it is the ball.** The check allows at least 1.6 times a part's block-out: the boot's is more than its listed figure, so keep it whole.

## Datums and faces that must not move

- Ball centre X 0, Y 0, Z −5600. Upper pins: (X 440, Z −4350) along Y, and (Y −440, Z −4350) along X. Fork gap 56.
- Screws: M12 on R 100 every 36° (spider to rotor). M12 on R 200 and M10 on R 139, both from 22.5° every 45°. M16 on R 180 the same angles. Guide keys along X at Z −5600.
- Ram stud boss: top centre (338.6, 0, −5692.6), tilted 13°.
- Seats, relieved ones with lands 10 wide at edges and round holes: the neck on the spider's −Z, the palm's plate on the ball flange's −Z. Feet sit on the flange's +Z, 145 to 220 out, 44 each side of +X and −Y.
- **The joint moves 45° each way.** 470, 472, 473, 475 and 477 gain nothing proud of a drawn face. 471 stands out only by its two bands.
- **Walls:** none under 6. The boot's 3 is drawn so: the shared page allows a wall that thin where the design is. Don't thicken or cut it. No hole or piece is added, moved, merged or left out.

## Edges

One 45° facet.

| AR- | Break | Leave square |
| --- | --- | --- |
| 470 | 4 round the disc, arms and cheeks; 1.5 on the bore | Pin bore mouths |
| 471 | 4 on both edges of the top flange and the lower end's outer edge; 1.5 on bore mouths | – |
| 472 | 5 round the flange rim, both faces | Ball, slots, mouth |
| 473 | 2.5 top and bottom of the outer wall, 1.5 on the two outer seam edges | All edges on the ball seat |
| 475 | 2.5 round base and web, 2 round the boss top | Screw mouths |
| 477 | 2.5 on the head's outer rim, 2 lead at the thread end | The cheek's seat under the head |
| 480 | Nothing | All: moulded rubber, 3 thick |

## In this run

- **Relieve:** 470, 472. **Paint `K.Steel`:** on 470 the rotor seat, the −Z disc face and the fork gap faces; on 471 both end faces and the bores. Whole faces.
- **`r.as_drawn(480, 'a moulded rubber bellows')`.** No `r.plain`.
- **Order:** 471, look at it; then 470 and 472; then 473, 475, 477, 480.
- **Budget:** triangles as listed, use 60 to 90% on 470 to 473. **Export at most 1500 KB** (25,000 triangles at 60 bytes).

## Rounds and evidence

Each round: `python3 models/arms/src/run.py arms_wrist_joint`. At most two full rounds, a third only for a failed hard check. View `output/arms_wrist_joint.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_wrist_joint look 470 471 472`.

**Pass:** the runner prints PASS for all seven, and `python3 models/arms/src/accept.py arms_wrist_joint 1500` prints PASS.

**Stop and report** when two numbers here or in `facts.txt` contradict each other, a check still fails after round three, the context passes 180k, or a fix needs a file other than `models/arms/src/arms_wrist_joint.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines.

## Installed contacts

Keep 4,800 on AR-471 and 6,000 on AR-472 for the guide and spherical contacts. Allocate 4,000 to AR-470 for the pin bores and clevis roots. AR-480 takes 6,000 for the current six folds. The 1,482 triangle trial cut into the ball and lost 551 contact points. The current boot section supersedes the five-fold description. Keep the file limit above.
