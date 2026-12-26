# I1 handoff: aisle 6 stands in the game and is stocked

Branch `swarm/I1`: swarm/W7 at 4b9963d0 (with main) is merged in and the generated files are current.

## Left after the second review (26 Dec)
Batch 25 (1d38bd44) is merged in; main has since moved on. Limits measured again: 73 islands, 19 narrow gaps, no increase.
- **Looks** (`_straight_ahead`): it stops at closed backs, at steel (each bay's meshes are on its bins as `steel`, `part_storage._see_steel`), at a build before the bay and at `REACH`. Past reach a neighbour in reach keeps its E, so `long_parts` counts only looks within reach. Three cases in `chest_storage_test` fail on the old rule and pass now.
- **Not finished:** the fine measurement was stopped after 7 of 11 bays: no look lost to nothing or to a part out of sight; 219 that offered E now offer the part looked at, 119 now show a part only a machine lifts, without E. The coarse run of all 11 bays had 66 odd looks; the four checked stood inside a shelf, the others were not checked. Bays not in the fine run: CH-138, CH-136, CH-233 and the back wall's.
- **Not run here since the change:** `core_storage_test` with the new card counts, `parts_hall_test`, `shelf_storage_test`, `robot_content_test`; `run_review.py` past its data rules; `author_lettering.py --check`. Read them on GitHub.
- Judge the 89 mm slot cards (number only now) on the new deep-chest-west and deep-chest-back pictures.
- Next packet: places for the 39 pieces without one, and shelf heights for the hoist.

## Proven
- Chest data: 695 pieces, 169 numbers, 107 pages; 656 pieces of 142 numbers are stocked, 39 of 27 are not (below).
- Passed on this Mac at the branch's head or on the same shelves: `test_chest_parts`, `test_core_parts`, `test_workshop_layout`, `core_parts_test` (now the chest's models and seats too), `chest_storage_test` (136 checks: every place seen from the aisle and taken by keys), `core_storage_test`, `parts_hall_test`, `deep_aisles_input_test` (tie rod CH-130 fetched from aisle 6 on foot), `chest_lift_ground_test`, `workshop_smoke_test`, `crane_ride_clearance_test`, `equipment_clearance_test`, `chest_content_test`. The other crane rides, `deep_aisles_longest_input_test` and `stage_sequence_test` are left to GitHub.
- Every generator with a `--check` passes; `run_review.py` passes its data and text rules (its tests and geometry are GitHub's).
- Load cost: the chest's models take 0.1 s more at the start and 15.5 MB of memory (the core's: 0.2 s, 18.4 MB). The download grows by 11.1 MB of models and a 1.2 MB card sheet.

## How the shelves work
- `tools/chest_storage.py` reads `workshop-upper-body/aisle-6.json`; only numbers with pieces are stocked. Kinds `h k w f g l R` are in `core_storage.KINDS`, `between()` stands a plate in an upright slot. `part_storage.gd` builds them from the existing kit; `front_h` is the bank's small front drawn taller, `cabinet_h` a plain closed box. Nobody has looked at either.
- `core_parts.gd` reads both parts files (`FILES`); `_apply_core_stock` stocks both.
- What only a machine lifts (a kind with `carry`) stands on a shelf; the model lets it wait there (`assembly_model.gd`, "Equipment component"). Its prompt is just its name and offers no E until a machine's `parts` (`support_definitions`) lists the kind (`machine_takes`); then it says "Lift the … with the …." by itself. No machine takes these 31 numbers yet, and no step asks for them.
- Screw drawers read from the top left by kind, diameter and length; left and right parts stand side by side. `plan.py` does both. It runs only on a layout from before aisle 6 was built (10305da5), so move a number with that rule in mind, or run it in a copy of that commit.
- In a bay you see through (open arms, framed dividers) the stock or card straight ahead is the one offered (`targeting.gd`, `_straight_ahead`; `part_storage.see_through`). `chest_storage_test` looks at every part 0.75 m or longer there and on the hip panels' rack, from 1.2 to 2 m. Upright slots have their cards on the bar across them, 1.1 m up.
- **Departures from the plan, for the Workshop lead:** CH-139 (780 long) stands in the empty tall bay, a shelf opens 750; N-36 has a drawer in aisle 6, aisle 1 has none yet; only two of the four CH-111 and CH-201 fit their place (`FEW`), the shelf shows one either way.

