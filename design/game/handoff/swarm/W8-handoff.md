# W8 handoff: homes for the chest's last 39 pieces, the floor hoist and the trestles

Branch `swarm/W8`, from 5785d128. This page is the settled design and the brief for whoever builds it. "Done" below says what exists.

## Why not the plan's row on edge
The lifting eyes (`swarm/R1`, `design/torso/chest/parts/eyes.csv`) are on each part's top face as it is built in. A plate on end can't hang plumb from them, so **every crane piece lies or stands the way it is lifted, one level, open above.** Hoist pieces have an open front and the clear height below. Trolley pieces stand on edge in open slots. The floor was measured in the running game (`tools/layout_limits_report.gd`, fresh and `right_leg_build`): chest stand x -8.85 to -5.15, z 26.62 to 28.83; core z 30.65 to 32.44; backpack x -10.50 to -5.75, z 34.94 to 38.85.

## Places
Sizes are the models' (x, y, z as in `chest-parts.json`); a turn of 90 degrees about y is allowed, no other for crane pieces. Gaps 0.10 or more between pieces, 0.12 between groups. Undersides 0.15 to 0.45 up on cradles.

**Row A, crane, x -11.9 to -2.6, z 33.19 to 34.19** (0.75 to core and backpack):
- North line, 0.46 deep: CH-221 (long side along x, its open back up, two cradles at most 1.4 apart so two straps 2.0 apart go round it) | CH-227 x2 | CH-101 x2 | CH-102 x2 | CH-211.
- South line, 0.44 deep: CH-356 | CH-131 x4 | CH-132 x2 | CH-205-L, -R | CH-206-L, -R | CH-231 x2 upright | CH-202 x2.
- CH-227, 101 and 102: the pair is stacked on bearers, piece 001 on top.

**Rack B, z 24.77 to 25.87** (0.75 to the chest stand; 2.5 m in front, z 22.2 to 24.77, is the hoist's and is a walkway):
- B1, x -11.6 to -8.9, open to the north (-z). Hoist bay 1.3 wide: CH-107 x2 stacked at the bottom, CH-363 above, nothing over it. Then eight slots at least 0.13 clear: CH-367-L, -R (hoist, upright on the long edge, open above), CH-105 x2, CH-137 x2, CH-134, CH-364 (trolley, by hand).
- Walkway 1.0 or more.
- B2, x to -3.2, crane: CH-354 flat | CH-355 flat | CH-241-L and -R side by side with CH-127 beside them.
- **Hoist, clear height over a piece:** two eyes 0.67 and lift 0.08; one eye 0.52. Hook 0.40 to 2.75, 0.90 in front of its chassis, arm 0.10 wide.

**Homes on the floor:**
- Floor hoist: x -4.2, z 14.8, turn 0 (hook to -z). It covers x -4.65 to -3.75, z 13.19 to 15.41 and stays off the lift's ground (z to 13.0). The row `floor_hoist` in the layout is `swarm/FH1`'s (`author_workshop_blockout.py`, `floor_hoist()`): set `FLOOR_HOIST = [-4.2, 14.8, 0]` there. FH1's own value, z 13.6, stands in the lift's ground. This branch adds no second row.
- Trestles: row `chest_trestles`: middles (-6.2, 13.75) and (-6.2, 14.45), beams along x, each 1.0 x 0.6 x 1.0 high; the two timbers across both, at x -6.45 and -5.95, z 14.1, y 1.0; the four shoes on the lower beams. Models are on R1 (`models/rigs/chest-trestles`).

## Shelves in aisle 6 the hoist must reach into
Clear height above the piece: CH-201 .52, CH-204 .63, CH-222 .74, CH-251 .46 up to the top tier; CH-351, 352, 353 in slots 0.13 wide. Today 0.03 to 0.2 above, slots 0.086. R1's `CH7-handoff.md` corrects this table and which parts move between trolley, hoist and crane: read it first. Empty places in aisle 6 come first, no bay is added outside it.

## Done
- Floor measured, design settled. Nothing built.

## Not proven
- Crane reach at x under -11; crane trips over the rows; stages after `right_leg_build`.
- The plan's booster rows BP, B0, B1, P0, P1 clash with the moved stands and the exit: to be planned again before the boosters, `plan.py`.
