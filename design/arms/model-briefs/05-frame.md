# Run 5: the forearm's frame

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open AGENTS.md skills, workshop state or other documents. RUN is `arms_frame`.

**What it is.** The forearm's skeleton: a forged eye on the elbow's lower axle, a heel block behind, two windowed rails, a cast valve bridge in front and a round seat for the wrist. The shells hide it later, but the player builds it in the open, on a cart, piece by piece, for twenty steps. Nine numbers, sixteen pieces.

**Look.** View once each: `design/arms/images/arm-mix.jpg` (the approved arm), `design/arms/parts/frame-together.jpg` (which part is where; plain solids), `models/arms/output/arms_bone_box.jpg` (this arm's own bone: same metal, same family), `models/boosters/output/boosters_thrust_forged.jpg` and `models/chest/output/chest_base_mounts.jpg` (accepted: this depth, these edges). A viewer must see from two metres how the load runs: **eye, web, step, rails, seat.** Ribs run from one bolted place to the next, never to nowhere, and never as a scatter of small slots.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 331 | Forearm eye | 1 | Frame | 780 × 690 × 340 | 50 | 6000 | One heavy forging, 0.2 t: a thick round eye, a tapered web, two square steps. The part of the run |
| 332 | Heel block | 1 | Frame | 370 × 340 × 72 | 40 | 3000 | A cast sole: flat outside, ribbed deep inside |
| 333-I | Inner rail | 1 | Frame | 455 × 435 × 80 | 50 | 4000 | A forged frame round a window: every bar an I-section |
| 333-O | Outer rail | 1 | Frame | 455 × 435 × 80 | 58 | 4600 | Its brother. Two cooler arms bolt on, so it has less outside. **Its own number, its own drawing** |
| 337 | Valve bridge | 1 | Frame | 500 × 370 × 71 | 63 | 7500 | A cast oil manifold: thin wall between thick bosses, **and the oil galleries stand as ribs from port to port, so a viewer can read where the oil runs** |
| 345 | Wrist seat | 1 | Frame | 870 × 870 × 40 | 42 | 7000 | A cast disc: rim with twelve bolt bosses, radial ribs, cored between |
| 346 | Cooler arm | 2 | Frame | 390 × 316 × 52 | 6 | 1620 | A light bracket: two pads joined by an I-section |
| 338 | Tray pilot | 4 | Ochre | 121 × 51 × 44 | 1 | 720 | A turned post with a hexagon and a thread |
| 340 | Oil socket | 4 | Steel | 61 × 57 × 53 | 2 | 740 | A hexagon union with a thread and a round mouth |

All numbers below are millimetres in arm axes. `|X|` means the same on both sides. **Z runs down the arm, so Z −3600 is lower than Z −3400.** A field's edges are given at its mouth: draft the walls 2 to 4 inwards, round its corners in plan by 12 to 18.

## Part by part

**331.** Axle along X at Y 200, Z −3250.

- *Roll.* **Radius 190 stays whole over |X| ≤ 85: the cart's rollers bear there.** Outside it turn it down with a 45° step, |X| 85 to 95, to radius 180, |X| 95 to 110, all the way round. Where that ring meets the web it may run on as an arc and make the upper edge of the web's pockets. Gears seat on both faces |X| 110, eight taps on radius 128: keep faces and bore, bore mouth broken by 3.
- *Web, both flanks |X| 110.* The great pocket, 40 to 45 deep, between the arc of radius 205 round the axle (the gear hides its top 58 later, knowingly), a rim 28 wide along the web's front and rear edge, and Z −3545. Two slanting ribs, 18 to 24 thick, spread from the eye to the step and stand to 4 under the flank.
- *Web, front and both rear slopes.* One long panel each, 12 deep, rim 26.
- *Upper step, |X| 160, Z −3560 to −3640.* A groove 10 deep, Z −3580 to −3622, Y −280 to 200. Front face Y 220: nothing, the web's foot stands in front of it.
- *Lower step, |X| 170, Z −3640 to −3840.* Two bays 28 deep, Z −3658 to −3745: Y −278 to −95 and −65 to 112. Nothing below Z −3745: the rails seat there. Front face Y 135: two or three bays 24 deep, |X| ≤ 130, Z −3660 to −3822, ribs in line with the web's.
- *Rear face Y −300 and underside Z −3840:* as drawn but for their edges. The cable track sits on the rear face.
- **Nothing on this part stands out past the drawing,** not by 1: the elbow's links turn round it. The check holds it to 0.5.

**332.** Outer face Y −300: the cart's pad bears on |X| ≤ 140, Z −3900 to −4200. **It stays one flat.** Inner face Y −228: cored 40 deep, |X| ≤ 130, Z −3912 to −4192, with ribs left standing: one across at mid height, and slanting ones from its middle to the four corners. A second bay left of the oil ports: X −130 to 25, Z −3855 to −3893, 36 deep. The block round the two ports, X 38 to 152, stays whole. Rail taps end at |X| 145.5: no core past |X| 130.

**333-I and 333-O.** The window is 205 × 244, Y −180 to 25, Z −3862 to −4106. Its walls stay, its mouths broken by 2.

| Field | Where | Deep | On |
| --- | --- | --- | --- |
| Outside, front bar | Y 38 to 121, Z −3878 to −4102 | 12 | both |
| Outside, rear bar | Y −240 to −193, Z −3878 to −4102 | 12 | both |
| Outside, top bar | Y −282 to 118, Z −3816 to −3842 | 12 | I only |
| Outside, bottom bar | Y −240 to 118, Z −4119 to −4195 | 12 | I only |
| Inside, front bar | Y 38 to 121, Z −3856 to −4194, one cross rib | 20 | both |
| Inside, bottom bar | Y −212 to 18, Z −4119 to −4195 | 14 | both |
| Rear face Y −300 | \|X\| 188 to 232, Z −3822 to −4194, two cross ribs | 12 | both |

- Outside is |X| 250, inside |X| 170. The screw tips hidden in the bars are counted: M16 at |X| 215 have 27 over them outside and 37 inside, M20 at |X| 210 have 30 both ways, up to Z −4171.
- Nothing in the band Z −3755 to −3805, on any face: the shells' hooks grip there. Nothing round the heads at Y −264. On 333-O nothing under the cooler arms: Y −221 to 95, Z −3809 to −3861 and −4118 to −4170.

**337.** Rear face Y 135, front face Y 206, 71 thick. All fields inside |X| 164.

- *The oil,* radius 7, centred on Y 165. Upright: X −138.6 from Z −3965 to the bottom, X −80 from −4050 to the bottom, X 125 from −3875 to −3965, X 65 from −3875 to −4050. Across: Z −3965 from X 125 to 250, Z −4050 from X 65 to 250.
- *Rear:* 20 deep from Z −3858 down, everywhere but for the galleries, which stay as full ribs 28 wide **that run on 16 past each gallery's end,** the bosses round the two pipe ports (X 65 and 125, Z −3875, radius 26), and a ring of radius 42 round the contact bore (X 0, Z −4143). Two or three plain ribs tie the ring to top and bottom.
- *Front:* 14 deep, Z −3858 to −4194. Bosses stay: radius 32 at the four sockets (−138.6, −3965), (−80, −4050), (125, −3965), (65, −4050), radius 60 round the contact block, the outer columns |X| over 164. Broad ribs join boss to boss.
- *Top Z −3840:* X −180 to 182, Y 152 to 190, 10 deep, one or two ribs. *Side X −250:* Y 150 to 191, Z −3856 to −4192, 8 deep, ribs between the screw heads. *Side X 250:* the same, but keep radius 32 round both pipe ports (Y 165, Z −3965 and −4050).

**345.** Top Z −4210, underside Z −4250, 40 thick. **All form goes in from the top, 14 deep.** Keep the rim whole outside radius 375: twelve M16 end 8 under its top face. Keep the seats of rails, heel and bridge, 6 beside them too: |X| 164 to 256 for Y −306 to 141, |X| ≤ 256 for Y 129 to 212, |X| ≤ 176 for Y −306 to −222.

- *Outside them:* two side fields (|X| over 262, |Y| ≤ 200), the front one (Y over 218, |X| ≤ 240) and the rear one (Y under −312, |X| ≤ 190), all out to radius 372, cut by radial ribs 20 to 26 wide that run to the M16 at every 30°.
- *Inside them:* X 104 to 158, Y −212 to 122; X −50 to 92, Y −214 to −106; X −66 to 92, Y 100 to 124; always outside radius 96, with one rib or two. **Left of the bore nothing:** two oil galleries run 13 under the face from Y 165 to −139.
- Underside: the wrist bolts on all over it. Flat, only the rim's edge and the bore's mouth broken.

**346.** Shape the one that is there, Z −3835 in its middle. Web, Y −76 to −50: both faces 6 deep between flanges 8 high, |z| ≤ 18 from the middle, X 306 to 584, with a slanting rib. A haunch of 20 × 20 in all four corners between web and pads. Pad backs X 250 and X 640: sink their middles 4 between the screws. **Face X 610 as drawn round Y −151 and 25: the taps end 4 under it.** Thin the pads' ends from 30 to 23: the cooler's pad over its last 14, the rail's over its last 9.

**338.** Along Y. Thread: Y 179 to 204, crests on radius 10, at least six turns, each groove 1.2 deep. Hexagon Y 206 to 250: both ends chamfered at 30° to a round. The bed sits on its end Y 250. Post radius 15 stays true from Y 262 to 292; undercut it to 14 over the first 6. Nose as drawn, its edges broken.

**340.** Along Y. Thread: Y 193 to 204, crests on radius 21, four turns, 1.2 deep. The packing sits over Y 206 to 209: plain there. Hexagon chamfered at 30° at both ends; towards the tray turn its last 9 to a round collar, radius 26.4. Mouth radius 11.2, broken by 1. Bore and its groove stay.

## In this run

- **Break the outer edges,** one clear 45° facet that catches the light. The runner measures it and names what is still square. 5 on 331's steps and web, 4 on 332, 333, 337 and the rim of 345, 2.5 on 346, 1.5 on the hexagons. On the solid, before the holes go back in: `r.body(o)` first, `r.holes(o)` last. Edges that another part covers aren't counted.
- **Relieve:** 331, 345, 346. **Paint `K.Steel`:** bore and gear faces of 331, bore of 345, backs of 346's pads.
- `r.plain(332, 'the cart pad bears here', '-Y')` and `r.plain(345, 'the wrist bolts on here', '-Z')` are allowed. No `r.as_drawn`.
- No wall under 6 on the large parts, 2 on 338 and 340. No hole, thread, tooth or piece is added, moved, merged or left out. Nothing stands out but the haunches of 346.
- **Order:** 331 and look at it; 333-O, then 333-I with the same helpers; 337; 345; 332; 346, 338, 340.
- **Budget:** triangles as listed, use 60 to 90%. **Export at most 2150 KB** (35,180 triangles at 60 bytes).

## Rounds and evidence

`start.jpg` and `facts.txt` are in `models/arms/work/arms_frame/`. Each round: `python3 models/arms/src/run.py arms_frame`. At most two full rounds, a third only for a failed hard check. View `output/arms_frame.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_frame look 331 333-O 337 345`.

**Pass:** the runner prints PASS for all nine, and `python3 models/arms/src/accept.py arms_frame 2150` prints PASS.

**Stop and report** when two numbers here or in `facts.txt` contradict each other, a check still fails after round three, the context passes 180k, or a fix needs a file other than `models/arms/src/arms_frame.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines.
