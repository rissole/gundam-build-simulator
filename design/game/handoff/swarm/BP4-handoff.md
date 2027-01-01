# BP4 · First bell cooling tubes and hoops

2 January 2027. [Current shift](board.md#current-shift) · [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) · [BP3](BP3-interface.md) · [Drawing](../../../torso/backpack/parts/bell.md).

In progress in `.claude/worktrees/BP4` on `swarm/BP4` from `7ef5a2e68`. Bank stock `37ff698e3`, b5 `4d8848fb4`, hoop stock `1f4e14f8c`. The coordinator holds the seven matching source inputs from BP5 and BPmodels. Leave the temporary copies under `design/torso` and `models/` unstaged.

## Play

Both chapters open on their first step. The first bell stays on the turntable and both engines on their carts. Compact Backpack delivery follows at stage 148.

- 146 Bell cooling tubes (`./play.command -- --stage=booster_bell_tubes`), chapter Bell cooling tubes. STEP 1 OF 2, Tube banks. STEP 2 OF 2, Finish the tubes. Can you reach the last foot screw between the fitted banks?
- 147 Bell hoops (`./play.command -- --stage=booster_bell_hoops`), chapter Bell hoops. STEP 1 OF 3, Small hoop. STEP 2 OF 3, Middle hoop. STEP 3 OF 3, Large hoop. Is it clear when the supports let go?

## Implementation and evidence

- `game/workshop/tools/author_bell.py` and `bell_cooling.py` promote b5 and b6. Both bank pages point to outstanding screws. H-08025 traverses 26 mm high and winds down the last 25 mm. Each hoop needs two halves and both washer, screw and nut sets. Finish each size before reusing its tongue slots.
- `scripts/bell_fit.gd` follows the installed UID through the stroke and a reload. `bell_hangers.gd` unfolds two temporary shoes per half, rotating with the deck. For future second-unit stock BPstock notes a bank stop and forward offset of −.125 m and hoop offsets of −.060 m.
- `game/workshop/verification/BP4/` holds evidence. `b5-supplied.log` and `b6-supplied.log` cover early input trials with supplied progress, a screw reload, a blocked hanger and a single hanging half reloaded after turning. The 60 s warning remains open on setup. Final stage cues, inputs, carry and delivery reload pending. No rendered inspection or player verdict.
