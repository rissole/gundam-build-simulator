# HS5 • Head stand and first booster engine
## Done
- dd88fbe55 merged ecf4ef515, kept both sets of stock and steps, regenerated layout, model cards and lettering.
- 24a31aec2 added a side view just before drawing the cable into the first clip.
- 1c88c01a1 merged the booster service-bed command and three shelf counts through 597f02107.
- 4ae792ef1 moved BP-214 above the window covers in aisle 8. Booster shelf centres now give 840 correct and 24 wrong in 924 looks, down from 34 wrong. Tightened the test.
- c2afa041e aimed the axle refusal at the nut and matched chamber prompt, cue and swing checks to their display frames.
- No new pages. Head arms remains outside the picker. The six manual-order sections cover 2,982 rows.
## Evidence in $SWARM_SCRATCH/HS5/
- summary.txt records 125 named passes across serial runs and targeted reruns, including runner_contracts, manual order, completion, objectives, picker, smoke, head inputs and cues, booster builds, cues, storage and rides.
- All first card aims passed. bays.log found no duplicate addresses or families in 1,171 occupied positions. All 136 head addresses are distinct.
- frame.jpg and wiring.jpg compare software projections of the game meshes at player cameras with the approved pictures. No rendered HUD or player verdict.
- All eleven look_places.json positions have room for the player and a floor underfoot. See head_frame.out, head_signals.out and the camera labels on the sheets.
- frame.jpg shows head-stand-plate, head-stand-pilot, head-hub-bolts, head-gate-braces and head-gates-home. The braces read clearly. The close views crop the rails and the dark screw recesses are harder to distinguish.
- wiring.jpg shows head-box-guides, head-box-boards, head-fan-spin (hub and spin prompt), head-box-seated (hub face on), head-first-clip (Cable run, row 2) and head-post-clips (Keepers).
- The fan cylinder hides some blades from above. The first clip clears the diagonal brace in the side view but is small. The cable is easier to follow at Keepers.
## Limits and remaining uncertainty
- Fresh boot measured 62 islands and 8 gaps. Core inserts gave 64 and 9. Frame, signals and Range finder gave 60 and 10 each.
- Normal service, joined, head and crown rides passed. engine_trips_test passed 17 checks with the finished engine on its cart.
- In scratch I also activated the actual stand and hoist early. All four rides cleared them. Only the extra layout assertions in joined_ride.out and crane_ride_head.out failed.
- Service gave 65/8 and joined gave 66/8 with core inserts (over 65, within 68). Crown gave 61/10. The game normally unpacks the stand after crown retention.
- Head entry with backpack inserts gave 65/12 before adding the stand and 66/12 with it. Both exceed ten gaps. Four 0.14 m gaps lie between backpack jaws and crossbeams. See limits.out.
- With the stand up, fitting the baseplate or either side insert gave 62/8 and the top gave 64/10. See insert.out. No limits changed.
- These runs cover the tested paths with stationary equipment. Simultaneous hoist and crane motion is unproven.
## Next
1. Review the backpack jaw gaps at Head entry with the rig owner before changing accepted hardware or staging.
2. Recheck the later booster review fixes after main takes them. This run includes booster changes through 597f02107 only.
3. Keep Head arms withheld pending the remaining work starting at page 50.
## Questions
Does the ten-gap limit also govern the inherited backpack setup before changing inserts? I kept that result red.
