# L6f • Calf engine connections

Read [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in main at recovery. Check PAUSE and status before transitions and within 15 minutes. Hold on stale data or checkpoint_now. Stop at 35% or a pause.

`swarm/L6f` in `.claude/worktrees/L6d` from 1b133103. Implementation 7c769c7a. [V14, E03 and E06](../../../legs/build-steps.csv) add both hose pairs and both igniter plugs on the left leg. LG-506-B stays fitted between its first placement and the push home. LG-506-A follows the three-part approach from the side. Each ring needs all six bolts before its connections. The crane still takes the player's engine from Workbench 2 and the prepared second unit from the stand. Both hanger rails wait for the lower grip and igniter.

## Player checks

Load **Left-leg construction** (`./play.command -- --stage=left_leg_build`). In **Left-leg construction**, **STEP 57 OF 57** “Lower engine feed hoses”, can you see where to seat the long pair from the inner walkway?

Load **Left calf** (`./play.command -- --stage=left_calf`). In **Left calf** follow these pages in order.

- **STEP 3 OF 23** “Upper engine connections”. Can you tell where to plug in the upper igniter once the hoses settle?
- **STEP 6 OF 23** “Lower engine connections”. Can you reach the grip near the foot from the inner walkway?
- **STEP 10 OF 23** “Hose ends and sensor leads”. Are both sensor plugs still easy to find from the floor?

New page and diagram titles are “Lower engine feed hoses”, “Upper engine connections” and “Lower engine connections”. New goals are “Feed the lower hoses behind the shin and seat the pair on the feed manifold.”, “Fit the upper feed hoses from the side, then plug in the upper igniter.” and “Push the coupling block onto the lower engine, then plug in the lower igniter.”

New stock names are “LG-506-B · Lower engine feed hoses” and “LG-506-A · Upper engine feed hoses”. Short names omit the part numbers. New rows are “Plug in the upper igniter”, “Push the lower coupling block home” and “Plug in the lower igniter”. New controls “Upper igniter plug”, “Lower coupling block” and “Lower igniter plug” use the existing “Plug in”, “Unplug”, “Push on” and “Pull off” actions.

New refusals are “Wait for the upper feed hoses to seat.”, “Fit the upper engine feed hoses first.”, “Bolt down the lower engine first.”, “Unplug the lower igniter first.” and “Push the lower coupling block home first.” The stage check adds “Fit the lower engine feed hoses.” The save check adds “Seat the lower coupling block before connecting the igniter.” Existing gates name the uncovered connection to make first and hide the control under a fitted cover.

## Objectives

| Chapter and step | Objective | Verification |
| --- | --- | --- |
| Left-leg construction 55 | Inner walkway LOW | Stays complete after LG-230 seats so V14 can raise that walkway |
| Left-leg construction 57, Left calf 3 and 6 | Grip the headstock | Already gripped |
| Same three pages | Release the clamps | Already released |
| Same three pages | Raise the leg | Already raised |
| Same three pages | Roll rear up | Already rear up |
| Left-leg construction 57 | Inner walkway HIGH | Empty hands cue LG-506-B. Fetch the pair with E, climb the stairs carrying it and ride to HIGH |
| Left-leg construction 57 | Fit LG-506-B | Wrong pair refused. Amber and green by the bend near the manifold, 17/17 stands. Reload with the lower block parked |
| Left-leg construction 57 | Inner walkway LOW | Ride back to LOW. The block waits for the lower ring |
| Left calf 3 | Inner walkway HIGH | Fetch LG-506-A from the drawer. Ride from LOW in the input case. From the ring bolts the walkway is already HIGH |
| Left calf 3 | Fit LG-506-A | Blocked before the ring bolts. Amber and green from the side, 42/76 clear views. Click to fit. The pair slides in under the manifold, then 130 mm rearward and 29 mm onto the ports |
| Left calf 3 | Plug in the upper igniter | Wait through the guided fit. Work the exposed end left by V12, 40/40 views, 36 in aim. Reload with only this plug home. The second engine protects the plug |
| Left calf 6 | Inner walkway HIGH | Remains up for access after the second ring |
| Left calf 6 | Push the block home | No push before the ring bolts. Reach the exposed grip from 5/5 stands. The parked pair moves 80 mm at its free end. Reload with the lower plug open |
| Left calf 6 | Plug in the lower igniter | Refused before the push. 11/14 views and 10 in aim. The plug secures the block and lets both hanger rails go on. Reject a saved plug with a loose block |


## Evidence

In `game/workshop/verification/regressions-20261227T012954.751319Z`, all 15 cases passed with unchanged inputs. Both stage fixtures passed 27 checks. Real input covered 30 V14 checks and 46 E03/E06 checks including three reloads. Both engine crane rides, ring hardware and hanger rails passed 68 checks. The supported return passed 61 and the cylinders 64. The floor test now loads **Left calf** and supplies both engines, hoses and hangers before V07. All 43 checks passed.

| Left calf 10 | Floor positions in aim |
| --- | --- |
| Push on the four hose ends | 173, 177, 183 and 188. Pull one off and remake it |
| Plug in both sensor leads | 123 and 122 |

The same run passed 241 content, 504 manual, 17,055 armour, 162 model and nine engine source checks. Stock passed all 20 leg cards with 316 correct, zero wrong and 20 empty picks out of 336 shelf views. The hall passed 1,171 checks. The separate lettering check matched 689 cards on 13 sheets and 31 signs. The generators retained six known zone violations.

Aiming at the foot end during V14 gave no standing room with the long pair in hand. The bend gives 17 clear stands. LG-440's old collision boxes filled the view under its end ribs. The revised cells follow the feet, ribs and web. Work the loose upper plug from its waiting position. At the socket itself there were only six reliable views. Taking the loose end switches to the routed branch for the last 25 mm of travel. LG-506-B uses its two authored poses with the hose bend flexed between them. Its seated mesh and the routed LG-512 branches come directly from the shin model in the coupling controller. The stock registry maps the parked twins.

## Checkpoint

In `game/workshop/verification/regressions-20261227T013421.265844Z` all five cases passed with unchanged inputs. The cradle ride passed 135 checks. The four cue walks covered the following objectives, including each prerequisite already met.

| Case | Objectives | Saves loaded |
| --- | --- | --- |
| cue_left_leg_build_8 | 214 | 4 |
| cue_left_calf_1 | 24 | 10 |
| cue_left_calf_2 | 64 | 13 |
| cue_left_calf_3 | 74 | 5 |

At 12:37 AEDT on 27 December the guard read 67%. Both runs exceeded the 60-second routine warning at 255 s and 194 s total. The slowest case took 56.9 s. No rendered review or player feedback. The coordinator committed the 31 implementation paths. Regenerate shared layout and lettering after combining the stock sources. The coordinator owns reconciliation with BPI1, review, CI, publication, checklist and retirement of the [shin wiring handoff](../../../legs/SHIN-WIRING-HANDOFF.md).

## CI follow-up on 7c769c7a

Routine run 52039284166, shard 2, failed the authored manual check. Local reproduction in `game/workshop/verification/regressions-20261227T015349.732597Z` reported the three new commands as unknown. The test read only the armour file. It now gets the combined leg and engine controls from the workshop fixture. An added check requires the validator to reject a missing coupling command. Game behavior and wording are unchanged.

In `game/workshop/verification/regressions-20261227T015411.028961Z` the manual objectives passed 585 checks and the manual walk passed 504. The runner took 6.6 s with unchanged inputs. At 12:54 AEDT on 27 December the guard read 64%. Godot 1 returned to Aisle. The test and handoff are ready for the coordinator to commit and rerun CI.
