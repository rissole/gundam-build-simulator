# Run 6: the shoulder socket, the cup that carries a whole arm

**Plain test shapes with the numbers below passed for all eight parts on this data.** Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_shoulder`. Size: about 25 steps.

A steel cup 0.93 m across, open downwards and outwards, holds the ball at the top of the arm. Four petals and a crown make its shell, a rim closes its mouth, bronze liners line it, two ring halves lock the ball in from below. The player builds it on the bench, lifts it in by crane, and later looks straight up into it. Its root and motor brackets are another run.
**Where they go,** view once: `design/torso/chest/parts/sockets-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 811 | Rim | 1 | Frame | 933 × 930 × 374 | 10000 | Forged ring, the strongest edge of the arm: a waist between two flanges, bosses swelling through it at the screws. `field(band)`, t −0.022 to 0.066, g 218.5 to 501.5 in steps of 4.5, floor 0.443, slope (.012, 1.5); then rods from t −0.027, 0.098 long: radius 0.026 at 0.434 from the axis at 22, 68, 112, 248, 292, 338°, radius 0.033 at 0.428 at 45, 135, 225, 315°. Give the bosses a foot that swells into the floor |
| 812 | Back petal | 1 | Frame | 613 × 470 × 284 | 4000 | Cast quarter that takes the arm's pull. The saddle covers most of its outside, so its form is above and beside it: `field(ball)` q 23 to 37, g 140 to 176 and 184 to 220, floor 0.412; a flute each side, q 44 to 79, g 136.8 to 141.8 and 218.2 to 223.2, floor 0.416, slope (1.5, .8) |
| 813 | Side petal | 3 | Frame | 602 × 470 × 372 | 3400 | Its lighter sisters: four fields with a rib cross between them and a raised boss round the one port. q 24 to 42 and 48 to 73, g 52 to 83 and 97 to 128, floor 0.412, slope (1.2, 2) |
| 814 | Crown | 1 | Frame | 260 × 258 × 125 | 3600 | Turned keystone: four scallops between the screw bosses (rods of radius 0.045 at 0.152 from the axis, at 45, 135, 225, 315°, t −0.440 to −0.414), a shallow dish round the middle hole (radius 0.028 to 0.075, t −0.440 to −0.420) |
| 822 | Crown button | 1 | Copper | 141 × 140 × 70 | 1200 | Bronze button: an oil groove cross in its hollow face, 8 wide, floor at 0.3472 from the ball's middle; a lead-in on its stub |
| 821 | Cup liner | 4 | Copper | 449 × 371 × 369 | 2600 | Bronze quarter shell 20 thick: two oil grooves in its hollow side, crossing, about 14 wide and 3 deep (floor 0.348), from q 30 to 80 while g runs from −1 to 91 and back; its back smooth |
| 841 | Ring half | 2 | Frame | 945 × 615 × 184 | 5200 | Half of the ring that carries the arm, forged like 811. Outside a waist: `field(band)`, t 0.105 to 0.225, g 32 to 172, floor 0.455, slope (.012, 1). Below, pockets between the bolt bosses: `field(disc)`, radius 0.292 to 0.452, g 27 to 41, 50 to 86, 94 to 130, 139 to 172, floor t 0.246, top 0.28, slope (.004, 1). A flat pad stays round the big hole |
| 842 | Ring liner | 2 | Copper | 702 × 457 × 148 | 2200 | Bronze half ring: one groove round its hollow side, t 0.143 to 0.157, g 8 to 172, floor 0.348 from the ball's middle |

## Working on a slant

All of it stands on the arm's own line, 15° off the upright. `models/chest/src/curved.py` has what the test shapes were made with: read it (80 lines), then `from curved import *` after `chest`.
- `arm(t, a, b)` gives the robot place: metres from the ball's middle, t down the arm. **841 and 842 hang on their peg in the design:** use `place=hung` for them, with the same t, a, b.
- `field(r, o, face, U, V, floor, top, slope, place)` is a cutter over a round face: face `ball(q, g, d)`, `band(t, g, d)` or `disc(ra, g, t)`; U and V are lists from `steps(from, to, step)`. Steps of 7 to 9°, 4.5° on 811; `top` just outside the part, 0.45 on the shell and 0.48 on 811, 0.50 on 841. Cut the part with it: `r.cut(o, field(...))`.
- A groove on a hollow ball face takes a face function of your own: radius d, with `top` 0.33 inside the ball.
- `rings` makes a closed solid from outlines, `broken(o, .004)` breaks all outward edges and says so where it can't.
- The shell runs from radius 366 to 430, the liners from 345 to 365.

## In this run

- **Order in each part:** `r.body(o)`, fields, bosses, broken edges, `r.holes(o)` last. On 821, 822 and 842 break the edges **before** the grooves.
- **Broken edges:** 4 on 811, 812, 813 and 841, 2 on 814, 821 and 842, 1.5 on 822.
- **Form only on faces nobody touches.** The saddle lies on 812, and passes 811, from 145 to 217°: 811 stays whole from 141.5 to 218.5°. All that is red or orange on the start sheet stays; no `r.relieve` in this run.
- **The hollow side stays true,** for the ball and the liners run there, and the check doesn't know the ball: 811, 812, 813 inside, both sides of 821, the inside of 842. Only the grooves go in.
- **It must read as forged, not as sheet:** from a few metres a step under 10 deep isn't seen, and a shallow fold on a big round face vanishes under smooth shading. Fields 18 deep with walls as steep as the slopes above, 811's waist 22.
- **One family:** the ribs of neighbouring petals meet at the rim and at the crown.
- **Joints:** where two parts meet, no edge wider than 4. `r.run_through` knows only level edges, so it doesn't help on this slant.
- **Touching corners:** none of the eight has corners that touch without being joined. 841 has pairs of points 0.006 to 0.025 apart along its steps at Y 407 and 472: if an edge tears there, merge doubles by 0.00005 right after `r.body`; that was tried and stays closed.
- `r.together(841, 'the halves close round the ball')`; `r.as_drawn(821, 'oil grooves')` and `r.as_drawn(842, 'oil grooves')`, for grooves are only 2 to 4% of them.
- **Paint `K.Steel`:** both end faces of 811, the lands of the petals against rim, crown and each other, the joints of 841. Nothing else; bronze stays bronze.
- **Room:** three motors and the armour pass close by. If the check refuses a boss, sink the field round it instead.
- **Order of parts:** 813 and 812, then 811 and 814 against them; 841, 842, 821, 822.

## Done

`r.finish(budgets={'CH-811': 10000, 'CH-812': 4000, 'CH-813': 3400, 'CH-814': 3600, 'CH-822': 1200, 'CH-821': 2600, 'CH-841': 5200, 'CH-842': 2200})` prints PASS for all 8, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_shoulder/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_shoulder`, then `run.py chest_shoulder look 811 812` to see parts large.
