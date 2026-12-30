# AL2 · Shoulder motors on swarm/arm-bone

## Done

- Load Arm bone (`./play.command -- --stage=arm_bone`). The chapter now has 63 steps. Row 20 uses two pages. Arm mast and the robot’s delivery arms remain separate.
- b1bb446e4 returns the empty cart and stows both trestles. 5f7d58db7 builds pages 1–7 on a vise on the vacated rack. Flick the captive screw, twins and shaft before and after the brake.
- 1d1f45408 adds pages 8–13. Both balls go in edge-on and turn a quarter. The plug runs the rod 290 mm out and back. Pull to stop and reconnect to resume. a52eeca37 settles the switch and rounds saves to micrometres.
- 1e0f575dc hangs the first motor. ad2c82703 adds both repeats and the finished swap on each bare block. Only the first requires a bench run. Each copy uses 56 supplied meshes including the accepted square teeth and 56 design solids. Generate with `blender -b -P game/workshop/tools/author_shoulder_motor.py`.
- At row 62 the ball remains at 3 m. Three temporary restraints hold the fixed eyes at t 660 mm. Lower eyes sit at 145°, 225° and 305° with the original AR-163 pins and both R-40 rings back in each. Span 900.898 mm. The cable remains parked and the box open.
- RVB1 arrived after row 34. a87ddcc78 fixed launch cues and first drag, every lit pickup, support through flange seating, pins before torque and neck, flange and ball instructions. Five plates use two hands. Neck and bowls use the jib. Shifted five obscured stock positions within the rack. Updated ledgers and kit estimate to 24,064 seconds.
- e059f53f6 adds the walked first delivery and motor look places. 941e9f52e checks all three sets against the ledger. 826fae643 updates the picker and [playtest checklist](../../robot-workshop-playtest-checklist.md#al2--shoulder-motors).

## Pictures

- `$SWARM_SCRATCH/AL2/compare.jpg` pairs motor-together.jpg with the assembled export, rotor and twins. The profile reads well. The dark tube loses edge contrast, the ball seams are stronger and the exposed gear teeth look squarer.
- `$SWARM_SCRATCH/AL2/mast.jpg` shows the bench, rod stopped out, all three stays and the lower forks. The small pins are hard to distinguish from the bushes. These are Blender studio views of headless game meshes with approximate finishes.
- Headless standing checks passed at bone-plug, motor-gears, motor-brake, motor-run, motor-seat and motor-trio. Native lighting and player readability remain open.

## Evidence and limits

- Headless keyboard and mouse cases in `$SWARM_SCRATCH/AL2/` passed. arm_bone_input 760, arm_bone_lugs 716, arm_bone_lift 325 including 63 islands and 8 narrow gaps. arm_bone_resume reproduced the review failures before the fix then passed 39 checks across five new workshop boots in one process.
- shoulder_motor 756, shoulder_run 603, shoulder_hang 79 and shoulder_repeat 572 cover 112 seats, coupled motion, interrupted strokes and plug, walk to the first mount, both swaps, rear step and 336 restored pieces. Separate second.log and third.log passed 1,405 checks each building and hanging every loose piece. Tests supply prefixes and stage most feet.
- Bone design checks, whole regeneration, three ledger tests, test inventory, stage contract, picker and review rules passed. Sampled shelf rays found an exposed point on each bay pickup after shifts. No continuous route or all-triangle clearance proof.
- Hosted workshop runs 52642699684 and 52642699845 passed on AL1. In 52642704235 the branch pictures passed but main lacked arm_bone. 2f0f5841b filters absent stages only in the comparison checkout. Local selection test passed with both catalogues. No push, hosted rerun, full suite or web export.

## Next in order

1. Check the restraint load path, swivel sweep, stay release and access before flight. The stays and moving plug are visual approximations. Removed clips and pin are hidden between removal and refitting. Mast hulls remain coarse.
2. Continue at whole.csv row 63, pad, dock the split pad with the wrench lane open. Row 64 is ring.1, Hollow post. Keep the same suspended load.

## Questions

- The packet order uses one page tray and one motor at a time. Should the optional parallel work on two repeat subassemblies in motor.md get another vise?
- Do the 33 aisle trips, tiny gear motions, swap offer and step view work for the player? See the checklist for exact steps.
