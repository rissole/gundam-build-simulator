# Run 23: the welded beams, six large box sections, channels and the rail the armour hangs on

**Plain test shapes with the numbers below passed the check for all six parts, one by one;** the export wasn't tried. Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_beams`. Size: about 15 steps.

A script made these six before. Three came out as plain boxes, on the others small equal frames in rows **read like the digits of a calculator.** Both are what this run is for. They are what a steel shop makes: rolled box sections and channels, welded up from plate, with end plates and doublers, and few, long, shallow fields. The player swings most of them in on a crane and walks round them.
**What touches where, on every copy:** `models/chest/work/chest_beams/seats.txt`. The facts show the first copy only; other copies stand turned round, so a seat may lie on both sides.

## Parts

| CH- | Part | Copies | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- |
| 111 | Leg post | 4 | 950 × 220 × 160, wall 20 | 2410 | Two rolled channels welded toe to toe: a seam bead down the middle of both wide sides |
| 202 | Header half | 2 | 1320 × 280 × 230, floor 30, sides 25 | 3500 | Welded trough: sides and end plate stand on the floor plate, fillet beads inside |
| 206 | Front rib post | 2, one mirrored | 1020 × 260 × 220, wall 30 | 2975 | Welded box post, thick at the knee: doubler plates at its foot, a field that narrows upwards |
| 221 | Beam channel | 1 | 3060 × 440 × 410, plates 30 | 3612 | The shoulders' main beam: a channel with stiffeners where webs stand behind it |
| 231 | Rail channel | 2 | 1950 × 295 × 240, floor 30, sides 25 | 3012 | Deep rolled channel, fields between its three pin places |
| 251 | Front rail half | 2, one upside down | 1730 × 160 × 160, solid | 3125 | Milled bar of I-section with a half lap; the armour's shoes ride on it |

All in `Frame`. Triangles are for one; 206 to 251 have a quarter more than the design's rule, which the coordinator has agreed to.

## The look

- **Calm.** One to three long fields a side, each of its own length, because a load comes in between them: at a bolt, a pin, a web behind the plate. **Never a grid, never a row of equal little frames, never two rows beside each other.** Leave 60 to 150 between fields.
- Fields 8 to 12 deep in plate, floor smaller all round by half the depth, corners cut by 35 to 60: eight-sided, long. 30 deep in the solid bar 251.
- **Welds:** a fillet bead is a three-sided strip 9 wide in an inner corner, its face a little hollow or flat; it ends short of bolts. A doubler is a plate 8 high with sloped edges, corners cut, its slope the bead. Nothing finer.
- The tried shapes below are the plain minimum. **Yours on top:** a second step in the largest fields, stiffeners that taper to the plate's edge, returns at the ends of beads, longer slopes where a field ends at a bolt.

## Numbers that passed, robot millimetres

`a to b` is the field at its mouth.

**111,** walls 20
- Both wide sides, X 1020 and 1180, 8 deep: Y 930 to 1070, Z 11610 to 12200, corners 45. On its floor the seam bead: Y 992 to 1008, Z 11626 to 12184, 4 high.
- Both narrow sides, Y 890 and 1110, 6 deep, X 1050 to 1150: Z 11480 to 11800, 11850 to 12080, then on Y 1110 only 12130 to 12205 (two screws and the spacer sit above), on Y 890 12130 to 12330. Nothing at X under 1050: the hook rods lie against it.
- `r.plain(111, 'the inside of a rolled box section', '-X +X')`: the bore's own wall is a flat of 180 that must stay. It is no leave to skip the fields outside.

**202,** open on top; the same on both long sides, because the second half stands turned
- Long sides, Y -1100 and -820: X 445 to 745 and 1015 to 1145, Z 12735 to 12895, 8 deep; under the splice screws X 40 to 250, Z 12722 to 12800, 5 deep; between the two rail bolts X 850 to 910, Z 12735 to 12895, 5 deep. The hole at X 350 keeps its ring.
- The same two inside, Z 12765 to 12900, 7 deep.
- Underneath, Z 12700, 10 deep, Y -1060 to -860: X 40 to 240, 290 to 740, 790 to 1062. From X 1079 the spine head lies on it.
- Floor inside, Z 12730: X 290 to 740 and 790 to 1075, Y -1050 to -870, 8 deep; X 45 to 240, Y -1040 to -880, 5 deep.
- End plate, X 1320, 8 deep: Y -1060 to -860, Z 12738 to 12892; inside, X 1295, 7 deep: Y -1045 to -875, Z 12765 to 12895.
- Fillet beads along both inner corners, 9 × 9, **X 262 to 1215:** further out they meet the rib's screws on the way in.

**206,** walls 30
- Front, Y 890, 12 deep, one field that narrows upwards: (X 1475, Z 13880), (1605, 13880), (1637, 13925), (1610, 14660), (1595, 14685), (1485, 14685), (1470, 14660), (1443, 13925).
- Back, Y 1110, 10 deep: X 1445 to 1635, Z 13895 to 14248, corners 28; X 1465 to 1615, Z 14352 to 14685. The two bolts at Z 13850 and 14300 stay in full metal.
- Sides, X 1410 and 1670, 12 deep, Y 935 to 1065: Z 13885 to 14270, and 14320 to 14610 (X 1410, two screws above) or to 14690 (X 1670).
- Doublers at the foot, on X 1410 and 1670 only: Y 912 to 1088, Z 13728 to 13845, 8 high. In front and behind the pin ends flush: nothing there.

