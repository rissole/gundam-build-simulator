# AI1 — empty arm mast

## Done

- 1367241d took the RM1 models and designs by path. d1eeb3c2 imported 24 GLBs for the empty machine.
- 727b2371 assembled the mast, tools, glove stands, leaf chains and step ramp.
- c214d65f added the standalone Arm mast stage, shared kit controls, guarded motion and saves.
- 1388148a added the input test and three look places. 61925e0c added grip outlines, dock solids and checks of jaw order and store isolation.
- Launch Arm mast with `./play.command -- --stage=arm_mast`. It appears in the picker and supplies orientation only.
- At (23.29, 0, −4.78), yaw 180°, it replaces the obstructing right arm and stand in this stage and its saves. The left cassette at x 14.1 stays.
- Hold E and pull down to close, up to open. Hold E on the chain, S to lift, W to lower. Release and pull again at stops. Both oil buttons refuse.
- The empty stage allows closing without a ball and opening without crane seats. The chain requires shut jaws.

## Evidence and limits

- `arm_mast_input_test` passed 128 checks under 60 seconds after optimizing long holds. It walks from spawn. The shared travel helper runs uninterrupted chain travel at fourfold pace.
- Checked outlines, prompts, short throw, both lock sequences, blocked lift and recovery, braking, tip, dogs, sheaves, chain transforms and all stops both ways. Walked up and down the step.
- Saved to a test file and recreated the machine in the same workshop at 0.99 open, mid-pull, 3.00 and 7.80 shut. A cold relaunch of a mast save remains untested.
- Passed workshop_smoke_test, stage_contract_test, stage_picker_test, test_workshop_layout, gantry_layout_test, runner_contracts, test_review_rules, rig_control_kit_test and save_roundtrip_test.
- An earlier combined serial batch warned above 60 seconds. No limits changed. No full stage journey, player review or local game render.
- The floor stand at x 20.84 met the foot store. At x 21.05, z −6.78 the chain hid Up. Use (21.05, −6.68) for chain and oil and (21.67, −4.28) for jaws. Pass the open jaw at x 24.92 on the way off the step.
- The exported handle hangs under its pad. Its tipped throw is horizontal, so the kit uses an explicit downward closing gesture here.

## Pictures

- `models/rigs/arm-mast/output/machine-sheet.jpg` compares the silhouette and the assembled model with an arm.
- `models/rigs/arm-mast/output/motion-sheet.jpg` shows the swing, heights and loaded work.
- `models/rigs/arm-mast/output/controls-sheet.jpg` shows the handle, oil buttons, chain and hold lamps.
- Coordinator to capture `arm-mast.png` (whole empty rig), `arm-mast-controls.png` (floor eye) and `arm-mast-jaws.png` (step) from `game/workshop/tools/look_places.json`. Compare colours, lamp visibility, sight lines and pin red against those references. Game appearance is unverified.

## Next

1. Keep this stage isolated. Import the cart and trestles, fit the first bone on both pads and check the stand at (17.74, −1.465).
2. Walk the loaded cart to the first detent, f +0.05. Guard steering, both dock hooks, the pump and the approach to the open jaws. Save each interruption.
3. Require the seated ball for closure. Check the first lift clear of the pads, then add loaded stop gates. Opening under load needs all four crane seats. Keep existing arm delivery until both replacements fly.

## Questions

- Is the step for observation and storage only? At (24.58, −5.95) all four sight rays failed and distances were 2.39–3.11 m. Even the deck edge at x 24.13 is 2.586 m sideways from the chain, beyond 2.35 m reach. Kept approved hardware, reach and occlusion.
- Confirm the eventual store replacement and the empty-machine exceptions before connecting arm construction to normal progression.
