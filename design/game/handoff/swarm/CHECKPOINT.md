# Checkpoint, 31 December 2026, night

**The swarm runs again** (user, 31 December: resume from the checkpoint, decide implementation questions yourself, follow
the new test strategy in [TESTING.md](../../../../game/workshop/tests/TESTING.md)). Main has none of the work below yet.

## Where the chest is

Branch `swarm/chest-ride` (worktree `ST1`), on GitHub up to `8d939202e`. It holds everything from the chest's other
branches, the core's way in (`core-way`), the red cases (`chest-reds`) and main. In main, chest, backpack, both arms and
head are still blocks; on the branch the chest and the core are the player's own build, on the robot.

Shown on that branch, each by its own case or staged run on the Mac:

- Every crane load of every chest stage was judged for platform, rider and hanger. **That check missed the lift off the
  pickup and the load itself:** the game refused to lift or land the intakes, the cockpit door, the collar, the chest top, the
  hatch and both middle webs. Mended in `6f415ff2b`; the check judges the whole trip now. The left shoulder
  is judged too. The clear sides are in `tools/rider_sides.json`.
- **The whole build runs from the first stage to `complete`** on the merged code (45 save groups, 11 minutes, no failure). It is
  a staged run: most hand work is supplied, so it proves the order, the crane trips and the landings, not the player's hands.
- By real keys and mouse: the belly's pushes, the intakes' pushes, the rear lifting posts, both back plates by hoist, the
  strap that pulls the belly down, both service plugs, the core all the way in, its bolts and plug.

**Pages walked by the manual's own keys (31 December, night), on the branch at `36db73498`:**

- Astra (AC2): 136 of 136 pages in 26 stages, the front, top, hatch, belly, backs, cockpit and left shoulder; 25 were mended.
  Table: `AC2-handoff.md` on the branch. The coordinator (AC1): every page of the "on" stages and of Chest delivery, then core,
  backpack, both arms and pauldrons, and one crane page of each other chest stage.
- Real dead ends mended on the way: loads the crane refused to lift or land, bolts nobody could see, the hoist with no room at
  a shelf, a side plate whose arrows led 9 degrees short of upright, no way shown from the floor to the waist's ropes.
- Not walked since the join: the other pages of the stages from "Chest base" to "Screens". The full run walks them.

**Fresh saves:** `stage-fixtures/4c115b85e1cfe472`, all 45 groups pass, every crane load judged from the lift off to the seat.

**The full run** (GitHub 52966831892, on `8d939202e`): 1,369 of 1,511 cases pass, 142 fail.

- **72 ran into the 180 s limit, one cause:** every frame worked out every empty hole on a moving part in the whole hall, so all
  tests took 1.46 times as long and the game was slower for the player as well. Mended on the branch: aiming takes 9 ms a frame
  instead of 29 (main: 13.5), with the same list of holes in 54 views. Not yet shown on GitHub.
- **70 are real, by cause in four lanes** (packets `RD1` to `RD4` on the branch, each its own worktree and branch `swarm/reds-N`):
  RD1 crane trips and loads (the intake stand blocks the foot's way to the leg), RD2 what blocks machines in the hall (arm bench,
  parts trolley), both Astra; RD3 cases that still describe the old block, RD4 hand movements that fail, both Claude agents.
  Every failed case's log: `~/.local/share/christmas-swarm/red-logs`.
  RD4 is done and merged (`cb8f4193b`, 11 of 11 cases pass).
- **Found by RD4, stops a player, so it comes before main:** 11 web plates and the whole roof stack can't be fetched, because racks
  stand before racks. The page walks didn't see it: they take stock without standing there. Lane `RD5` (`swarm/reds-5`,
  `RD5-packet.md`) moves the hand-carried racks.

## What to finish, in order

1. Backpack, both arms, pauldrons and head land on the built chest: done, merged (`SEATS1-handoff.md`). They are still blocks.
2. Merge `swarm/reds-1`, `-2`, `-3` and `-5`, regenerate in this order with `GODOT_BIN` set: `author_chest_build.py`,
   `author_workshop_blockout.py`, `author_leg_prototype.py`; fresh saves; then main (batch 70).
3. Next batch, both finished and waiting: the second booster engine (`swarm/second-engine`, `BE2-handoff.md`: 27 steps, walked)
   and the head's pages 70 to 98 (`swarm/head-join`, `HD7-handoff.md`: 29 pages, walked). Then the wider plan on the
   [board](board.md): cables from a coil ([CABLES-task.md](CABLES-task.md)), head pages 99 to 113 ([HEAD-resume.md](HEAD-resume.md)).

## Worth knowing

- A staged run places loads for the crane. `stage_fixtures.gd` now judges the platform for each one, fails on a load it
  never judged, and a load that stays behind is an error. `FIND_SIDES=file` writes a clear side for each blocked load.
- Looking at another crane route stows the magnets. A check that does it must give them back (`_back` in
  `crane_ride_check.gd`), or the next steps run with an empty hook and pass.
- To run one staged case without making new saves, set `GUNDAM_STAGE_FIXTURES` to a folder of saves and start the case
  with Godot. A case about a page the old saves never knew needs a fresh save from the stage before.

## Limits

Claude stops at 90% of the week (82% on 1 January, 00:30; resets 4 January). Astra always may run
without its sandbox on this project (user, 31 December), and to 0%
(user, 31 December: "I authorise you to completely send astra to 0"); it had 5% at 00:25 and resets on 6 January. Questions for the user are in the playtest checklist; the older one is still open: smooth the
chest's outer armour as in the approved design?
