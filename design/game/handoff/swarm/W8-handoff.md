# W8 handoff: homes for the chest's last 39 pieces, the floor hoist and the trestles

Branch `swarm/W8`, from 5785d128. This page is the settled design and the brief for whoever builds it. "Done" below says what exists.

## Not ready to merge: the places below must change first
Built and measured at 29076221: a fresh boot passes (70 islands, 10 narrow gaps). These tests, green on main, fail on the branch because of the new places:

1. **The core stage goes over its own limit.** `core_clamps_input_test` allows 66 islands there and measures 71. The leg stock has left by then, so its saving is gone, and A, B1, B2 and the trestles stand on their own. **Earn the room at stands that are still there:** join A to the core or backpack stand, B1 and B2 to the chest stand or to each other by a real shared foot, and park the trestles and the hoist against a rack. The limit does not rise.
2. **Row A's east end** stands where the rider's platform comes down for `head_top_to_fixture`: hook x 2.0, z 33.7, platform centre 5.25 west and .75 to each side, so x -4.0 to -2.5. The row must end west of about x -4.2. CH-231 stands exactly there now, and it also needs 2.01 clear to the south, east of the backpack stand (x -5.75).
3. **B1's east end** is hit on the `head_baseplate_to_fixture` ride (hook x 1.16, z 26.7, platform x -4.85 to -3.35). **The hoist's home at x -4.11 is in the same path.** Both must end west of about x -5.0. FH1 must not take that home.
4. **Trestles:** the walk round the plate stands (`leg_armour_ride_test`) stops at (-6.76, 14.05). Move them off that line.
5. `robot_content_test` counts the pieces in the game: raise its number by the 39.

`cue_head` and `crane_ride_head_test` fail too; expected to be 2 and 3, `cue_head` not looked into. Check places on paper against the head and pauldron rides (`crane.ride.routes`, side, offset 5.25) and against the core stage (`LAYOUT_STAGE`), not only the fresh boot. Then run: `core_clamps_input_test crane_ride_clearance_test crane_ride_head_test leg_armour_ride_test robot_content_test cue_head chest_racks_test workshop_smoke_test`.

The steel, stock, cards and tests follow `tools/chest_racks.py`: moving a rack is its numbers there and a new layout.

## Why not the plan's row on edge
The lifting eyes (`swarm/R1`, `design/torso/chest/parts/eyes.csv`) are on each part's top face as it is built in. A plate on end can't hang plumb from them, so **every crane piece lies or stands the way it is lifted, one level, open above.** Hoist pieces have an open front and the clear height below. Trolley pieces stand on edge in open slots. The floor was measured in the running game (`tools/layout_limits_report.gd`, fresh and `right_leg_build`): chest stand x -8.85 to -5.15, z 26.62 to 28.83; core z 30.65 to 32.44; backpack x -10.50 to -5.75, z 34.94 to 38.85.

## Places
Sizes are the models' (x, y, z as in `chest-parts.json`); a turn of 90 degrees about y is allowed, no other for crane pieces. Gaps 0.10 or more between pieces, 0.12 between groups. Undersides 0.15 to 0.45 up on cradles.

**Row A, crane, x -11.9 to -2.6, z 33.19 to 34.18** (0.75 to core and backpack):
- North line, 0.46 deep: CH-221 (long side along x, its open back up, two cradles at most 1.4 apart so two straps 2.0 apart go round it) | CH-227 x2 | CH-101 x2 | CH-102 x2 | CH-211.
- South line, 0.43 deep: CH-356 | CH-131 x4 | CH-132 x2 | CH-205-L, -R | CH-206-L, -R | CH-202 x2, and at the open east end CH-231 x2 upright (x -3.16 and -2.82, underside 0.20). CH-231 is the hoist's since CH7: only there is the ground south of the row free for it (the backpack stand is 0.75 off, x -8.25 to -5.75).
- CH-227, 101 and 102: the pair is stacked on bearers, piece 001 on top.

