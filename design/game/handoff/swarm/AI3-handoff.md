# AI3 — Arm mast floor and forearm trip

## Done on swarm/AI1

- 6efbd2f9 merged main at 067ee428. 540b750d merged swarm/WS6 at f8c2e8f2. The three original input cases passed before edits.
- 62b1df9d keeps the parked bench visible and solid. Removed the second shift of workbenches 3 and 4. The west glove moved to z −2.70 and the insert rest to −4.47. The bay and both sockets stay.
- Cross at z −0.19, slide north, turn at (23.29, −1.72). The first route cleared the deck but not AR-346. Walk west of the glove and east of the bench. The bench frame leaves 0.76 m to the crane base.
- The stage starts at 63 islands including two allowed to the chest lift and the eight listed gaps. Limits unchanged. No count for every moving pose.
- e4037438 seats both lines in unions on the fork. The fixed hoist carries the chain 50 mm inboard. The oil post moved 220 mm forward. Both button rays clear both strands.
- 9c1e7795 continues Arm mast (`./play.command -- --stage=arm_mast`) after fitting the catcher. Haul to 4.50, push in, hold E and pump down and back six times. The view stays fixed for pumping.
- fb2a661f saves the stops and strokes, guides both screw lifts, springs the carriers home and adds three camera places. [Controls and stand changes](../../rig-redesign/mast_cart.md#standalone-arm-mast-findings).
- Lift the catcher, then the screw, then circle the wheel at each axle. The press includes locking and returns the tools directly. Axle seating is stage state. No separate unlocking turn.
- Walk S to draw from (1.30, 0.10). Push the pads, press to sink and fold, wind to 70° and back, walk the cart out, wind straight, lift and pull each side. Walk W home from (1.78, 0.95). Use mast x and f. A stationary reach fell short both ways.
- Only the standalone stage. AI2's provisional upper bone remains. Compared arms_frame, arms_elbow_forged and arms_elbow_simple byte for byte with swarm/arm-base at 5a8602f8. No new arm meshes.
- Missing from these exports are the roll plate AR-251, hollow axles AR-257, line guides AR-263, frame items AR-334–336, 339, 341–344 and 347 onward. The ring, motors, rams and oil transfer are assumed where needed. Omitted the loose AR-262 pins. Supplied the exported washers, drums, nuts and caps at the stops.

## Evidence and pictures

- Passed arm_mast_input_test, arm_cart_input_test, arm_cart_inserts_test and hand_bench_input_test. Both loads went in and both carts came back by input with the bench present.
- Passed arm_forearm_input_test (144), arm_forearm_hold_test (239), arm_forearm_bend_test (341) and arm_forearm_look_test (14). Later stands and section starts supplied. Heel contact within 0.05 mm. Blocked wrist stayed braked after clearing.
- Saved to private files and rebuilt the machines at every step and partway through both trips, lift, pump, presses, drawer travel, folding and wheel moves. Press Lower again after restoring mid-fold. No separate cold process or continuous end-to-end walk.
- Passed stage_contract_test, save_roundtrip_test, test_review_rules and runner_contracts. All cases individually below 60 s. Some serial batches warned. No full run or exhaustive sweep.
- `design/game/workshop-upper-body/arm-cart-way.jpg` compares the old 1.045 m overlap with the new 30 mm projected cooler clearance. Flush rails remain in place.
- `$SWARM_SCRATCH/AI1look/pictures/arm-mast.png` loses the step behind the wall. `arm-mast-jaws.png` shows pointed hose ends. `arm-mast-controls.png` crowds the buttons with the chain. AI2look and HB1look were empty.
- `models/rigs/arm-mast/output/machine-sheet.jpg` reads more clearly against the wall. `models/rigs/hand-bench/output/together.jpg` shows the loaded bench. Game bench still empty.
- Headless checks hit the actual parked Bar and Bail triangles first. Centre rays hit the loaded arm in all three new places. No new game pixels or player verdict.

## Next in order

1. Coordinator to capture `arm-cart-overhead.png`, `arm-elbow-held.png` and `arm-forearm-hanging.png` from `game/workshop/tools/look_places.json`. Compare new jaw and oil views as well.
2. Check cooler clearance, hose sockets, controls, tool return and shoe contact in those pictures. Prove the continuous approach and the mirrored load before extending the layout.
3. Supply the missing hardware and manual pages with actual supports. Keep the oil trial and empty service trip gated until the rams take the weight.

## Questions

- Does the west glove still serve the later fist trial from its new place?
- Keep the guided press return or give the player the quarter-turn release and tool return on the axle pages?
