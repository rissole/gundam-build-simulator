# Checkpoint, 1 January 2027

**The swarm runs again** (user, 31 December: resume from the checkpoint, decide implementation questions yourself, follow
the new test strategy in [TESTING.md](../../../../game/workshop/tests/TESTING.md)). **The chest and the power core are on main (batch 70).**

## Start here (1 January, 09:30 AEDT)

One thing is in flight: **the second full run of batch 71**, GitHub 53041418292 on `150df7b3b`.

- Attempt 1 has no result: all 49 save jobs passed, but GitHub's machine was a third slower and the job met its 20 minute limit in the
  same second, so no test part started. Attempt 2 is the same commit, started 08:52 AEDT; the last full run of the branch took an hour.
- **At 09:26 half its parts were done, one red:** part 22, `engine_star_test`: "one more click drives every remaining screw" and "one pocket
  identity per hole". Cause not looked at yet. Read the other parts when the run has ended.
- **Once green:** merge the branch to main as batch 71 (review and affected tests first, by the board's merge rule), update this file and the
  [board](board.md), then item 4 below.
- **Red:** `reds.sh 53041418292 DIR PART...` prints the red cases of each red part. Mend them on BE2, run each case on the Mac, and only
  then the next full run.
- **Don't dispatch a blank run on `swarm/second-engine` while this one runs:** it cancels it. The branch has moved on past `150df7b3b`
  by the workflow, the runner and documents only, so the run still speaks for the game.
- **Main** has batch 70 and no full run of it yet. Its scheduled one starts at 00:17 UTC (11:17 AEDT): read it, the chest is judged there.

**New: GitHub keeps the staged saves between runs** (user: yes, 1 January). Shown on GitHub with a short chain of five
saves (run 53046100606): cut off by its limit it kept the four whose jobs had passed, the rerun made the fifth, the next made none. Not yet
seen with all 49. How it works:
[TESTING.md](../../../../game/workshop/tests/TESTING.md), "Staged-save fixtures". Main gets it with batch 71. The gain is reruns and
changes to tests, tools and documents; any change to game code, layout or parts still makes all saves again, 14 to 18 of the 20 minutes.
If a full run meets the limit again, rerun its failed jobs: it carries on (on main only once batch 71 is there). The limit itself stays (AGENTS.md).

The helper scripts (`push.sh`, `reds.sh`, `wait-runs.sh`, `gh-test.sh`, `new-worktree.sh`, `astra-lead.sh`) are kept outside the project
in `~/.local/share/christmas-swarm/checkpoint-2027-01-01`. Three of them, `astra-*.sh` and `gh-test.sh`, name the old scratch folder: set it first.

## Where the chest is

On main: the chest and the core are the player's own build, and they go onto the robot. Backpack, both arms and head are still blocks;
they land on the built chest.

Shown before the merge, each by its own case or staged run on the Mac:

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
- **70 are real.** Four lanes mended them by cause (RD1 crane trips, RD2 the hall, RD3 cases about the old block, RD4 hand movements)
  and RD5 moved racks so that a player can walk to every number. All five are merged on the branch (`6e5708c2a`); each case passed in
  its lane, and nine hall checks pass on the merged code. Handoffs `RD1` to `RD5` are on the branch.
- Both RD1 and RD2 moved the intake stand; RD2's place is kept (west end of the chamber bed). The foot, cup and intake trips have to be
  judged again on it: the fresh saves and `trips_foot` do that.
- After the merge every crane load from the chest's roof to the finished chest was judged again; CH-922 and CH-932-A needed other rider
  sides (`rider_sides.json`), because RD1 moved the front's stand and RD2 the crossbar's rack.
- **The floor hoist at the roof's rack**, driven by keys, could take a plate but not turn with it: the ready-made head's two sides stood
  1.5 m before the rack. They stand north of the head's baseplate now, the crown 0.7 m further east (`author_head.py`). New cases
  `floor_hoist_roof_input_test` and `floor_hoist_slot_input_test`. A held turn on the spot now says why.
- **The hall is full:** 60 islands of 60 allowed. New equipment stands at a wall or joins what is there. This binds the second engine
  and the head's bench when they merge.
- **Known and left:** the ready-made arms' ring bolts and drives stand in the built shoulder. The arm the player builds replaces
  them; `shoulder_content_test` names exactly these.

## What to finish, in order

**Player feedback (user, 1 January), built on `swarm/player-feedback` (worktree HS1), not merged:** CD1 to CD4 and CD6 of the [chest delivery playtest](../../robot-workshop-playtest-checklist.md#chest-delivery-played-by-the-user-2027-01-01). CD5 waits for the user's design.

1. Backpack, both arms, pauldrons and head land on the built chest: done, merged (`SEATS1-handoff.md`). They are still blocks.
2. **Batch 70, done.** Full runs of the chest on GitHub: 142 red, 94, 12, then 1 (run 53026255526 on `fa0fb8397`, 1,514 pass). The last was
   `chest_beam_fixings_input_test`, out of time: it walked to spots with no view of the part. The hand cases ask a ray first now
   (`kit/bed_input.gd`, `3912025f2`), and all 145 cases that use the helper pass on the Mac. There was no fifth full run; main's own next one
   covers it.
3. **Batch 71** in worktree BE2, branch `swarm/second-engine`: the second engine and head pages 70 to 98 (`swarm/head-join` and
   `swarm/head-bowl` are both in it). First full run 53027261153 on `69256dc4a`: 28 red in 11 of 32 parts. Causes found: the finger cases
   expect the range finder on its shelf, and the head has it by then; the engine cart parked itself on a load; `manual_order` swapped the
   crane's load by halves; the plate rack has four tiers now; eight walks ran out of time. Mended in `56f110eea` and `150df7b3b`.
   **Second full run: 53041418292 on `150df7b3b`, attempt 2, see "Start here".** After any merge regenerate in this order with `GODOT_BIN`
   set: `author_chest_build.py`, `author_workshop_blockout.py`, `author_leg_prototype.py`, and read their zone check: NEW is a fault.
   `push.sh` takes the worktree's NAME (`push.sh BE2`) and scans for about nine minutes: check the remote commit before a run.
4. Then the wider plan on the [board](board.md): cables from a coil ([CABLES-task.md](CABLES-task.md)), head pages 99 to 113
   ([HEAD-resume.md](HEAD-resume.md)).

## Worth knowing

- A staged run places loads for the crane. `stage_fixtures.gd` now judges the platform for each one, fails on a load it
  never judged, and a load that stays behind is an error. `FIND_SIDES=file` writes a clear side for each blocked load.
- Looking at another crane route stows the magnets. A check that does it must give them back (`_back` in
  `crane_ride_check.gd`), or the next steps run with an empty hook and pass.
- To run one staged case without making new saves, set `GUNDAM_STAGE_FIXTURES` to a folder of saves and start the case
  with Godot. A case about a page the old saves never knew needs a fresh save from the stage before.

## Limits

Claude stops at 90% of the week (84% on 1 January, 04:30; resets 4 January). Astra always may run
without its sandbox on this project (user, 31 December), and to 0%
(user, 31 December: "I authorise you to completely send astra to 0"); it had 2% at 02:12 and resets on 6 January. Questions for the user are in the playtest checklist; the older one is still open: smooth the
chest's outer armour as in the approved design?