**221,** the same on both halves; the numbers are for +X
- Inside stand webs at X 585 to 615 and 865 to 895: **the fields part there,** and stiffeners stand outside in the same places.
- Web, outside, Y -650, 10 deep, Z 14240 to 14560: X 50 to 560, 640 to 840, 920 to 1190, 1290 to 1400. Between the last two sits a magnet clip, X 1224 to 1256, Z 14386 to 14414. Stiffeners 30 wide, 8 high, Z 14205 to 14595, at X 0, 600, 880.
- Web, inside, Y -680, 7 deep, Z 14245 to 14555: X 60 to 570, 630 to 850, 910 to 1360.
- Top, Z 14620, 10 deep: X 530 to 1060, Y -1000 to -690. Under the top, Z 14590, 7 deep, Y -1020 to -715: X 472 to 572, 630 to 850, 910 to 1080; in the middle X -440 to 440, Y -765 to -700, 6 deep: the slot from above, Y -820 to -780, leaves 10 there, stay away from it.
- Bottom, Z 14180, 10 deep: X 290 to 565, Y -1015 to -830; X 640 to 815, 900 to 1215 and 1290 to 1395, Y -1015 to -690; in the middle X -230 to 230, Y -805 to -710, 8 deep. Magnet clips sit at X 450, 850 and 1250, Y -802 to -769.
- Inside the bottom, Z 14210, 7 deep, Y -1020 to -715: X 290 to 570, 630 to 850, 910 to 1360; in the middle X -230 to 230, Y -805 to -710.
- **Only the web's outside fields come before `broken`; every other field and the stiffeners after `r.holes`.** Their rims stay sharp, which saves about 500 triangles: 3372 of 3612 so. With all of them broken it is over.

**231**
- Sides, X 760 and 1000, 8 deep, Y -1300 to -1135: Z 12880 to 13580, 13660 to 14290, 14400 to 14610; at the foot Y -1248 to -1135, Z 12728 to 12842. Between them the three pins.
- The same sides inside, X 785 and 975, 6 deep, Y -1238 to -1148: Z 12728 to 12842, 12880 to 13580, 13660 to 14290; Y -1300 to -1148, Z 14425 to 14610. The rail blocks bear further out.
- Back, Y -1100, X 795 to 965, 10 deep: Z 12965 to 13580, 13660 to 14140. In its seats 6 deep: X 850 to 910, Z 12728 to 12912; X 785 to 855 and 905 to 975, each Z 14215 to 14350 and 14445 to 14600, because screw heads bear between them at X 880.
- Floor inside, Y -1130, X 803 to 957, 7 deep: Z 12880 to 13580, 13660 to 14140; 6 deep: 14215 to 14350, 14450 to 14590.
- Fillet beads along both inner corners, 9 × 9, Z 12704 to 14646.

**251**
- Front, Y 960, Z 14985 to 15095, 32 deep, slope 6: X 185 to 575, 705 to 1390; X 1440 to 1550, 14 deep.
- Back, Y 1120, the same height, 32 deep: X 185 to 540, 745 to 1262, 1328 to 1490; X 1527 to 1566, 8 deep: a screw stands 12 behind that face at X 1510.
- Lap, X -125 to 130, Z 15062 to 15100, 14 deep, on both sides.
- Top, Z 15120, and underneath, Z 14960, the same, since the other half hangs upside down: X 125 (underneath 180) to 540, Y 990 to 1090, 10 deep; X 580 to 700, Y 985 to 1028, 8 deep; X 1478 to 1560, Y 982 to 1062, 5 deep. **Where the shoes ride, X 750 to 1405, only one long groove,** Y 1008 to 1072, 6 deep.
- Lap's top X -55 to 55, Y 990 to 1090, 8 deep; its face, Z 15040, the same, 6 deep. Ends: X 1580, Y 990 to 1090, Z 14990 to 15090, 14 deep; X -150, Z 15060 to 15100, and X 150, Z 14980 to 15020, 5 deep.
- `r.plain(251, 'the floor of the notch is where the next frame is bolted on', '+Y')`.

## In this run

- **Order in each part,** 221 apart: `r.body(o)`, joins and fields, `broken(o, c)` from `curved.py`, `r.holes(o)` last. `broken` with 4 on all, 5 on 206.
- **Tools:** a field was `build(('hull', points), r.parts[o.name].at)` through three outlines, 15 outside the face, on it, and the floor's; `inset` and `clipped` from `curved.py` make them. Points in metres. `from curved import *` after `chest`.
- `r.relieve(111, 202, 221, 231, 251)`. Two `r.plain`, no `r.as_drawn`.
- Paint `K.Steel` the whole flat seats that another part lands on: 206's two ends, 111's two ends, 251's shoe lands. No more.
- **Order of parts:** 221, 202, 206, 111, 231, 251.

## Done

`r.finish(budgets={'CH-202': 3500, 'CH-206': 2975, 'CH-221': 3612, 'CH-231': 3012, 'CH-251': 3125})` prints PASS for all 6, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg`, `facts.txt` and `seats.txt` in `models/chest/work/chest_beams/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_beams`, then `run.py chest_beams look 221 202` to see parts large.
