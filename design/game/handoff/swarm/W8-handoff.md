# W8 handoff: homes for the chest's last 39 pieces, the floor hoist and the trestles

Branch `swarm/W8`, from 5785d128. This page is the settled design and the brief for whoever builds it. "Done" below says what exists.

## Why not the plan's row on edge
The lifting eyes (`swarm/R1`, `design/torso/chest/parts/eyes.csv`) are on each part's top face as it is built in. A plate on end can't hang plumb from them, so **every crane piece lies or stands the way it is lifted, one level, open above.** Hoist pieces have an open front and the clear height below. Trolley pieces stand on edge in open slots. The floor was measured in the running game (`tools/layout_limits_report.gd`, fresh and `right_leg_build`): chest stand x -8.85 to -5.15, z 26.62 to 28.83; core z 30.65 to 32.44; backpack x -10.50 to -5.75, z 34.94 to 38.85.

## Places
Sizes are the models' (x, y, z as in `chest-parts.json`); a turn of 90 degrees about y is allowed, no other for crane pieces. Gaps 0.10 or more between pieces, 0.12 between groups. Undersides 0.15 to 0.45 up on cradles.

**Row A, crane, x -11.9 to -2.6, z 33.19 to 34.18** (0.75 to core and backpack):
- North line, 0.46 deep: CH-221 (long side along x, its open back up, two cradles at most 1.4 apart so two straps 2.0 apart go round it) | CH-227 x2 | CH-101 x2 | CH-102 x2 | CH-211.
- South line, 0.43 deep: CH-356 | CH-131 x4 | CH-132 x2 | CH-205-L, -R | CH-206-L, -R | CH-231 x2 upright | CH-202 x2.
- CH-227, 101 and 102: the pair is stacked on bearers, piece 001 on top.

**Rack B, two racks, both ending at z 25.87** (0.75 to the chest stand). Settled after the first build run, against the measured floor:
- **B1, hoist and hands, x -7.5 to -4.6, z 24.42 to 25.87**, open to the north (-z), where nothing stands before z 22.21 (the hoist needs 2.01: chassis 1.26 and a walkway). Hoist bay 1.3 wide: CH-107 x2 stacked at the bottom, CH-363 above, nothing over it. Then eight slots at least 0.13 clear, 1.45 deep: CH-367-L, -R (hoist, upright on the long edge, open above), CH-105 x2, CH-137 x2, CH-134, CH-364 (trolley, by hand).
- Walkway 0.97 between the two.
- **B2, crane, x -11.9 to -8.47, z 24.27 to 25.87** (1.09 to the shin stock): CH-354 with CH-127 behind it (0.91 + 0.10 + 0.53), then CH-355 with CH-241-L and -R behind it (0.88 + 0.10 + 0.26 + 0.10 + 0.26); 0.12 between the groups.
- **Hoist, clear height over a piece:** two eyes 0.67 and lift 0.08; one eye 0.52. Hook 0.40 to 2.75, 0.90 in front of its chassis, arm 0.10 wide.

**Homes on the floor:**
- Floor hoist: x -4.11, z 25.32, turn 0 (hook to -z), parked against B1's east end, beside the pieces it lifts. It covers x -4.56 to -3.66, z 23.71 to 25.93: .04 from B1, .79 or more from everything else. The row `floor_hoist` in the layout is `swarm/FH1`'s (`author_workshop_blockout.py`): set `FLOOR_HOIST = [-4.11, 25.32, 0]` there (it has the old -4.2, 14.8). This branch adds no second row.
- Trestles: row `chest_trestles`: middles (-6.2, 13.75) and (-6.2, 14.45), beams along x, each 1.0 x 0.6 x 1.0 high; the two timbers across both, at x -6.45 and -5.95, z 14.1, y 1.0; the four shoes on the lower beams. Models are on R1 (`models/rigs/chest-trestles`).

## Islands and gaps
The limits only go down, and no rack, hoist or trestle gets an allowance. The room is earned at the leg stock: the six leg members stood on twelve loose posts and counted ten islands (four of them brackets of the shins) and nine narrow gaps. They now stand on one floor frame, as the thigh plates do (`_leg_stock_frame`, drawn as `rack_ties`, sinks stand by stand with its load); no member moved, so every crane trip is as it was.