## Models
- `chest_round_01` is in, from 1f1a2085: only **OR-280** still stands in as a plain box, and it has no run. It needs one: the neck window's seal (page `neck/window`), a flat rubber frame 360 × 320 × 4 mm round a 280-wide opening, `K.Rubber`, origin and place as `design/torso/chest/parts/neck.py` line 67. The lathe can't turn it.
- After new models: `author_chest_parts.py`, `render_part_images.py`, `author_workshop_blockout.py`, `author_lettering.py`, import.
- **Models whose box is over 5 mm off the design's** (nobody has looked why; `box_miss` in `author_chest_parts.py`; "middle" is the chest's, in x):

| Number | Off by | Where the model differs |
|---|---|---|
| CH-243 lifting bracket ×4 | 16 mm | 16 mm shorter at its end toward the middle; also 4 mm wider on both sides in z |
| CH-205-L, -R rear rib fork | 9 mm | 9 mm further toward the middle |
| CH-206-L, -R front rib post | 8 mm | 8 mm wider on both sides in x |
| CH-201 rib foot ×4 | 8 mm | 8 mm further toward the middle |
| CH-221 beam channel | 8 mm | 8 mm deeper toward -z |
| CH-373 window cover | 6.5 mm | 6.5 mm thicker toward +z (10 mm in the design) |

## For Workshop: 27 numbers, 39 pieces, have no stock place yet
The first beams are among them. They are `floor` in `chest-parts.json` and not stocked. The plan (`aisle-6.json`, `floor`) gives each its room, standing on edge or on end, in one row of 26 and one rack of 13. Where the plan puts them, today's backpack stand and chest stand are in the way (row z 37.25 to 37.85, rack z 26.8 to 27.8). **Proposed instead, same rooms and order, moved to free floor in the assembly stores:**
- **Row A, 26 pieces, crane:** x -11.60 to -2.48, z 33.40 to 34.00, up to 3.22 high, between the core's waiting rack and the backpack stand.
- **Rack B, 13 pieces, hoist and trolley:** x -11.28 to -4.87, z 24.62 to 25.59, up to 3.50 high, two or three pieces above one another as in the plan.

Both have 0.75 m or more free all round, up to 4.5 m, measured in the running game with every ready-made part on its stand (foot stage); they keep off the lift's ground and the walkways. A scan found no other place for the 9.1 m row that runs as the plan's does. Not checked: the other stages, whether the hook reaches x -11.60, the crane's trips over a 3.2 m row, supports. The plan's rooms for CH-367-L and -R, and CH-231 and CH-241-L, overlap by 10 mm.

