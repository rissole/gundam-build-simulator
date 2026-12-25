# Run 17b: the belly's catch block and bolt, its spring drum, and the upper cover

**Plain test shapes with the numbers below passed** the check for 971, 972 and 978-B; 970-B had one fault, 1872 triangles for the 1750 tried, now raised to 1900 and not run again. Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_belly_catch`. Size: about 15 steps.

On each rail a square **bolt** slides through a **block** and snaps into a notch: the belly is locked. A flat spring, like the one in a tape measure, winds up on the bronze **drum** and pulls the belly up. The dark **upper cover** hides the leg above run 17's lower one.
**Where they go,** view once: `design/torso/chest/parts/belly-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 971 | Catch block | 2, one mirrored, *relieve* | Frame | 84 × 77 × 141 | 1050 | Cast bearing block: a rib from the shaft's lug down between two pockets |
| 972 | Catch bolt | 2 | Ochre | 12 × 71 × 12 | 450 | Machined square bolt: bevelled nose, a neck, a rounded eye |
| 970-B | Spring drum | 2, *relieve* | Bronze | 37 × 80 × 80 | 1900 | Turned and milled spool: five spokes, windows through which the spring shows, a slot for its end |
| 978-B | Upper cover skin | 2 | Frame | 547 × 1880 × 950 | 1720 | Pressed sheet like 978-A, rolled in along its top |

## Numbers that passed, robot millimetres

971 and 972 stand in the slanted frame `B(x, z, d) = (x, 1400-.375*(12200-z)-d, z)`; d is the depth in front of the rail.

**971.** The front is d 169, the back d 145; pockets get a floor 2 smaller all round.
- Front, floor at d 161: X 609 to 629, Z 11832 to 11916, and X 586 to 603, Z 11857 to 11916. Back, floor at d 150: X 604 to 638, Z 11858 to 11914.
- Rib under the lug, X 632 to 638, (Z, d): (11925, 167) (11925, 178.5) (11858, 171) (11858, 167).
- Groove for the leg of the shaft spring, which sits beside the lug: X 613.5 to 616.5, Z 11912 to 11938, 2.5 deep from d 169.
- Lug, X 630 to 666: its two front edges cut off, (Z, d): (11965, 199) (11952, 199) (11965, 185), and (11921, 199) (11934, 199) (11921, 185).
- Plate's corners cut off right through, (X, Z): (578, 11965) (600, 11965) (578, 11943), and (666, 11820) (654, 11820) (666, 11832).

**972.** Middle X 594.5, Z 11840; nose at d 127, tail at d 194.
- Nose bevelled on all four sides: from 4 off the middle at d 126 to 6 at d 130.
- Neck above and below, to 4.2 off the middle, d 172.5 to 176, running out at d 169.7 and 178.8. **Nothing between d 135 and 169:** there it slides in the block, and grooves moved kept points.
- Tail above and below: from 2.6 off the middle at d 195 to 7 at d 185, so the eye round the pin is rounded.

**970-B.** Axis along X at Y 1367.4, Z 12525; `Q(radius, angle)` round it; five of each, every 72 degrees.
- Pockets in both ends, 9 deep: corners Q(9.5, ±22), Q(20.5, ±31), floor .85 as large.
- Windows through both flanges, on the same angles: Q(31.4, ±17), Q(34.3, ±19), Q(34.3, 0). Closer to rim or barrel they eat the seat's land.
- Slot in the barrel for the spring's inner end, at angle 36, between two pockets: X 549 to 566, 2.4 wide, from radius 20 outwards.
- Both outer rims bevelled by .8 with a turned cone of 24 sides that crosses the rim, (X, radius): (538, 38.2) (542, 42.2) (538, 42.2); the other end mirrored. One that ended on the rim's own edges cost 320 triangles. No `broken`.

**978-B.** Outer face `X = 1480+(z-12300)*540/820`, sheet 6.0 thick, pressed **outwards** by 8, each swage back in by 5.
- **Its lid is drawn as a wedge,** 3.75 thick at X 1980 and nothing at its free edge, X 1700, Z 13250. There the check's ray slips through: "points inside its holes are filled", "new metal stands in H-06010". So first give the lid its thickness, one hull over it, Y -800.2 to 1080.2, (X, Z): (1699.8, 13250.3) (2019.9, 13220.3) (2019.9, 13213.8) (1699.8, 13243.8). At .8 less it was 5.7 thick, 6 is the least.
- Three fields, Y -765 to -256, -184 to 464, 536 to 1045, Z 12362 to 13085, corners .05: **the same three as on 978-A,** the two sheets hang one above the other. Two swages a field, 34 high, middles at Z 12603 and 12844, ends 48 short, corners .012.
- `models/chest/src/chest_belly.py` made 978-A: copy `press` and what it calls, and look at `def lower_cover`.

## In this run

- **A cut's tool never has an edge exactly in the face it cuts.** A pocket whose tool went 145 to 150 with a ring of corners at d 145, the face itself, left a film of no thickness over its mouth: closed, right volume, and on the sheet no pocket. Taper in one go from 6 outside to the floor. The check's word for it is "a bare flat" where you cut a pocket.
- **Order in each part:** `r.body(o)`, joins, cuts, `broken(o, c)`, `r.holes(o)` last. c: .0015 on 971 and 978-B, .0006 on 972, none on 970-B.
- `r.relieve(971, '970-B')`. No `r.plain`, no `r.as_drawn`, no second finish.
- **Where this run could stay a box:** 972's guided middle, 971's back and its sides, the lid of 978-B. Look at each.
- Yours on top: rounder pocket corners on 971, a long swage or a return along the lid's edge.

## Done

`r.finish(budgets={'CH-970-B': 1900})` prints PASS for all 4, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_belly_catch/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_belly_catch`, then `run.py chest_belly_catch look 971 970-B` to see parts large.