| Fresh boot | Islands | Narrow gaps |
|---|---|---|
| Before | 75 | 19 |
| Leg stock on its frame, measured | 66 | 10 |
| With row A, B1, B2 and the trestles, each free with .75 all round, and the hoist against B1: expected | 70 | 10 |

`tests/layout_limits.json` is lowered to what the finished branch measures (68 and the chest lift's 2). A part that waits on the open floor adds an island: FH1's `FLOOR_HOIST_READY` place for CH-222 goes when CH-222 stands on its shelf in aisle 6.

## Shelves in aisle 6 the hoist must reach into
Clear height above the piece: CH-201 .52, CH-204 .63, CH-222 .74, CH-251 .46 up to the top tier; CH-351, 352, 353 in slots 0.13 wide. Today 0.03 to 0.2 above, slots 0.086. R1's `CH7-handoff.md` corrects this table and which parts move between trolley, hoist and crane: read it first. Empty places in aisle 6 come first, no bay is added outside it.

## Done
- Floor measured, design settled. The leg stock's floor frame is built.

## Not proven
- Crane reach at x under -11; crane trips over the rows; stages after `right_leg_build`.
- The plan's booster rows BP, B0, B1, P0, P1 clash with the moved stands and the exit: to be planned again before the boosters, `plan.py`.

## Checkpoint: first build run (no code written)

Stopped at the context limit after reading. Start here.

### Settled by the lead
- **Coordinates:** Rack B above replaces the first run's proposal. The hoist's rack can't be the western one: stock reaches z 23.18 at x -9.6 to -8.4.
- **Islands:** see "Islands and gaps". No allowance for racks, hoist or trestles.
- **Next, one fresh worker each, in this order:** (a) `tools/chest_racks.py`, the layout rows, the 27 numbers on the card sheet (`author_lettering.py`, reimport), `KEEP_CLEAR`; (b) `scripts/chest_racks.gd` and its hook in `part_storage.gd`; (c) `tests/chest_racks_test.gd` and the runs; (d) aisle 6's shelf heights, once R1's `CH7-handoff.md` is there; (e) the four pictures, the checklist section, a reviewer.

### Coordinates that don't fit
- **Rack B's depth.** CH-367 is 1.43 long and CH-134 1.44, in a 1.10 rack. B2's two top bands side by side with CH-127 need 1.25. Proposed: B at z 24.42 to 25.87 (1.45). The chest stand keeps .75; 2.22 m plus the 1.0 aisle stays in front.
- **B1's x.** Left shin stock (fresh boot) reaches z 22.48 at x -10.82 to -10.18, where a 2.25 hoist in front of B1 would stand. Proposed: B1 x -11.9 to -9.0, hoist bay at its west end. The hoist at the CH-367 slots may still overlap it by about .3: not checked.

### Found for the build
- Card sheet: `assets/lettering/chest.png` and `regions.json` hold none of the 27 floor numbers. Extend `tools/author_lettering.py`, regenerate, reimport.
- Cards need their own MultiMesh per rack: joined to `storage.cards["chest"]`, the batch spans the hall and its 14 m `visibility_range_end` (from the batch middle) would likely hide them.
- Bins: `storage._new_bin(parent,kind,"chest",at,false)`; a bin is offered only from its +Z side, so turn north-facing bins by PI. Name the next copy to be taken `ShelfPart` and move it down the places as the count drops; other copies are siblings. Hook it where `part_storage.refresh` sets `prop.visible`. The outline is a child of the mesh and follows it.
- `chest-parts.json` still gives CH-354 and CH-355 to the hoist (this page and R1's eyes table say crane). B2 can satisfy both: nothing over them, middles within .85 of the front.
- Every hoist piece here has two eyes: .67 plus .08 lift above it.
- Turns: CH-107, CH-363, CH-354 yaw 90 (long side along x). CH-105, CH-137, CH-134 are flat as built: on the long edge, length along z. CH-364 is already upright: yaw 90.
- The crane code clamps nothing; travel follows runways x -12.5 to 25.3 and z -8 to 38. Row A from x -11.9 is inside; the columns at x -12.5 are at z 19 and 37, clear of it.
- Row A's and rack B's ground is empty in the fresh and `right_leg_build` measures apart from the shin and fork stock in front of B.
