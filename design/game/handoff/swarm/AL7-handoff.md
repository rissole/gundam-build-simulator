# AL7 · Valve tray and oil cooler

## Done on swarm/arm-tray

- 8a4f2d190 exports 97 tray and 92 cooler seats. Regenerate with `blender -b -P game/workshop/tools/author_arm_oil.py` from the root with GODOT_BIN set. The 93rd cooler piece is the deferred supply lead.
- 6ee3d92c8 and e74959135 deliver **Valve tray** (`./play.command -- --stage=arm_tray`), rows 211–231. Roll the bed, work the spools both ways, pulse six windings, release to centre and lower the four-eye sling onto the bridge. The four pilot screws release the sling.
- 9aed3924a and 72c119dca deliver **Oil cooler** (`./play.command -- --stage=arm_cooler`), rows 232–272. Check the shuttle, turn the gears one tooth, tie and lift the eight tubes, fit the tank and both motors and spin the six blades. Roll around the pedestal and push the slide 600 mm.
- The player ends with the tray and cooler bolted to the horizontal forearm, slide withdrawn, shoes pinned and external lead off. Both stages supply a 90° elbow. AL6's lines, power, shells and returned heel are absent. The delivery arms remain unchanged.
- 81aaded59 records new words and [player checks](../../robot-workshop-playtest-checklist.md#al7--valve-tray).

## Pictures

- `$SWARM_SCRATCH/AL7/compare.jpg` pairs approved model sheets with assembled exports. The recesses lose contrast on the dark blocks and the tank curves look more faceted.
- `$SWARM_SCRATCH/AL7/bench.jpg` shows the bed, flags, suspended tray, pump teeth, comb, fan and final fit beside the design drawing. The grey flag and gear contact are hard to distinguish. The accepted fins read as a continuous bank. Isolated headless meshes rendered in Blender with approximate finishes.

## Evidence and limits

- Aimed keyboard and mouse runs passed arm_tray 221, arm_tray_lift 277, arm_cooler 258, arm_matrix 232 and arm_fan 252. Each operation checks the cue, lit pickup, ghost, direction and completion. Restores include roll, pulse, sling, shuttle, gear turn, matrix lift, fan and cart. Checked 11 mm spool travel, flag exchange, counterrotation, blade motion, cable tracking and 101 deck and slide positions against mast solids above floor plates.
- Eleven ledger tests, inventory, stage contract 13, picker 180, page, stage and zone rules passed. All ten look places passed headless standing checks. Text review still rejects the existing elbow goal “Crimp each pair of valve leads.” Three unrelated long error warnings remain. No limits changed.
- Staged feet and supplied prefixes. No continuous walk, exhaustive collision or engineering proof, native lighting review, player verdict, web export or push. Bench fixtures, jib and cart use simplified geometry and constrained gestures. Coupling and venting are automatic. No fluid or spring force simulation.

## Next in order

1. Integrate AL6 through `arm_oil.gd` in `supply_arm()`. Recheck heel, shoe and shell clearances along both routes and at the driver seats. Keep the accepted rack jib parked. The separate transfer jib reaches the pilots.
2. Continue at **whole.csv row 273, wrist.1, Oil feeds**. Plug both AR-462 into the frame. Keep cooler page 42 off until the wrist test and changeover conditions in cooler.md.
3. Resolve the inherited wording check and playtest the two chapters.

## Questions

- Do the small flags and grey idler make the two directions legible from the aisle?
- Does the cart's change from rolling to sliding feel clear without a separate control?
