# AI5 · Arm mast

## Done on swarm/AI1

- 480f7a6f merged main 1b9c56ef. Regenerated chest build, chapters and workshop blockout with no tracked delta.
- 0cdba001 routes the catcher and screw upright before turning in. Both lifts check the full path against the live capsule at pickup and during travel. Interrupted lifts resume. The catcher stance is (−1.30, 1.28).
- The continuous input test samples moving mesh vertices against the player each physics frame. It exposed the rear trestle on looking down. e08052bb carries its long foot forward and limits how close all five fixtures come.
- 37d86d1c asks the shared hand slot once. FA-205 blocked chain, jaws, pump, both wheels, shoe and pin by input.
- 6acbf107 redirects the marker without changing page. The bench bail and parked ghost survive reload. c2d2ffc9 checks applicable refusals across 36 actions, including pauses, full hands, waits and obstructions.
- 0fde4958 adds the kit chevrons to chain, pump and wheels. The held chain shows S with Haul. New look places are arm-chain-direction and arm-press-direction.
- f7c6e354 seats both pilot runs in collars on the tipping head and binds the shared kit finish. ec5e8618 tests finish, seat and look setups.
- f793305c gives the returning cart Pull, catcher Lift and held drawer S/W. Text is in the [checklist](../../robot-workshop-playtest-checklist.md#arm-mast-direction-cues--ai5). c46b000f updates [mast notes](../../rig-redesign/mast_cart.md#standalone-mast-cues).
- The live-scene reapply used in the review is test-only. The sole game call to load_saved is _open_save in workshop.gd during _ready. Reset recreates the scene. A fresh workshop restored travel 5.147059 with the reported feet and continued on the first push past 8. The test-only stall's precise cause remains unknown.

## Verification

- Headless in a private copy. The first two-case guidance run used the runner's parallel default inadvertently. Both were rerun serially. No limits changed.
- arm_route_input_test passed all six saved sections, 427 checks. The route uses accelerated uninterrupted travel.
- Passed arm_mast_input_test, arm_mast_cue_test (299), arm_cart_input_test, arm_cart_inserts_test, arm_forearm_input_test, arm_forearm_hold_test, arm_forearm_bend_test, arm_forearm_look_test and hand_bench_input_test.
- Passed all six parts_trolley cases, chest_base_trolley_input_test, leg_engine_trolley_test, stage_contract_test, save_roundtrip_test, workshop_smoke_test, test_review_rules and manual_walk_test.
- **Red** — manual_order_test hit the 180 s limit twice, including alone. No failed assertion before timeout. Routine batches warned over 60 s. Logs under $SWARM_SCRATCH/AI5/evidence/.
- No push, GitHub run, game render or player verdict. Sampled vertices do not prove continuous triangle, machine or support clearance.

## Pictures

- $SWARM_SCRATCH/AI5/comparison.jpg includes the approved sheet and supplied before views. Blender used posed Godot meshes, kit base colours and approximate lighting.
- $SWARM_SCRATCH/AI5/jaw.png and $SWARM_SCRATCH/AI5/upright.png show the two hoses entering collars. The bell looks more faceted than the reference.
- $SWARM_SCRATCH/AI5/elbow.png shows distinct rings and brighter covers without purple. The flange face still reads dark at this angle.
- Originals are $SWARM_SCRATCH/AI5look/zoom.jpg, $SWARM_SCRATCH/AI5look/sheet.jpg and models/rigs/arm-mast/output/machine-sheet.jpg.

## Next in order

1. Coordinator to push and check GitHub, especially manual_order_test. Keep the timeout red until a complete pass.
2. Recapture the two new places and the jaws, upright and held views in game. Check teal direction, collars and flange contrast.
3. Play the [checklist](../../robot-workshop-playtest-checklist.md#arm-mast-direction-cues--ai5). Keep the single bar and floor unchanged.

## Questions

No new design decision needed. Floor moves remain open. Gear alignment, visible axle seating, final upper bone, hands and oil remain deferred.
