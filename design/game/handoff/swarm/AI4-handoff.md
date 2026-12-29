# AI4 — Arm mast readability

## Done on swarm/AI1

- Started at e697bebb after AI3. No checkpoint commit. No push.
- 8d57e2ee clears the previous grip and load. Only the grip glows at rest, only the destination in use. The [state table](../../rig-redesign/mast_cart.md#standalone-mast-cues) lists every stop.
- 48546c25 gives the temporary castings a graphite coat and steel seats, bores and ball. No new arm parts.
- 7ccede06 replaces the long carriage rubber tails with two runs ending inside the block. Both pilot ferrules ride on the tipping head, clear of independent jaw rotation by construction.
- 1d6f78ac changes both camera recipes. From (18.95, 1.63, 1.00) the top and base span 67.3% vertically. Mesh rays hit sheave, head, base, strand, jaw handle and both oil caps first. The overhead crossing runs horizontally.
- 0723676a adds 17 pages, short refusals and [playtest questions](../../robot-workshop-playtest-checklist.md#arm-mast-standalone-manual--ai4). The standalone book follows the machine. Tab and M passed. Guided press return unchanged.
- 1e689c72 handles the cold boot before manual creation. 414cc9b7 makes the arrow and destination green only when Fit is available and shows the HUD in the elbow-held recipe.
- 7359685d walks both trips across six fresh processes. [Commands, turns and glove stance](../../rig-redesign/mast_cart.md#continuous-input-check). No staged stands or supplied travel.
- arm_route_input_test passed bone 56, fixtures 123, forearm 43, axles 68, hold 70 and return 61. Each continuation opens the prior save and checks player position, mast, cart and page.
- All 12 named routine cases passed serially in an isolated trial copy. The batch warned above 60 seconds. No limits changed.
- arm_mast_input_test, arm_cart_input_test, arm_cart_inserts_test, arm_mast_cue_test, arm_forearm_input_test, arm_forearm_hold_test, arm_forearm_bend_test, arm_forearm_look_test, hand_bench_input_test, stage_contract_test, save_roundtrip_test and workshop_smoke_test.
- Rechecked inserts, look and the saved chain from fixtures onward after the arrow change. Small runner summaries remain in $SWARM_SCRATCH/AI4/check-*.log.

## Pictures and limits

These are the supplied **before** pictures under `$SWARM_SCRATCH/AI4/`. No fresh game pixels or player verdict. Godot ran headless only.
- `sheet.jpg` compares all eight.
- `arm-bone-upright.png` washes the head green and loses detail in white castings.
- `arm-elbow-held.png` colours four drums while pointing to the button. The capture tool hid the HUD.
- `arm-forearm-hanging.png` still lights the finished arm.
- `arm-mast-jaws.png` shows pointed lines over the ring and beyond the block.
- `arm-mast-controls.png` crowds the oil caps with the chain.
- `arm-mast.png` loses the base behind the bench and wall.
- `arm-cart-overhead.png` puts the crossing on a diagonal.
- `hand-bench.png` shows an empty bench. No fitted fist exists in this stage.
- At Palm 16 the published west stance (2.18, 4.90) is out of glove reach. Front_Post intercepts all four row centres at f 3.95. Moving the glove alone cannot fix this.
- Keep the west glove at z −2.70. From mast (2.18, 2.55), hall (21.11, −2.23), all four rays clear and the glove is visible within reach. This checks empty spaces with parked posts, not the final fist.

## Next in order

1. Coordinator to capture the same eight places. Compare the three loads, the panel on Cart posts, steel against graphite, the hose ends and both camera compositions.
2. Inspect the tilted and upright hose seats under game lighting. Sampled rays do not prove all pixels clear or every moving clearance.
3. Try the checklist in Arm mast. Recheck the west stance with the actual fist and holders before hand integration. Mirrored load, oil transfer and full hardware remain outside this lane.

## Questions

- Adopt (2.18, 2.55) for the later west glove trial if the loaded bench confirms the view? Neither glove nor authored hand route was moved.
