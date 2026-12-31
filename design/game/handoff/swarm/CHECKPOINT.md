# Checkpoint, 31 December 2026, night

**The swarm runs again** (user, 31 December: resume from the checkpoint, decide implementation questions yourself, follow
the new test strategy in [TESTING.md](../../../../game/workshop/tests/TESTING.md)). Main has none of the work below yet.

## Where the chest is

Branch `swarm/chest-ride` (worktree `ST1`), **on this Mac only, not on GitHub.** It holds everything from the chest's other
branches, the core's way in (`core-way`), the red cases (`chest-reds`) and main. In main, chest, backpack, both arms and
head are still blocks; on the branch the chest and the core are the player's own build, on the robot.

Shown on that branch, each by its own case or staged run on the Mac:

- Every crane load of every chest stage was judged as it goes, both shoulders included: platform, rider and hanger are clear.
  The clear sides are in `tools/rider_sides.json`; the layout generator reads them.
- From the belly to the booster's frame the build runs through on fresh saves: the chest flies to the waist, the core
  goes in, the booster is built.
- By real keys and mouse: the belly's pushes, the intakes' pushes, the rear lifting posts, both back plates by hoist, the
  strap that pulls the belly down, both service plugs, the core all the way in, its bolts and plug.

**Not shown:** one run from the start with all of it together, and any review. The saves in
`game/workshop/verification/stage-fixtures/` are older than the code: good for single cases, not proof of the whole.

## What to finish, in order

1. **Backpack, both arms and head meet the built chest.** Their seats belong to the old block chest, so the crane stops and
   a player is stuck at Backpack. Lane SEATS1, worktree `CS1`, branch `swarm/later-seats`; its handoff is `SEATS1-handoff.md`
   there. Until it is merged no save after `backpack` can be made and `engine_trips_test` can't run.
2. Merge that branch, regenerate (`author_chest_build.py`, then `author_workshop_blockout.py`), then
   `run_regressions.py --make-saves`, the affected cases, a review, **one** full run, and main (batch 70).
3. Then the wider plan on the [board](board.md): second booster engine (`BPI5-handoff.md`), cables from a coil
   ([CABLES-task.md](CABLES-task.md)), head last ([HEAD-resume.md](HEAD-resume.md)).

## Worth knowing

- A staged run places loads for the crane. `stage_fixtures.gd` now judges the platform for each one, fails on a load it
  never judged, and a load that stays behind is an error. `FIND_SIDES=file` writes a clear side for each blocked load.
- Looking at another crane route stows the magnets. A check that does it must give them back (`_back` in
  `crane_ride_check.gd`), or the next steps run with an empty hook and pass.
- To run one staged case without making new saves, set `GUNDAM_STAGE_FIXTURES` to a folder of saves and start the case
  with Godot. A case about a page the old saves never knew needs a fresh save from the stage before.

## Limits

Claude stops at 90% of the week (81% on 31 December, 20:40; resets 4 January). Astra is at its 10% reserve and paused until
6 January, so modelling waits. Questions for the user are in the playtest checklist; the older one is still open: smooth the
chest's outer armour as in the approved design?
