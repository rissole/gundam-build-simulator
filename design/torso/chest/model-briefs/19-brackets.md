# Run 19: the shoulder's brackets, seven forgings between the cup, the box and three motors

**Plain test shapes with the numbers below passed for all seven parts, export and all.** Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_brackets`. Size: about 20 steps.

An arm of several tonnes hangs from a steel cup in the chest's shoulder. The **tongue head** pins that shoulder to the spine's beam, the **saddle** carries the cup's back. Under the cup the **C-bridge** reaches round it and holds three motors, each eye in a **clevis;** the **plug arm** holds a motor's plug, and **spine shoe** and **spine foot** are the two ends of the tube that props the bridge. All bolts and pins are pieces of their own.
**Where they go,** view once: `design/torso/chest/parts/sockets-apart.jpg`. The cup itself is run 6, not yours.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 805 | Saddle | 1 | Frame | 570 × 550 × 140 | 2530 | Heavy block hollowed to the cup's back. Its flat face (X 1.96) cored: a rib cross with four pockets, Y ±(.008 to .092), Z 14.180 to 14.402 and 14.418 to 14.640, **16 deep at most** (behind the hollow only 25 is left at Z 14.33); beside them two tall ones, Y ±(.178 to .262), Z 14.20 to 14.62, 35 deep, for the block is thick there. The strips at Y ±.12 stay: screws from above and below end in them |
| 801 | Tongue head | 1 | Frame | 440 × 170 × 140 | 1870 | Forged T-block. In each side of the tongue two pockets between the pins, Y −.838 to −.762, Z 14.292 to 14.378 and 14.422 to 14.508, 18 deep; its ends 12, its front (Y −.74) 10 deep inside a frame, better parted by a rib at every pin. The seat behind relieved by 4 |
| 834 | C-bridge | 1 | Frame | 992 × 439 × 234 | 3000 | C-shaped forging, I-section all along: see below |
| 835 | Clevis | 3 | Frame | 128 × 126 × 103 | 1800 | Fork for a motor's eye that leans to one side: two ears with full round ends on a thick foot, a radius between them; on each ear's outside a raised rim 3 high, radius 33 to 42 round the pin. Built anew: see below |
| 838 | Plug arm | 1 | Frame | 273 × 124 × 67 | 1500 | Slim forged arm to a round eye: a long pocket in both flat sides, 10 deep from t .572 and from .610, a −.367 to −.323, b .345 to .415; a thick collar at the eye |
| 831 | Spine shoe | 1 | Frame | 287 × 246 × 220 | 1780 | Forged foot: a base plate with four screws, a neck with pockets 12 deep in both sides and one 10 deep in its end (t −.135 to −.015, a −.612 to −.548), a rib between them that runs out into a gusset 12 thick to the plate's edge, a third gusset below, a round socket |
| 833 | Spine foot | 1 | Frame | 350 × 309 × 152 | 1780 | Forged elbow from a round stub to a flat foot: a waist after the stub, from 80 wide to 54, and a tapered rib along its back |

## Working on a slant

834, 835, 838, 833 and 831's neck stand on the arm's own line, 15° off the upright. `models/chest/src/curved.py` has what the test shapes were made with: read it (80 lines), then `from curved import *` after `chest`. `arm(t, a, b)` gives the robot place, metres from the ball's middle: t down the arm, a outwards, b forwards.
- **A slanted pocket:** `r.cut(o, build(('hull', [arm(t, a, b), ... 8 corners]), r.parts[o.name].at))`, its mouth 20 outside the part, its floor smaller by 4 each side. The same with `r.join` makes a gusset.
- **Round faces of 834:** `field(r, o, band, U, V, floor, top, slope)`, V in steps of 8°.

**834** in t, a, b (its arcs: t .610 to .670, radius .400 to .460):
- Arcs: a field outside (floor .446, top .48) and inside (floor .414, top .38), t .622 to .658, g 119 to 152 and 208 to 241, slope (.004, 1). The M16 holes on radius .430 run through the web between them: swell a boss round each.
- Middle block, back a −.575: four pockets 12 deep, b ±(.030 to .108), t .572 to .633 and .647 to .708; a rib cross stays, with the screws in it.
- Cheeks, outside b ±.120: a pocket 12 deep behind the bore, t .574 to .688, a −.565 to −.514. Their upper front corners cut back by 40, from (t .560, a −.450) to (t .605, a −.405).
- Ends, b ±.496: a pocket 10 deep, t .602 to .678, a −.187 to −.163.

**835:** breaking the block-out's edges tears it, so build it anew, edges broken by 2 as you go: `pushed(r, o, outline, from, to, .002, place)`, joined, `r.swap(o, mesh)` first, the rims last.
```python
ear = lambda u, v, y: (2.5385+u*K-v*S, y, 13.7611+u*S+v*K)              # round the pin
foot = lambda y, v, u: ear(u, v, y)
# foot plates, u -.075 to -.055:  y .408 to .498, v -.040 to .040   and   y .381 to .507, v -.035 to .035
# ears, y .381 to .397 and .491 to .507:  (-.0655, .035), (-.0655, -.035), then .045*(cos w, sin w) for w from -pi+g to pi-g in 20 steps, g = acos(.028284/.045)
```

**831** in t, a, b (its neck: t −.150 to 0, a −.625 to −.535, robot Y −.520 to −.325, which is b too): pockets t −.132 to −.081 and −.069 to −.018, b −.505 to −.340. Side gussets t −.081 to −.069, from the neck at b −.450 to a −.668 and −.492 at the plate; the lower one a −.586 to −.574, from b −.420 to t .066. **Break the edges before the gussets go on,** with edges of their own already broken: afterwards it tears.

**833:** with c, s of 219.6°, `at = lambda t, ra, x: arm(t, ra*c-x*s, ra*s+x*c)` runs along the elbow. Waist: x ±.0395 at ra .545 and .705, ±.027 from .580 to .670. Rib: t .605 to .618, ra .53 to .735, 20 wide at its foot and 12 on top.

## In this run

- **Order in each part:** `r.body(o)`, pockets, gussets, broken edges, `r.holes(o)` last.
- **Broken edges:** 4 on 805 and 834, 3 on 801, 831 and 833, 2 on 835 and 838.
- `r.relieve(801, 805, 831, 833, 834, 835, 838)`, 35% of every seat stays. 831's sole: 5 deep, t −.110 to .020, a −.660 to −.500. 805's hollow face, 835's sole and 834's pads stay whole.
- **One family:** the same pocket corner, the same rib of 12 to 16 and the same broken edge on all seven. They are forgings, so round the inner corners of pockets; the test's were sharp.
- **Where this run could stay a box:** 801's front and ends, 805's top and both sides seen from the front, 834's cheeks, 838's plain end, 833's flat underside. Look at each.
- **Room:** the third clevis fills the inside of 834's middle block between its cheeks: nothing goes in there. Motors swing in the clevises and heads of M16 and M12 want a spanner: nothing stands out near an eye or a screw.
- **Paint `K.Steel`:** the hollow face of 805, 834's three pads for the clevises (a −.155 at both ends, a −.535 inside), the sole of 835. Nothing else.
- None of the seven has corners that touch without being joined.
- **Order of parts:** 834, 835, 838, then 831 and 833, then 805 and 801.

## Done

`r.finish(budgets={'CH-834': 3000, 'CH-835': 1800, 'CH-838': 1500}, grow={'CH-831': .05})` prints PASS for all 7, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_brackets/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_brackets`, then `run.py chest_brackets look 834 805` to see parts large.