**Rack B, two racks, both ending at z 25.87** (0.75 to the chest stand). Settled after the first build run, against the measured floor:
- **B1, hoist and hands, x -7.5 to -4.6, z 24.42 to 25.87**, open to the north (-z), where nothing stands before z 22.21 (the hoist needs 2.01: chassis 1.26 and a walkway). Hoist bay 1.3 wide: CH-107 x2 stacked at the bottom, CH-363 above, nothing over it. Then eight slots at least 0.13 clear, 1.45 deep: CH-367-L, -R (hoist, upright on the long edge, open above), CH-105 x2, CH-364 (trolley), CH-137 x2, CH-134 (two hands: aluminium since CH7, 23 to 42 kg).
- Walkway 0.97 between the two.
- **B2, crane, x -11.9 to -8.47, z 24.27 to 25.87** (1.09 to the shin stock): CH-354 with CH-127 behind it (0.91 + 0.10 + 0.53), then CH-355 with CH-241-L and -R behind it (0.88 + 0.10 + 0.26 + 0.10 + 0.26); 0.12 between the groups.
- **Hoist:** the air its arm needs is 0.30 over a load on one eye and 0.41 in straps (CH7's table, which wins over the 0.67 and 0.52 this page had). B1's bay has 0.76. Hook 0.40 to 2.75, 0.90 in front of its chassis, arm 0.10 wide.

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

## Shelves in aisle 6 the hoist must reach into: open
From R1's `CH7-handoff.md` ("Storage, for the workshop lead", 2ea1c560). These are whole openings, not the air over the piece:

| Part | Now, high x wide | Needed |
|---|---|---|
| CH-201 | .37 x 1.54 | .52 high |
| CH-204 | .49 x .79 | .63 high |
| CH-222 | .49 x .79 | .74 high |
| CH-251 (straps, no eyes) | .285 x 2.35 | .57 high |
| CH-351, 352, 353 | 1.70 x .086 | .13 wide |

Not measured: CH-243 (hoist, one strap) and CH-214, 236, 244, 261 (crane now: their place must be open above, so the top tier or a floor rack). CH-129, 133, 135, 136 are carried by hand and stay on their shelves. Empty places in aisle 6 come first; no bay is added outside it.

## Done
- **Leg stock** on one floor frame (`_leg_stock_frame`). `empty_stands_test` passes with it.
- **Racks and trestles:** `tools/chest_racks.py` (places, checks), layout rows `chest_racks` and `chest_trestles`, `scripts/chest_racks.gd` (steel, stock, cards), 27 cards on `assets/lettering/chest.png`. The three trestle models are copies of R1's.
- The bins' section is `chest_racks`, not `chest`: with `chest` the lamp on aisle 6's sign lit for them. The aisle audits (`parts_hall_test`, `core_storage_test`) skip that section; `chest_racks_test` covers the racks.
- Limits lowered to 68 islands plus the chest lift's 2, and 10 narrow gaps. A fresh boot measures 70 and 10.
- Pictures: `look_places.json`, ids `racks-*`. Run 51891048891 drew them at 99b80678, before CH-231 moved.

## Next
1. Aisle 6's openings for the hoist (table above). Not started.
2. `swarm/FH1`: the hoist's home is open again (point 3 above). Its `FLOOR_HOIST_READY` place for CH-222 on the open floor adds an island and fails the limit, so step 1 comes first.
3. A fresh reviewer for this branch; new pictures of row A.

## Not proven
- **CH-231 on the hoist:** its top is at 2.15, the hook ends at 2.75. That is enough by CH7's 0.30, but not for a two-eye sling 0.75 high. Try it with FH1's hoist, which is not on this branch; the hoist standing against B1 is on paper only.
- Crane reach at x under -11; crane trips over the rows; stages after `right_leg_build`, unless the run on GitHub named in the report passed.
- `chest-parts.json` still has the old carry classes and weights (CH7: CH-231 hoist, CH-134 and 137 two hands, CH-354 and 355 crane): `swarm/I1` brings them, and the places suit both.
- The plan's booster rows BP, B0, B1, P0, P1 clash with the moved stands and the exit: to be planned again before the boosters, `plan.py`.
