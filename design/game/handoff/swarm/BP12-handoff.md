# BP12 · First bell turnover

2 January 2027. [Current shift](board.md#current-shift) · [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) · [Interface](BP5-interface.md) · [Rig](../../rig-redesign/bell.md#turnover).

Worktree `.claude/worktrees/BP5` on `swarm/BP12` from `24de1a2a1`. First bell only. One BP-276 finishes the 199-piece transfer. Both engines stay on separate carts, and the compact Backpack follows. No Swap here.

## Bell turnover

Stage 152 and chapter **Bell turnover** (`./play.command -- --stage=booster_bell_turn`). New picker line “Turn the bell onto the cradle, fit the neck seal and roll the bell.” All five pages are new.

1. STEP 1 OF 5 **Bell cradle** opens at load. “Turn the table home and park the mobile platform clear. Raise the cradle and pin the crossbars.”
2. STEP 2 OF 5 **Lifting jaws**. “Lower the frame over the lip. Pull the jaw bar and engage the magnets.”
3. STEP 3 OF 5 **Turnover**. “Lift the bell. Pull down on the pins, select the right cradle and turn the rake wheel.”
4. STEP 4 OF 5 **Right cradle**. “Land on the rollers. Hold the catch grip, release the magnets and lift the frame clear.”
5. STEP 5 OF 5 **Neck seal**. “Press the seal into the groove from the mobile platform. Lower the platform, step off and pull the rim one full turn.”

## Local evidence

Evidence under `game/workshop/verification/BP12/`. Initial gameplay checks at `7d7042b88`, then corrections at `461591ce6` and targeted rechecks at `35f04421c` and `e161045ed`. The final game cradle at `03da0c249` has SHA-256 `ab1564e2980febeecca6797eebf21c964a9bc62d2f7a325144bdd2dbb204097e`, matching the BPbed repair. The index pin withdraws before the grip turns. The revised guide keys, folded noses and sleeve clearances use the same load planes.

- Supplied boundaries are isolated from ordinary stage saves. `seed.py` adds one unopened seal and stowed machine records to the preceding packet’s supplied progress. From the supplied chamber turnover, `generated.py` produced the new Bell turnover and Backpack delivery saves by running through the build sequence. The 158 checks in `cases-20270101T225731.151087Z` passed. They cover staging with the earlier bed mesh. Bell turnover took 3.3 s of 88.6 s total. Keep the 60 s warning open. The earlier bell stages in `stages` use the supplied BP7 stage9 starts with unopened stock.
- `cases-20270101T230340.154128Z` passed 78 turnover checks from the generated start. Normal-speed obstruction stopped a haul at 3.67° and a blocked catch prevented release. Empty frame docking stayed blocked with the mobile platform at each of the three work stops. All six strokes retained the trunnion centre. The 60.4 s warning remains open, including 22.9 s boot and 31.6 s play. The test supplies long flight segments using the normal sweep and places the operator at standing surfaces. The floor controls, rider controls, brakes, return, pickup, release and withdrawal use input.
- `cases-20270101T230444.112297Z` passed 35 checks from the generated turnover start. The transfer to the right saddle is supplied in this case. E took BP-276 from the rack. A click from the mobile deck at x3.77, z.30, height 1.65 m inserted the seal. From the floor to the south, 11 separate pulls completed the proof. An isolated save and reload preserved the seal and both carts.
- `cases-20270101T230249.501249Z` passed 22 checks from generated stage 153 **Backpack delivery** (`./play.command -- --stage=backpack`). Both 154-slot engines remained on their own carts. The fitted bell gained only BP-276 between the two boundaries. Supplying compact delivery and saving then reloading retained all three sets of fitted identities and the locked right saddle. The manual resumed at **Left-arm delivery**, STEP 1 OF 8 “Bring the arm rig to the Limb Bay”. **Arm mast** is a separate standalone demo in the picker.
- `data.log` records 15 page, 14 layout, 28 review-rule, 3 text and 39 runner checks, all passing before the bed repair. The combined 61.4 s warning remains open. The author check with the repaired asset passed in `author2.log`. Layout regeneration matched byte for byte with 718 solids, 60 equipment frames and six known zone issues. Workshop studies are in `verification/bp12-route/`.
- The opening chapter cue walk (`cases-20270101T230714.469579Z`) passed four pages and 28 objectives, including ten reloads and four parts taken first. Keep the 82.0 s warning open.
- Headless geometry before the review corrections passed all six stages. See `geometry-final/<stage>-geometry.json` and `geo-final-<stage>.log` for foot and booster_bell, booster_bell_mouth, booster_bell_fill, booster_bell_shield and booster_bell_turn. The last five used explicitly supplied starts. Counts of placement pages seen were 2, 1, 1, 2 and 1. The turnover stage's other four pages have controls only. Each stage had ten walk warnings. Foot also reported F15. Shield and foot took 62.6 s and 84.6 s. No bell warning or failure.
- After review, `cases-20270101T231927.162466Z/bell_turnover_test.log` passed 90 checks in 53.8 s on `35f04421c`. The test starts with the last lip screw complete and supplies a table one turn from home. It hauls on the rim from the north deck and checks that the key permits the lift. A physical catch obstruction keeps its target amber, stays quiet on aim and shows the red refusal on press. The target turns green once clear and stays green during the pull. A short lift leaves the collar around the neck with its raised destination lit. From the teleporter pad the test selects **Backpack delivery**, STEP 1 OF 6 “Bring the backpack to the heavy module rig” through the live chapter binding. A save, reload and console return keep the same hook and load. The seal stays gated until withdrawal. The revised author and all 15 page data checks passed (`pages2.log`).
- In `e161045ed` reboarding keeps the current receiver when its adapter still supplies an extraction target. The target display already reads that target before considering the shared raised flag. Teleporter access and boarding both use `crane_ride.trip()`. The service crane script matches `24de1a2a1` byte for byte. Static review selection from `630574234` returned to the same six stages above, with 11 named bell pages plus the full foot stage (`recall-scope.log`). The geometry reports predate these control corrections.
- At `e161045ed`, `cases-20270101T232328.175166Z/bell_turnover_test.log` passed 90 checks, including reboarding after changing the manual and reloading. `cases-20270101T232434.428586Z/bell_seal_test.log` passed 35, including the lap with clearance previews. Both used the generated turnover boundary with unchanged inputs. Keep the 61.7 s and 65.3 s warnings open. These two cases precede Workshop’s separate correction for the BP-276 shelf clearance found by the wider parts hall test. Check the updated shelf independently.
- These are isolated headless checks. No complete fresh start, rendered inspection or player verdict. The coordinator owns the fresh review, final batch checks and merge.

## Objective evidence

First review revisions on 2 January changed the first, second and fifth goals to the final wording above. Earlier draft → final changes follow.

- “Turn the table home. Park the mobile platform clear and pin the cradle rails.” → “Turn the table home and park the mobile platform clear. Raise the cradle and pin the crossbars.”
- “Lower the frame over the lip and pull the bar to lock all four jaws.” → “Lower the frame over the lip. Pull the jaw bar and engage the magnets.”
- “Press the seal into the groove from the mobile platform. Step down and pull the rim one full turn.” → “Press the seal into the groove from the mobile platform. Lower the platform, step off and pull the rim one full turn.”

The branch cue walk (`cases-20270101T230529.061788Z`) visited 17 objectives and restored 16 saves across all five pages. Home was already met. Keep the 99.6 s warning open. Save and reload checks accounted for 63.2 s. The walk supplies machine stops between cues. The last column records separate input checks. Empty hands expose the machine cues except for the stock fetch.

| Chapter step and objective | Cue on opening | Separate input or setup |
| --- | --- | --- |
| 1.1 Home | Already met on stage entry | Turned post-lip fixture lights the rim. Drag from the north deck to key it home |
| 1.2 Raise | Floor palm | Hold, release to arrest, resume both rails |
| 1.3 Pin | Crossbar grip | Drag across, pins travel last |
| 2.1 Call | Teleporter | Board from console |
| 2.2 Pickup | Operate | Fly off centre, green approach then C for centred descent |
| 2.3 Grip | Jaw bar | Pull the T-bar, refused magnet press before the jaws lock |
| 2.4 Engage | Magnet switch | Engage all four, lift, return to table with the load retained |
| 3.1 Roll | Operate, then pins | Lift to green, haul with separate grips, restore a partial rotation |
| 3.2 Slew | Selector | Wrong side refused, correct side to its stop |
| 3.3 Rake | Wheel | Circle the wheel to align both detents |
| 4.1 Carry | Operate | Fly the turned payload over the roller seat |
| 4.2 Land | Operate | Green approach, C brings three shoes down |
| 4.3 Lock | Catch grip | Obstruction stays amber and refuses on press. Hold on green until all three dogs engage |
| 4.4 Release | Magnet switch | Early release refused, the unlocked chuck retracts after release |
| 4.5 Clear | Operate | Short lift, leave, change page, reload and reboard, then Space clears the collar before fitting |
| 5.1 Fit | BP-276 in aisle nine | Fetch with E, one lit target, 1/1 green, click from mobile deck |
| 5.2 Lap | Rim handhold | Step down, separate pulls, restore a partial lap and brake at the key |

## Text for the playtest checklist

New names and verbs are “Booster bell”, “Right cradle”, “Cradle”, “Raise”, “Crossbars”, “Pin”, “Catches”, “Lock”, “Bell lip”, “Turn”, “bell cradle”, “lifting frame”, “Jaw bar”, “Pull”, “Roll pins”, “Haul”, “Cradle selector”, “Select”, “Rake wheel”, “BP-276 · Neck seal”, “Neck seal” and “carbon composite”. The stage and page lines are above.

New commands are “Raise the cradle”, “Pin the crossbars”, “Pull the jaw bar”, “Roll the bell over”, “Select the right cradle”, “Turn the rake wheel”, “Lock the catches”, “Lift the frame clear” and “Turn the bell one lap”. The crane uses “Teleport to crane”, “Ride the hook onto the booster bell”, “Engage the magnets”, “Carry the load into position”, “Hold C to land it” and “Release the magnets”. Home retains “Turn the table home”.

Direct refusal and validation lines are “Finish the lip”, “Move the mobile platform”, “Lower the mobile platform”, “Step off the platform”, “Wait for the jaws”, “Turn the bell”, “Already there”, “Engage the magnets”, “Wrong side”, “Finish the second engine”, “Wait for the mallet”, “Land the bell”, “Get on the platform”, “Fit BP-276”, “Lower the platform”, “Lift the frame clear”, “Invalid lifting frame position.”, “Invalid bell cradle position.” and “Roll the bell a full turn.” Existing shared refusals remain in use.