| Part | Pieces | kg each | Size as built, mm | Page | Moved by | Row and middle | Bottom, y | Room, x × y × z |
|---|---|---|---|---|---|---|---|---|
| CH-101 side beam | 2 | 290 | 340 × 100 × 1500 | first | crane | A, x -11.48, -11.24 | 0.10 | 0.24 × 1.56 × 0.40 |
| CH-102 cross beam | 2 | 320 | 1560 × 100 × 360 | cross | crane | A, x -11.00, -10.76 | 0.10 | 0.24 × 1.62 × 0.42 |
| CH-105 flange floor | 2 | 89 | 630 × 30 × 840 | cross | trolley | B, x -5.86, -4.98 | 2.54 | 0.17 × 0.90 × 0.69 |
| CH-107 rear foot | 2 | 180 | 560 × 80 × 1160 | feet | hoist | B, x -4.94, -4.94 | 0.10, 1.32 | 0.14 × 1.22 × 0.62 |
| CH-127 front floor | 1 | 140 | 1140 × 40 × 530 | front | crane | A, x -10.55 | 0.10 | 0.18 × 1.20 × 0.60 |
| CH-131 spine block | 4 | 160 | 240 × 390 × 280 | spine | crane | A, x -10.27, -9.89, -9.51, -9.13 | 0.11 | 0.38 × 0.45 × 0.34 |
| CH-132 spine head | 2 | 260 | 240 × 600 × 280 | spine | crane | A, x -8.75, -8.37 | 0.10 | 0.38 × 0.66 × 0.34 |
| CH-134 rear plank | 1 | 89 | 1440 × 20 × 540 | rearplank | trolley | B, x -8.91 | 1.84 | 0.16 × 1.50 × 0.60 |
| CH-137 front strip | 2 | 79 | 580 × 40 × 920 | strips | trolley | B, x -6.21, -6.03 | 2.52 | 0.18 × 0.98 × 0.65 |
| CH-202 header half | 2 | 150 | 1320 × 230 × 280 | header | crane | A, x -7.60, -7.23 | 0.10 | 0.37 × 1.38 × 0.34 |
| CH-205-L rear rib fork | 1 | 140 | 269 × 1020 × 220 | forks | crane | A, x -6.86 | 0.10 | 0.36 × 1.08 × 0.32 |
| CH-205-R rear rib fork | 1 | 140 | 269 × 1020 × 220 | forks | crane | A, x -6.50 | 0.10 | 0.36 × 1.08 × 0.32 |
| CH-206-L front rib post | 1 | 160 | 276 × 1020 × 220 | front | crane | A, x -6.14 | 0.10 | 0.36 × 1.08 × 0.32 |
| CH-206-R front rib post | 1 | 160 | 276 × 1020 × 220 | front | crane | A, x -5.78 | 0.10 | 0.36 × 1.08 × 0.32 |
| CH-211 spine foot | 1 | 200 | 508 × 364 × 230 | foot | crane | A, x -5.42 | 0.10 | 0.37 × 0.56 × 0.42 |
| CH-221 beam channel | 1 | 640 | 3060 × 440 × 418 | beam | crane | A, x -4.96 | 0.10 | 0.55 × 3.12 × 0.50 |
| CH-227 beam back plate | 2 | 160 | 1700 × 440 × 40 | back | crane | A, x -4.59, -4.41 | 0.10 | 0.18 × 1.76 × 0.51 |
| CH-231 rail channel | 2 | 190 | 240 × 1950 × 295 | rails | crane | A, x -4.13, -3.75 | 0.10 | 0.38 × 2.01 × 0.35 |
| CH-241-L top band, left | 1 | 120 | 260 × 110 × 1930 | bands | crane | A, x -3.44 | 0.10 | 0.25 × 1.99 × 0.32 |
| CH-241-R top band, right | 1 | 120 | 260 × 110 × 1930 | bands | crane | A, x -3.19 | 0.10 | 0.25 × 1.99 × 0.32 |
| CH-354 top plate | 1 | 180 | 910 × 25 × 1380 | flange | hoist | B, x -8.75 | 1.84 | 0.17 × 1.44 × 0.97 |
| CH-355 flange | 1 | 170 | 880 × 60 × 877 | flange | hoist | B, x -8.57 | 2.42 | 0.20 × 0.94 × 0.94 |
| CH-356 spoke | 1 | 450 | 440 × 665 × 439 | spoke | crane | A, x -2.77 | 0.10 | 0.58 × 0.72 × 0.50 |
| CH-363 bottom plate | 1 | 150 | 910 × 25 × 1105 | plates | hoist | B, x -5.69 | 0.10 | 0.17 × 1.17 × 0.97 |
| CH-364 front plate | 1 | 60 | 910 × 490 × 25 | plates | trolley | B, x -11.19 | 2.37 | 0.17 × 0.97 × 0.56 |
| CH-367-L side plate | 1 | 98 | 25 × 680 × 1430 | sides | hoist | B, x -9.41 | 1.83 | 0.17 × 1.49 × 0.74 |
| CH-367-R side plate | 1 | 98 | 25 × 680 × 1430 | sides | hoist | B, x -9.25 | 1.83 | 0.17 × 1.49 × 0.74 |

## Assembly check
`tools/chest_assembly_check.py` puts the 694 modelled pieces together in the data's order on their real meshes: every seat free, every way in clear, every piece visible when its turn comes. A slow tool (`--page NAME` 20 s, all 107 pages 7 minutes with 3 jobs), not a routine case. Run in full on 26 Dec with the round parts in: 9 findings, 2 causes, both known, exit 0. **Open, for the design (listed as KNOWN in the tool):**
- `neck/cover`: the underside cover CH-371 passes 5 mm through the round seal OR-400 on its way in: the seal is placed before the cover it rides in.
- `skeleton/ribcovers`: eight H-10040 screws stand 1.9 mm into the lower rib channel CH-203 (the design's own solids overlap 1.5 mm).

`ways` are stored start first, as the design writes them; the docstring that said the reverse is corrected. **Nothing in the game reads them yet:** core parts have none, so whoever builds the steps decides how a piece travels; read backwards, 4 of the 19 two-leg ways would be blocked.
