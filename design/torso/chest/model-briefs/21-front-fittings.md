# Run 21: the front's fittings, five small parts the player hangs, locks and closes the armour with

**Plain test shapes with the numbers below passed for all five parts, export and all.** Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_front_fittings`. Size: about 12 steps.

The whole front of the chest hangs by four **rail hooks** on a rail; a soft shoe under each arm rides on it, a plug sits in the drop. Forty **cams** lock the armour plates: the player pushes each through lug and frame and gives it a quarter turn. The hatch's hooks catch the two **strikers;** its arm and its gear swing in the two **hinge lugs** on the tunnel's roof, and the **rain bar** covers the gap above it. Screws and pins are pieces of their own.
**Where they go,** view once: `design/torso/chest/parts/front-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 907 | Rail hook | 4 | Steel | 140 × 410 × 160 | 1930 | Machined hook: an I-section arm, a drop with a barrel for the plug |
| 918-A | Cam | 40 | Ochre | 67 × 48 × 48 | 560 | Quarter-turn fastener: a thumb bar across a round head |
| 919-F | Hatch striker | 2 | Ochre | 70 × 88 × 43 | 1000 | Welded striker: a round bar held in two eyes, a gusset behind each |
| 920 | Hinge lug | 2, one mirrored | Steel | 140 × 294 × 64 | 1500 | Forged fork: a plate with a window, a tall rib along each arm into its eye |
| 919-H | Rain bar | 1 | Steel | 800 × 100 × 100 | 1690 | Thick tube with a gutter along its top and turned ends |

## Numbers that passed, robot millimetres

A pocket is `x, y, z` at its mouth; its floor is smaller by 4 all round.

**907**
- Both sides of the arm, X 800 and 940, 8 deep: Y 955 to 1112 and 1126 to 1288, Z 15137 to 15173. The rib between them stays.
- Drop, Y 890 and Y 940, 8 deep: X 811 to 846 and 894 to 929, from Z 15052 up to 15146 in front, to 15122 on the rail's side. What stays in the middle is the plug's barrel: its bore, radius 19, leaves 6 in front, so **nothing is sunk there.** Round it.
- Drop's lower corners cut off, 30 wide and 30 high.
- Under the arm, Z 15130: a pocket 8 deep, X 853 to 887, Y 1136 to 1284, between the screws; the cable's slot from above ends at Z 15153.5. Its nose cut back underneath from (Y 1270, Z 15130) to (Y 1300, Z 15150).
- Shoe's seat, X 810 to 930, Y 960 to 1120, Z 15130: only its middle may go, 4 deep, X 846 to 894, Y 972 to 1108. Without that it is a bare flat of 106.

**918-A,** drawn along X; all other copies follow it.
- Bar: Y 1973 to 1987, X 756 to 763; the head beside it is cut down to X 756, which leaves 5.
- One end of the bar bevelled, from (X 763, Z 12871) to (X 757, Z 12883), so that the eye sees which way it is turned. A small pit there cost 146 triangles.
- The shank and the head's back stay as they are. Yours: finger scallops round the head's rim, if the triangles last. Forty of these stand in the chest: 560 is the end.

**919-F**
- Gussets X 265 to 272 and 328 to 335: from (Y 1934, Z 12908) up to (Y 1978, Z 12930), foot at Z 12902. Longer ones broke the limit of 130% volume.
- Eyes: radius 11 round (Y 1985, Z 12935), X 265 to 272 and 328 to 335. The hatch's hooks pass at X 284 to 316, down to Z 12931: **nothing new between X 273 and 327 above Z 12915,** and the bar stays plain there.
- Front edge of the plate sloped from above, (Y 1905, Z 12903) to (Y 1913, Z 12910). Its corners seen from above stay: cutting them moves kept points of the sole.

**920,** the right one; the left is its mirror image by itself.
- Ribs X 421 to 433 and 547 to 559: top line (Y 1858, Z 14581), (Y 1945, Z 14594), (Y 2100, Z 14606), foot at Z 14570 on the plate, 14580 at the eye. They run into the eye, which is round, radius 24 about (Y 2120, Z 14600).
- Window through the plate X 462 to 518, Y 1922 to 1958. Without it the plate has a bare flat of 83 on both sides.
- Rear corners cut off, 18 × 20.
- **Between the arms, X 441 to 529, nothing new beyond Y 1975:** the hatch's arm and gear swing there. Beside X 420 the hinge pin stands 2 away: nothing outside that face.

**919-H**
- Gutter from end to end: 40 wide at Z 14650, 28 wide on its floor at Z 14640.
- Ends: turned down to radius 45 over the last 28, X ±372 to ±400.
- Underneath it is flat at Z 14540, with the two screws at X ±250: nothing there.
- Yours: a groove or a second step beside each end, a broken inner mouth, a drip edge along its front.

## In this run

- **Order in each part:** `r.body(o)`, joins, pockets, `broken(o, c)` from `curved.py`, `r.holes(o)` last. `broken` with 3 on 907, 1 on 918-A, 1.5 on 919-F, 2 on 920 and 919-H; none of them tore.
- **Tools:** the pockets were `build(('hull', eight corners in metres), r.parts[o.name].at)` with `r.cut`, ribs and gussets the same with `r.join`; eyes `r.solid('rod', ...)`. `from curved import *` after `chest`.
- `r.relieve(907, '918-A', '919-F', 920)`. No `r.plain`, no `r.as_drawn`.
- No second finish on any of the five.
- **Where this run could stay a box:** 907's top beside the cable's slot (Y 890 to 1115 is free, behind that the shelf lies on it), 920's underside, 919-F's sole. Look at each.
- Yours on top of the numbers: round inner corners in 907's pockets, a weld bead at 919-F's gussets, a fillet where 920's ribs meet the plate.
- **Order of parts:** 907, 920, 918-A, 919-F, 919-H.

## Done

`r.finish(budgets={'CH-918-A': 560, 'CH-919-F': 1000, 'CH-920': 1500}, grow={'CH-919-F': .02, 'CH-920': .02})` prints PASS for all 5, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_front_fittings/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_front_fittings`, then `run.py chest_front_fittings look 907 920` to see parts large.
