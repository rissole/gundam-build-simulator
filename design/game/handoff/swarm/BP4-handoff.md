# BP4 · First bell cooling tubes and hoops

2 January 2027. [Current shift](board.md#current-shift) · [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) · [BP3](BP3-interface.md) · [Drawing](../../../torso/backpack/parts/bell.md).

In progress in `.claude/worktrees/BP4` on `swarm/BP4` from `7ef5a2e68`. Bank stock `37ff698e3`, b5 `4d8848fb4`, hoop stock `1f4e14f8c`, b6 `af1d28048`. The coordinator holds the seven matching source inputs from BP5 `d36d5675d` and BPmodels. Leave their temporary copies under `design/torso` and `models/` unstaged. BPjoin will regenerate the offline registry after BP5’s later BP-274 path correction `a2994d1cf`.

## Play

Both chapters open on their first step. The first bell stays on the turntable and both engines on their carts. Compact Backpack delivery follows at stage 148. New slots and stock invalidate saves from earlier builds under the existing save rules.

- 146 Bell cooling tubes (`./play.command -- --stage=booster_bell_tubes`), chapter Bell cooling tubes. STEP 1 OF 2, Tube banks. STEP 2 OF 2, Finish the tubes. Can you reach the last foot screw between the fitted banks?
- 147 Bell hoops (`./play.command -- --stage=booster_bell_hoops`), chapter Bell hoops. STEP 1 OF 3, Small hoop. STEP 2 OF 3, Middle hoop. STEP 3 OF 3, Large hoop. Is it clear when the supports let go?

## Implementation and evidence

- `game/workshop/tools/author_bell.py` and `bell_cooling.py` promote b5 and b6. Both bank pages point to outstanding screws. H-08025 traverses 26 mm high and winds down the last 25 mm. Each hoop needs two halves and both washer, screw and nut sets. Finish each size before reusing its tongue slots.
- `scripts/bell_fit.gd` follows the installed UID through the stroke and a reload. `bell_hangers.gd` unfolds two temporary shoes per half, rotating with the deck. A hook, post or shoe waits at obstructions on the way in and out. A held stroke saves its progress and continues when clear. For future second-unit stock BPstock notes a bank stop and forward offset of −.125 m and hoop offsets of −.060 m.
- Evidence under `game/workshop/verification/BP4/`. The 23 page and layout data checks passed. Twelve setup jobs through booster_turnover passed on the initial motion code. `supplied.py` loaded that checkpoint from 07dab7657c85a1d6 and ran the ordinary stage fixture job with corrected supports in a separate folder. `bell-setup.log` records 132 checks through Backpack delivery. Keep the 60 s timing warnings open.
- `hoops2.log` passed all 72 input checks in 64.8 s. The first trial asserted the washer ID while the screw was selected. Rerun verified the blocked screw, the exact new refusal on click and recovery. Remaining reruns pending. No rendered inspection or player verdict.
