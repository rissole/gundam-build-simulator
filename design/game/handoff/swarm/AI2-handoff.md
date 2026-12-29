# AI2 — first bone to the mast

## Done

- Run Arm mast with `./play.command -- --stage=arm_mast`. Standalone only. Normal progression and store selection are unchanged.
- db22b091 imported the cart, trestles, posts, catcher and separate bone meshes from committed files. Box and simple sets come from swarm/arm-base at 260f7e5a.
- That branch still lists AR-164 as unbuilt at 39e80203. `models/rigs/arm-mast/build_bone_fill.py` makes the two halves and missing lugs, ring, ears and tub from the arm design. These are provisional.
- The first bone ends at AR-159, 1.58 m down. AR-252 starts 1.76 m down and belongs to the lower bone after the ring. The forged elbow would miss the pads and strike the floor during the swing. Left it off, along with the later cover and its screws.
- 07f30dcf extracted the parts trolley bar, walking, acceleration, player slide and clearance checks. Leg, hip and core machinery untouched.
- 118a1c7a integrated the first trip. Hold E on the bar, W in, S back. Release brakes. The bar follows a guided route with two turns and sideways travel around the live pallet rest. The straight route in mast_place.py crosses its rails.
- Pull the jaw handle down, then hold the chain and press S. Both hooks engage at f +0.05. The head stays horizontal to 1.90, tips to 2.95 and stops pinned at 3.00. Loaded travel ends there.
- e7894ff8 lights each control and destination. E takes each fixture, E fits at its ghost. Rear and foot trestles out, V and heel posts and catcher in. Completed pieces turn green.
- 201e5216 added three camera places. 596a1b0d moved the wide camera inside the wall and replaced the unrelated manual arrow in this stage.
- 358560b4 added contact and cold-launch checks. 3ed914d6 checks ball seating and cart obstruction, switches fixture solids and stabilizes wheel angles across saves.

## Evidence and limits

- Passed arm_cart_input_test (114 checks), arm_cart_inserts_test (88), arm_mast_input_test (128). Each under 60 seconds. Real input from spawn through return. The exchange case starts behind the returned cart. Long travel uses the kit's fourfold helper.
- Checked wall stop and recovery, bar release, hooks, both mesh contacts, jaw refusal and closure, lift and lock, cues, five transfers and restored states. The old empty sequence remains available to old saves.
- Six fresh Godot processes restored the halfway cart, dock, partly closed jaws, mid-lift, both trestles out and V alone. Launch copies were removed. This pass preceded the final wheel rounding and solid changes. The in-process cases passed again after them.
- To repeat, set MAST_CAPTURE=1 for both cart cases, then MAST_RESUME to each STOPS label in turn for arm_cart_input_test. Use `python3 game/workshop/tools/run_regressions.py --jobs 1 --only` with the case names. Keep these separate from other runs using the same verification directory.
- Passed workshop_smoke_test, stage_contract_test, stage_picker_test, test_workshop_layout, gantry_layout_test, runner_contracts, test_review_rules, rig_control_kit_test and save_roundtrip_test.
- Passed parts_trolley_{input,floor,look,cart,machines}_test and parts_trolley_test. Serial batches warned above 60 seconds. Trolley input, trolley model and the leg fixture individually exceeded 60 seconds on this machine. Limits unchanged.
- Travel uses sampled guards and intentional receiver exclusions on the straight dock approach. No exhaustive mesh sweep, arbitrary obstruction proof, player acceptance or free steering. Inserts follow the hands without a swept carry check. No full stage journey.

## Pictures

- Reference — `models/rigs/arm-mast/output/machine-sheet.jpg`. The actual empty machine is darker against the wall and the chain reads less clearly.
- `$SWARM_SCRATCH/AI1look/pictures/arm-mast.png` — wall hides the step and right edge. Reframed, awaiting a redraw.
- `$SWARM_SCRATCH/AI1look/pictures/arm-mast-controls.png` — both arrows visible, chain crowds the buttons. Floor reach retained.
- `$SWARM_SCRATCH/AI1look/pictures/arm-mast-jaws.png` — open jaws, red pin band small, arrow points to unrelated work. Corrected guidance.
- All six camera checks passed headlessly. Coordinator to draw `arm-cart-bay.png`, `arm-cart-docked.png` and `arm-bone-upright.png` from `game/workshop/tools/look_places.json`. No AI2 pixels reviewed.

## Next

1. Compare the redraw and three new pictures with the machine and motion sheets. Check both pads, ball, hook lamp, hanging clearance and cue strength.
2. Replace the provisional castings when committed. Add the bone build and fasteners, then motors and ring at 3.00 before the lower bone and elbow at 4.50.
3. Keep the floor isolated until agreed. Leave crane handover, oil and the next cart trip to their later steps.

## Questions

- Keep the guided route and temporary insert rest behind the bay when settling the arm floor, or reserve more turning space for manual steering?
