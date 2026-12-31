# RD2 hall handoff

Headless results in case order. Counts are assertions. Fixture setup is separate.

| Case | Finding and change | Result |
| --- | --- | --- |
| `hand_bench_input_test`, `arm_bench_exit_test`, `arm_palm_covers_test` | Real. Stow the empty cockpit door rack with its solids when fitting the standalone arm rails. | Pass 341, 16, 215 |
| `parts_trolley_test`, `parts_trolley_look_test` | Real. The intake stand blocked the turn. Join it to the west end of the chamber bed. Packing now uses the live bin index. | Pass 75, 18 |
| `parts_hall_test` | Mixed. Use the six new chest bay assignments and seat CH-282 on its flange, from the chest portion of `1be67e8e3`. | Pass 1,683 |
| `workshop_surfaces_test` | Real. Recess the two waist pier faces that coincided with the jambs. | Pass 7 |
| `gantry_dressing_test` | Mixed. Omit buried faces to meet the triangle budget. Count 49 rails and four folding guards and exercise the backpack insert after removal of the chest insert. | Pass 270 |
| `gantry_layout_test` | Stale. Include both waist stations and openings alongside all rear anchors and sweep all 15 upper guards per wing. | Pass 194 |
| `empty_stands_test` | Stale. Check 24 stands, both backpack trips and the core mounted on the chest base. | Pass 42 |
| `arm_bone_lugs_test` | Real. Move CH-601-R above LG-643 so aiming selects the arm bin. | Pass 716 |
| `chest_turn_drum_route_input_test`, `chest_turn_plate_route_input_test`, `chest_turn_plate_corner_input_test` | Real. CH-917-L blocked the turn out of C1. Move the brow rack and crossbar beside the cheek stands and give CH-932-A a clear rider approach. | Pass 32, 29, 22 |
| `chest_cup_petal_input_test` | Real. Prefer the ready rim over the closer stored rim, retain blocked-seat refusal and assert the receiving cup. | Pass 56 |

Keep RD2's final intake location when merging RD1. The intermediate position left a ninth narrow gap. Merge the rack and rider source edits before regenerating chest, blockout and leg data in order. The live hall measured 60 islands and eight narrow gaps. No player text changed.

The rack check passed 9 assertions and the layout check passed 10 tests. Staged rider sweeps cleared both intakes and the relocated crane loads. No packet failures remain. Timing warnings above 60 seconds remain open for palm covers, cup petal, drum and plate routes and several fixture jobs. Trolley packing fell from 102.6 to 29.5 seconds on the final run. No timeout changes, renders or player review.
