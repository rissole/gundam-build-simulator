# BP12 · First bell turnover

2 January 2027. [Current shift](board.md#current-shift) · [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) · [Interface](BP5-interface.md) · [Rig](../../rig-redesign/bell.md#turnover).

Worktree `.claude/worktrees/BP5` on `swarm/BP12` from `24de1a2a1`. First bell only. One BP-276 finishes the 199-piece transfer. Both engines stay on separate carts, and the compact Backpack follows. No Swap here.

## Bell turnover

Stage 152 and chapter **Bell turnover** (`./play.command -- --stage=booster_bell_turn`). New picker line “Turn the bell onto the cradle, fit the neck seal and roll the bell.” All five pages are new.

1. STEP 1 OF 5 **Bell cradle** opens at load. “Turn the table home. Park the mobile platform clear and pin the cradle rails.”
2. STEP 2 OF 5 **Lifting jaws**. “Lower the frame over the lip and pull the bar to lock all four jaws.”
3. STEP 3 OF 5 **Turnover**. “Lift the bell. Pull down on the pins, select the right cradle and turn the rake wheel.”
4. STEP 4 OF 5 **Right cradle**. “Land on the rollers. Hold the catch grip, release the magnets and lift the frame clear.”
5. STEP 5 OF 5 **Neck seal**. “Press the seal into the groove from the mobile platform. Step down and pull the rim one full turn.”

## Pilot in progress

Evidence under `game/workshop/verification/BP12/`. The isolated `seed.py` setup takes BP7’s supplied stage9 progress, adds the unopened seal, stowed machine states and selects the new next trip. Earlier progress proves staging only. The live controls use the player input harness on the stated deck or floor, with long moves and standing positions supplied. The tests have no player saves, rendered review or player feedback.

- First pilot `cases-20270101T225130.862911Z` reached frame extraction after testing a supported return. The pivot assertion during all six strokes still needs rechecking after the crane brakes. Seal pilot `cases-20270101T225210.137783Z` passed 35 checks including the full rim proof and an isolated reload. BPbed repair, revised tests, cue walk and stage generation pending.
- Workshop route, stock, floor approaches and source studies in `verification/bp12-route/`. Rebuild bell assets, workshop layout, parts catalogue and lettering together. Request fresh review through the coordinator before integration.
