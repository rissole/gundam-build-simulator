# BP4 · First bell cooling tubes and hoops

2 January 2027. [Current shift](board.md#current-shift) · [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) · [BP3](BP3-interface.md) · [Drawing](../../../torso/backpack/parts/bell.md).

In progress in `.claude/worktrees/BP4` on `swarm/BP4` from `7ef5a2e68`. Bank stock `37ff698e3`. The first bell stays on the turntable and both engines on their carts. Keep compact Backpack delivery after the last bell chapter.

- `game/workshop/tools/author_bell.py` and `bell_cooling.py` promote b5. Twelve BP-262 banks hook independently, then each H-08025 traverses the opening and winds down into the plate. Both pages point to an outstanding screw. `scripts/bell_fit.gd` follows the installed UID during a stroke and resumes on load.
- Bell cooling tubes (`./play.command -- --stage=booster_bell_tubes`), chapter Bell cooling tubes. STEP 1 OF 2, Tube banks, then STEP 2 OF 2, Finish the tubes. The first opens at stage start. Check the line of sight to the foot on the last bank.
- Evidence in `game/workshop/verification/BP4/`. `b5-data.log` covers page and layout data. `b5-supplied.log` covers real input with a temporarily supplied wall, including swapped copies, a refused click and screw reload. First cold fixture took 34.5 s. Stopped the chain during leg setup to stay within the command limit. The 60 s warning remains open.
- Next, b6 and the corrected bell exports. Regenerate, run both stage cue walks and inputs from their stages, and check downstream reload. No rendered inspection, player feedback or review yet.
