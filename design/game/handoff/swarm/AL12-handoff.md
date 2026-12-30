# AL12 · swarm/arm-joined · context stop · hold merge

## Committed slices
- 9e4c84728 fixed a3157b2da3's release regression. A seated cup allows the rider switch. Individual magnets still need a secured brake and load transfer. Delivery passed 161 checks.
- Preflight used a pelvis start with a leg still clamped. The same setup was on main, which skipped these diagnostics. No separate main execution. Start from the completed torso and legs and keep the crane off the deck during cassette work. Preflight passed 72 checks.
- Both supplied runs at c4252a0a4 succeeded (52694330172 including 48 arm cases and 52694329905 long build). No GitHub results for these edits.
- d9c1bf593 seats the boot lip before opening and removing the form in the last fifth of the stroke. The spent V was already stowed.
- b63351c1a lights the working aisle before four Slides. Shells passed 295 checks and wrist boot 139.
- 6d885bd61 clears the winding collars with a four-eye spreader, retires the winding cradle, parks the idle jib, routes both cooler loads behind the post and lifts the rear wrist ram over the cart bar.
- Tray, tray lift, cooler, wrist sling and wrist rear input cases passed on that slice. Routine batches warned over budget. No limit changed.
- Latest gameplay hash in `$SWARM_SCRATCH/AL12/ready.txt`. No new stage.

## Picture and play
- `$SWARM_SCRATCH/AL12/power.jpg` shows the drive, rolling hose bends and finished boot. Compared with design/arms/parts/wrist-together.jpg the form is gone but dark folds and rim pins read more faintly. Flat Blender lighting, no in-game visual acceptance.
- Wrist power ran from the picker through all 16 pages and cart return with walking, aiming, dragging and cue checks (play.gd, play.log, 351 passed). Automated input only.
- STEP 16 OF 16 “Dock screw” leaves the level booted arm, heel down and folded cart back in its bay. Next ledger page is 357 palm.1 “Wrist plate” in the hand lane.
- 27 of 28 cold hand checks passed. On STEP 12 OF 16 “Cooler supply” hand23.json restored cooler.42 but sent the player to the entrance. See cold-23.log.
- Oil obstruction stopped and resumed both ways with the refusal retained (oil.gd). Side trial side.gd failed to frame pivot and tip together.

## Resume in order
1. Start at Arm bone STEP 1 OF 63 “Neck”. All trial files below are under `$SWARM_SCRATCH/AL12`. Apply sweep.patch (test, UID and registration) and routes.patch (unfinished bone, frame, joint and ram changes) together to reproduce lifts.log. Both apply to 6d885bd61. Keep these trials out of the ready slice until resolved.
2. Ten of 16 lift cases passed on the trial tree. Inspect first contacts in verification/regressions-20261230T071705.477784Z. At poses 96/99 neck meets plate and ball meets pins. End jack crosses rear and front heel. Six joint loads cross the operator around pose 50.
3. Both ram cases show support, block, pad and sling contacts. Check insert offset and retraction through barrel travel. Elbow wheels meet WheelSeats at pose 1. Distinguish seating from cuts by mesh before changing anything.
4. Finish the 101-pose test. Audit route coverage, operator positions, chain and press cases (axle alignment alone cannot prove clearance), room and moving gear. Verify each case under 110 s on GitHub through the coordinator.
5. Resume joined input at Valve tray STEP 1 OF 21 “Valve bed”. Verify cart, straps, pins, splice and driver access through cooler, wrist, ball and rams on final routes. Repeat the side-on oil view and aisle check.
6. Inspect workshop_save.gd place_player and nearby stance at saved Y −0.010814. Recheck hand23 cold, then repeat the full walk and restores after fixes. Preserve collision checks.

## Questions
- No new design decision needed. Keep accepted seats, hand order and machines. Human reach and sightline judgement remains open.
