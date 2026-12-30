# CK1 cockpit wheels and floor

## Done

- f85e6f8ca puts 70 more loose stock numbers into existing bays. Shared hardware stays available. No extra area.
- b6600c3c3 through 9d61866ce commit each of 12 wheel pages and 14 floor pages. cacc61b76 sets the bench orientations and ear spans.
- c79055f54 connects the chapters, parts, cues, controls, saves and picker. The accepted meshes supply 140 wheel and 107 floor pieces.
- First drive on E, second on F, rims on C, plain wheels on G and H. Try each drive open, then try the brake before closing.
- Frame and cross beams share the first two floor pages. Fit the ears separately, pin the wheels, drop 2 cm, wire the pack, roll 15 cm and close the floor.
- d9777678c uses the fixed lift rails and keeps the parked floor in the lift sweep. No save conversion or player undo.
- 478d985e1 records wording and player checks in the [checklist](../../robot-workshop-playtest-checklist.md#cockpit-wheels-and-floor).
- bc595fcd9 and 6a8f133c2 split long cue cases, test the brake at the bench and put paired stock in pickup order.

## Pictures

- $SWARM_SCRATCH/CK1/wheels.jpg shows closed and exposed wheels beside the reference. The bracket looks busier and darker and hides more gear teeth. The red ring reads clearly. The groups are closer together for the comparison.
- $SWARM_SCRATCH/CK1/floor.jpg shows the finished and open floor. Grey plate seams are fainter than in the reference. The orange hatch and copper wiring stand out.
- Both are software projections. Four game views are listed in look_places.json. No in-game visual review or player verdict.

## Checks and limits

- Named headless checks across revisions covered cockpit inputs and cues, seat, pedals, base, saves, picker, contracts, objectives, completion, manual order, core parts, shelf aims, storage, racks, model location writes and smoke.
- Updated the exact reserve count for the 247 active pieces. Core parts, review rules and runner contracts passed on rerun. Routine batches warned over 60 seconds. No limits raised.
- Direct input verified the brake and ring. An extra aisle check selected the second housing first. After the paired stock fix all ten checks through fitting the first bearing passed.
- No single final run of all cases, GitHub timing or complete mesh audit. The broad mesh check was interrupted. The starting branch's unrelated red cases remain with their owners.
- Bounds through drop and roll span x −8.32 to −6.48, y 0 to 0.39, z 5.80 to 7.50 m. Pit lip gap 1.48 m, stops 0.20 m, installed chest parts at least 1.65 m away along z. Hoist seats start at z 9.40 m.
- Lift ground check passed. Upright crane endpoint estimates leave 0.28 m minimum. Bounds and endpoints cannot prove every loaded route or player approach in every chest state.
- Some motions use standard fitting, including ear placement before bolts and simplified wedge removal. No continuous load simulation or full player journey.

## Next in order

1. Recheck the final head on the named cases and confirm the split cue cases on GitHub.
2. Check loaded hoist and crane paths and yellow line access with the floor parked. Until verified, finish chest lifting and loaded trips before staging the floor. Leave the floor there for the cage.
3. Play the checklist in order before extending the cockpit. Keep chest and power core ahead of the head.

## Questions

- Load Cockpit wheels (`./play.command -- --stage=cockpit_wheels`). Go to **Cockpit wheels**, **STEP 6 OF 12**, **Brake and covers**. Does the stopped tyre make the effect of pulling the ring clear?
- Load Cockpit floor (`./play.command -- --stage=cockpit_floor`). Go to **Cockpit floor**, **STEP 12 OF 14**, **First roll**. Does letting go of the handle stop the floor where you expect?
