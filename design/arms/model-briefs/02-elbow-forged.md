# Run 2: the elbow's forgings

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open AGENTS.md skills, workshop state or other documents. RUN is `arms_elbow_forged`.

**What it is.** The joint everyone sees: a forked lower bone, two links with tails for the rams, four waisted drums with dark caps and four 36-tooth gears. Two axles 500 mm apart fold the arm to 140°. Five drawings, six numbers, fifteen pieces. **They set the look of every visible joint: rams, wrist and fingers follow them.**

**Look.** View once each: `design/arms/images/hero-rams.jpg` and `close-rams.jpg` (this elbow's build), `design/arms/images/arm-mix.jpg` (the approved mix, which rules: its drums and caps are dark all over, without the amber rings and toothed collars of the other two), `design/arms/parts/elbow-together.jpg` (which part is where), `models/arms/output/arms_bone_box.jpg` if it exists (the same family), else `models/boosters/output/boosters_thrust_forged.jpg`.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 252 | Forked lower bone | 1 | Frame | 1180 × 895 × 790 | 74 | 11140 | The arm's heaviest forging. A block with a square step to a deep blade, the blade's flanks pocketed 20 to 30 between a rim and slanting ribs where the metal is solid, **at most 10 over the cable passage** (Y ±80 down to Z −2380, and Y −360 to 0 round Z −2300, where 30 is all there is), a round eye with a turned face at the axle. The four ram ears grow out of the block on webs |
| 255 | Elbow link, -R and -L | 1 + 1 | Frame | 1127 × 864 × 270 | 6 | 6000 | One drawing, shape the right one. A forged side plate: two heavy eyes, a waist between, a tail that runs out to the ram's fork. I-section, both faces: fields to 15 a face in the 50 plate (X 180 to 230), to 19 in the 59 web (X 125 to 184). Leave bosses round the two guide taps (X 150, Y −585 and −445, 26 deep from Z −2944) |
| 259 | Elbow drum | 4 | Frame | 500 × 500 × 375 | 0 | 7120 | Turned: rim, coned flank, waist. One clear groove round the rim at X 526 to 532, 5 deep, lightening scallops in the flank that leave 12 of wall, a machined lip where the cap screws in |
| 261 | Drum cap | 4 | Frame | 360 × 360 × 75 | 0 | 1600 | A dark dished hub cap with a smooth band 15 wide for the strap wrench and a turned centre boss. No spanner holes |
| 254 | Elbow gear | 4 | Chrome | 526 × 526 × 60 | 16 | 6160 | Teeth exactly as drawn. Web thinned 8 to 12 from the X 170 face only, between hub and rim: the X 110 face seats on 252. Keep metal round the eight screw bosses |

## Datums and faces that must not move

- Upper axle along X at Y 200, Z −2750. Lower axle Y 200, Z −3250.
- 252: seat Z −1760 under the roll plate, X ±360 for Y −210 to 300 and X ±180 behind it to Y −400. The upper shells' saddles seat on X ±360 (Y −30 to 300, Z −1835 to −2060), on Y 300 (Z −1835 to −2036) and on the underside Z −2060 (|X| 256 to 360, Y −30 to 296). Eight tie-screw heads bear on Z −2060 at X ±153, Y −235, −100, 55 and 220. **All of that stays, and the step to the blade stays square, without a fillet.** The check guards only a third of the roll plate's and saddles' seats: cut nothing there. Blade X ±110, Y −360 to 300, Z −2060 to −2740, eye radius 190. Ram ears X ±245 to ±275 and ±365 to ±395, bore at Y −440, Z −1860. Cable passage Ø160 turns out behind the blade at Y −360, Z −2300: leave a rim round its mouth.
- 252's oil faces: dark valves at Y −400, Z −1830; ram taps at X ±145, Ø24, Z −1890 and −1970; mast sockets at Z −2000. Each keeps a flat boss.
- 255: ram fork bores at Y −680, Z −3020. The line guides hook over the web's top edge Z −2945, X 125 to 180, Y −600 to −570 and −460 to −430, with arms 1 off the X 125 face: edge and face stay as drawn there. The lane between them, X ±100, Y −570 to −460, Z −3010 to −3050, stays empty.
- 259: rim X 520 to 610, radius 250; whole lands at X 534 to 610, where the mast's shoes bear, so the groove lies outside that. **Waist radius 158 from X 235 to 475: the ram's gland passes it at full bend.** Inner face seats on the thrust washer, bore radius 80.
- 261: lip radius 125 by 25 deep, rim radius 180 from X 610 to 625, then a boss of radius 105 to X 660.
- 254: screw circle, bore, the X 110 face, and the X 170 face inside radius 110. The tooth that points down stays down.
- **Nothing here may stand out past the drawing,** not by 1 mm: these parts turn past each other and past rams, hoses and pauldron. The check holds it to 0.5, on 252 to 1.5. All form is cut in.
- **Walls:** none under 20 on 252 and 255, 12 on 259, 8 on 261 and 254. No hole, tooth or piece is added, moved, merged or left out.

## In this run

- **Relieve:** 252, 254, 255. **Paint `K.Steel`:** turned faces of the eyes on 252 and 255, bores of the ram ears, the lip and inner face of 259. The rest keeps its finish.
- `r.plain(261, 'a smooth cap the strap wrench holds', '+X')` is allowed. No `r.as_drawn`.
- **Break the outer edges**, one clear 45° facet that catches the light: run 1 left them square and was sent back. The runner measures it and names what is still square. Millimetres a side:
  - 252: 5 round the block's outlines at Z −1760 and Z −2060 and its uprights, 5 along the blade's four long edges, 4 round the eye, 3 on the ears. In the seats that facet is the only cut. The step to the blade stays square.
  - 255: 4 round eyes, waist and web, 3 on the tail's fork. Square: the web's top edge Z −2945, X 125 to 180, at Y −600 to −570 and −460 to −430.
  - 259: 2 at X 520 and X 610, so the land ends at 608. 261: 1.5 at X 625, 3 on the boss at X 660. 254: none, its rim is all teeth.
- **Order:** 255 and look; 252 with the same helpers; 259, 261, 254.
- **Budget:** triangles as listed, use 60 to 90%. **Export at most 2300 KB:** 32,020 triangles, the left link stored again makes 38,020, at 60 bytes. The plain solids of 252, 259 and 254 alone need 6,952, 4,442 and 3,840.

## Rounds and evidence

`start.jpg` and `facts.txt` are in `models/arms/work/arms_elbow_forged/`. Each round: `python3 models/arms/src/run.py arms_elbow_forged`. At most two full rounds, a third only for a failed hard check. View `output/arms_elbow_forged.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_elbow_forged look 252 255 259`.

**Pass:** the runner prints PASS for all, and `python3 models/arms/src/accept.py arms_elbow_forged 2300` prints PASS.

**Stop and report** when two numbers here or in `facts.txt` contradict each other, a check still fails after round three, the context passes 180k, or a fix needs a file other than `models/arms/src/arms_elbow_forged.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines.
