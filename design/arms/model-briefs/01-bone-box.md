# Run 1: the arm bone's box

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open AGENTS.md skills, workshop state or other documents. RUN is `arms_bone_box`.

**What it is.** The upper arm's bone, 1.1 m of box beam with the shoulder's neck on top: the first thing the player builds on the arm, on trestles, one plate at a time. Nine numbers, eleven pieces. **They set the metal and the depth of every frame in the arm.**

**Look.** View once each: `design/arms/images/hero-rams.jpg` (upper arm and shoulder), `design/arms/images/arm-mix.jpg` (the approved mix), `models/boosters/output/boosters_thrust_forged.jpg` (accepted: this depth, these edges and wear). The bone shows between pauldron and shells, so it is dark forged structure, not armour.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 152 | Neck | 1 | Steel | 779 × 254 × 254 | 9 | 3000 | One turned forging, **shaped by cutting in only.** Radius 110 stays whole from Z −235 to −475: the neck plate slides down it and the mast's jaws grip Z −320 to −420. No groove on the round part: radius 70 is the ball's seat all along. **Form goes into the foot's underside, Z −495: the four fields `facts.txt` lists as room −Z, 10 to 12 deep,** then its corners and Y flanks. Leave the X flanks at (127, −50) and (−127, 50): a pin lies 1 under each. Key slot and thread end stay |
| 151 | Neck plate | 1 | Frame | 300 × 300 × 25 | 15 | 1620 | Forged plate, thick round the bore, fields on the open middle of each side only. **No field in the corners:** four M16 tips at (±100, ±100) end 3.5 under the top face, the M10s and pins about 8. Tabs crisp |
| 153 | Rear plate | 1 | Frame | 1100 × 300 × 16 | 47 | 3000 | Outer face Y −150: a raised rail down both edges and cross ribs at the inner ribs' heights, fields between. Keep fields off the eight pin bores (X ±90 to ±150, Y −142, Z −580, −820, −1080, −1380): they lie 4 under both faces. **Inner face: no field over the four M12 tips at X 28 and 112, Z −760 and −880, 2.5 under it. Flat and full at Z −700 to −550, X ±60: the cart's pad bears there** |
| 156 | Inner side plate | 1 | Frame | 1100 × 284 × 20 | 41 | 3000 | The same family, fields 5 to 7 deep outside, a boss left round each hole. The M10 edge taps (Y 108 to 134, Z −530, −700, −980, −1150, −1400) have 7 over them outside and 3 inside: no field over them on either face. **Inner face: fields to 7, none over the two M12 tips at Y 30 and −66, Z −1468, 0.5 under it** |
| 157 | Outer side plate | 1 | Frame | 1100 × 284 × 20 | 59 | 3400 | As 156, but the bracket ring's seat, radius 200 to 260 round Y 0, Z −1070, stays a flat machined face, and so does the junction box's, Y ±95, Z −905 to −1055. **Inner face: no field over the nine M12 tips** (eight for the ring, one for the lug at Y −92, Z −1468), 0.5 under it, **nor the four M8 tips** at Y ±78, Z −936 and −1024, 4.5 under it |
| 158 | Front plate | 1 | Frame | 1100 × 300 × 16 | 43 | 3000 | As 153 without the pad. Its edge rails run under ten M10 heads at X ±138 (the five heights of 156's taps): full height there. Inner face: the same four M12 tips as 153's. Keep clear the grommet at X −50, Z −600 and the clips at Z −690 and −930 |
| 154 | Rib | 3 | Frame | 300 × 300 × 16 | 1 | 1200 | A web round the Ø160 passage: rim, thinned web, four tabs left exact |
| 155 | Foot rib | 1 | Frame | 300 × 300 × 35 | 33 | 1920 | The thick one: pockets 10 to 14 deep from the top, strictly between screws and pins. Metal over them: lug screws 9, flange screws 11.5, the M10s (Y 60, X 110 to 150; X 60, Y 110 to 150) 12.5, the pins at (100, 100) and (−100, −100) 14.5: no pocket over any |
| 159 | Foot flange | 1 | Frame | 500 × 500 × 30 | 31 | 3000 | A forged square foot: four corners cored from above between the bosses, a hub round the passage. 5 is left over the corner M10s: no coring there. **Underside Z −1580 flat; rear edge Y −250 a solid bar, whole over X ±55, that rolls on the cart** |

## Datums and faces that must not move

- Ball centre X 0, Y 0, Z 0. Box outside X ±150, Y ±150, Z −450 to −1550. Foot Z −1550 to −1580, X and Y ±250.
- Passage Ø160 through 154, 155 and 159; Ø80 through the neck.
- Foot: eight M16 on radius 210 from 22.5° every 45°, 30 deep from below. Four M10, 25 deep, on radius 322 at 131.5°, 138.5°, 311.5° and 318.5°.
- Tabs fill slots in all four walls. Slot walls, tabs and the strips beside them stay as drawn.
- Seats, orange in `start.jpg`: lugs 160 and 161 grip the box's corners at Z −1454 to −1546, lifting lugs 169 at X 0 to 148, Z −742 to −898 front and rear, the bracket ring 170 on 157 at Z −810 to −1330. `facts.txt` samples a face on a coarse grid: where it differs by a few centimetres, these numbers are right. Its "room" doesn't know the screw tips under a face: the table does.
- Motors pass 25 to 30 beside the box. Nothing stands out more than 6 past the drawn faces, and nothing between Z −1250 and −1550.
- **Walls:** 16 thick takes 5 on a face, never on both at one place; 20 thick takes 7. Under 2.5 deep counts as nothing. 153, 156, 157 and 158 need form on their inner faces too, or the bare-flat check refuses them. No wall under 6. No hole, tab or piece is added, moved, merged or left out.

## In this run

- **Relieve:** 151, 155, 159. **Paint `K.Steel`:** the ring's seat on 157, the underside of 159, the neck plate's bore. **`r.plain(153, 'the cart pad bears here', '-Y')`** and `r.plain(159, 'the roll ring bolts here', '-Z')` are allowed. No `r.as_drawn`.
- **Order:** 157, look at it; then 156, 153, 158 with the same helpers; then 159, 155, 154, 151, 152.
- **Budget:** triangles as listed, use 60 to 90%. **Export at most 1400 KB** (23,140 triangles at 60 bytes).

## Rounds and evidence

`start.jpg` and `facts.txt` are in `models/arms/work/arms_bone_box/`. Each round: `python3 models/arms/src/run.py arms_bone_box`. At most two full rounds, a third only for a failed hard check. View `output/arms_bone_box.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_bone_box look 157 159 152`.

**Pass:** the runner prints PASS for all nine, and `python3 models/arms/src/accept.py arms_bone_box 1400` prints PASS.

**Stop and report** when two numbers here or in `facts.txt` contradict each other, a check still fails after round three, the context passes 180k, or a fix needs a file other than `models/arms/src/arms_bone_box.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines.
