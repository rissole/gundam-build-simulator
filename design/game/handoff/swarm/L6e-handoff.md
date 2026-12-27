# L6e • Knee crossover and cable guard

Read [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in main at every recovery. Check the weekly guard, PAUSE and status before transitions and within 15 minutes. Hold on stale data or checkpoint_now. Stop at 35% or a pause.

`swarm/L6e` in `.claude/worktrees/L6d` from a3f04b68. Local implementation fe389e58. [V12 and V09](../../../legs/build-steps.csv) complete the rear channel. LG-511 seats with the LG-512 branch routed into the turret. The trunk stays fitted, the hank disappears and the upper igniter waits. Each collar turns separately. LG-230 needs the clamped lines and tight connections. All six LG-H12230 bolts on shared W-12 washers precede the engines and rear stays. Both engine stages supply this state.

## Changes for the player

Load **Left-leg construction** (`./play.command -- --stage=left_leg_build`). In **Left-leg construction** follow these pages in order.

- **STEP 55 OF 56** “Knee crossover harness”. Are both collars easy to pick from the inner walkway?
- **STEP 56 OF 56** “Cable guard”. Can you reach the far hole nearest the knee from the outer walkway?

Load **Left calf** (`./play.command -- --stage=left_calf`). In **Left calf**, **STEP 8 OF 21** “Hose ends and sensor leads”, can you find both plugs from the floor with the guard fitted?

New titles, diagrams and card names “Knee crossover harness” and “Cable guard”. New parts “LG-511 · Knee crossover harness”, “LG-230 · Cable guard”, “LG-H12230 · M12 × 230 bolt” and short name “M12 × 230 bolt”. New goals “Fit the harness across the knee and turn the collars at both ends.” and “Bolt the cable guard over the pipes and harness.” New row “Turn the crossover collars”. New controls “Thigh harness collar” and “Shin harness collar” use the existing “Turn” and “Turn back” actions. The covered controls disappear. A stale request returns “Leave the %s connected.” with the coupling name. The save check reports “A covered coupling is loose.” for an invalid snapshot. The existing M12 washer text stays.

## Objective checks

In **Left-leg construction**, **STEP 52 OF 56** “Inner hoses and rear clamp” retires its LOW return when LG-504 seats. **STEP 54 OF 56** “Knee feed hoses” retires its own when LG-511 seats. This allows the next HIGH ride on each side. No new controls.

| Page | Objective | Evidence |
| --- | --- | --- |
| 52 | Inner walkway LOW | Stays complete on the harness ride |
| 54 | Outer walkway LOW | Stays complete on the guard ride |
| 55 and 56 | Grip headstock | Already gripped from the cradle trip |
| 55 and 56 | Release clamps | Already released |
| 55 and 56 | Raise leg | Already raised |
| 55 and 56 | Roll rear up | Already rear up |
| 55 | Inner walkway HIGH | Empty hands light LG-511, fetch by E, climb the stair, ride up |
| 55 | Fit LG-511 | Amber and green, 12/12 stands. Loose feed nut blocks fitting |
| 55 | Turn both collars | Thigh 5/5, shin 31/38. Turn back and remake the thigh end. Reload with only that end made |
| 55 | Inner walkway LOW | Lever ride down, page stays complete |
| 56 | Outer walkway HIGH | Guard and both drawers before the lever. Fetch the stacks and guard by E, climb and ride |
| 56 | Fit LG-230 | Amber and green, 29/29 stands. Open collar blocks fitting |
| 56 | Fit six washer and bolt pairs | Bolt before washer refused. All fetched by hand. Both pieces visible from 28, 33, 38, 7, 16 and 20 stands respectively. Reload after three pairs |
| 56 | Outer walkway LOW | Ride down. Page and milestone complete |
| Left calf 8 | Push on all four hose ends | 172, 175, 182 and 186 clear standing places on the floor. Pull one back off and reconnect |
| Left calf 8 | Plug in both sensor leads | 124 and 123 clear standing places on the floor |

## Evidence and next work

The first V07 pass with the new pieces found only 65 and 78 clear places at the sensor leads. Real ray hits identified boxes across the elbow of LG-510, the upper bend of LG-511 and the pressed rim of LG-230. The new cells follow those surfaces. Both leads now pass the original 100-place minimum. The fourth guard hole is at the edge of reach. The test samples at 10 cm intervals. All seven sampled places on that side must show it, and the input test fitted both pieces by click while standing there.

In `game/workshop/verification/regressions-20261227T004014.245965Z`, `cue_left_leg_build_8` passed 56 pages, 207 objectives and three loads. The harness and guard passed 87 real-input checks with two reloads. The floor connections passed 48 checks. `regressions-20261227T003356.424158Z` includes successful shelf and card tests before the final collision change. No wrong picks among 308 views, all 18 cards correct.

In `regressions-20261227T004507.877892Z`, `cue_left_leg_build_7` passed 191 objectives and eight reloads, and `cue_left_calf_3` passed 60 objectives and five reloads. The same run passed 64 knee cylinder checks, 67 armour input checks, 17,055 armour checks, 162 visual model checks, seven source tests and the left calf fixture.

At 11:49 AEDT on 27 December the quota check read 77% remaining. Both final runs ended with unchanged inputs. No jobs remain. Local checks exceeded the routine 60-second warning. No rendered review or player approval. The coordinator owns review, CI, reconciliation of shared workshop generators and the [checklist](../../robot-workshop-playtest-checklist.md). Keep V14 before the engines, E03 and E06 after the matching engines. The shin's lower igniter waits for that work.
