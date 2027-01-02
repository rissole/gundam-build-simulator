# Checkpoint, 2 January 2027

The swarm is stopped. Codex had 1% of its week left at 17:32 AEDT and resets **8 January, 18:27 AEDT**. No jobs are
running on this Mac. Older checkpoints and their evidence: [archive](../../history/swarm-checkpoint-20270102.md).
Read [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) first.

## Where things stand

| What | State |
| --- | --- |
| On the robot | Nothing new this shift. Backpack and both arms are still blocks, the neck is bare, the head is on its stand |
| Local main | Both booster bells (200 pieces each), bell turnover, the LG-511 cable trial. About a third of the backpack's 4,243 pieces |
| `swarm/BP14join` `a2cf042ef`, in BPmodels | Swing arm pages 1 to 10, 48 pieces, each packet reviewed. Combined review **not finished**. Not on main |
| `swarm/BP20` `903349484`, in BPnose | Page 11, Upright. **Blocked**, see below. BPmodels holds the same change as 28 uncommitted files (only `cases_boosters.py` differs) |
| `swarm/BPswiveldrawing` `d9dd2b58e`, in Cables1 | Swivel drawing corrected, independent review unfinished. No modelling yet |
| GitHub | `main` is still `7e21bfeb7`. Local main is on test branch `test/main-20270102`. [Full run 53279265244](https://github.com/rissole/gundam-build-simulator/actions/runs/53279265244) on `7da60ce70` is **green**, all 32 groups. Only documents changed after it |

## On resume, in this order

1. **Push GitHub's `main`** if the user has said yes by then and it is not done. Scan first. The scheduled runs test the
   old `7e21bfeb7` until that happens. They make every save afresh: the saves job took 18 of its 20 minutes at four saves
   at once, so the next batch of stages needs that job split. Do not raise its limit.
2. **Fix aisle 9 in BPnose.** The two new shelves hide the first beam flange (BP-380), so the swing arm cannot be started
   standing up.
   - Measured on 2 January, aiming along the flange: with BP20, standing picks the plate bin (BP-372) from 0.7 to 1.9 m.
     Crouching works from about 1.1 m. With BP19, standing fails at 0.7 and 0.9 m and works from 1.1 m, so **pages 1 to
     10 have a milder case of it**. Probe and output: `game/workshop/verification/aisle9-probe`.
   - The blocked strip is wider than the 200 mm shelf card, so a smaller card may not cure it. Find what the aim hits.
   - Recommended: put BP-372 and H-24170 in another bay. This bay has 840 mm for seven shelves. Restore the gap in
     `tools/swing_storage.py` and make `test_workshop_layout.py` guard the view of each part, not only card overlap.
   - Then regenerate, run `swing_beam_test`, check every moved part's pickup, and repeat the review. No test bypass.
3. **Finish `swarm/BP14join`.** Bring the fix in, replacing the 28 uncommitted files. Keep the separate cheek ride
   registrations and the delivery check on the last page. Run the combined review (34 cases and 16 stages were planned for
   the ten pages), then merge to main.
4. **Tidy.** Once merged, remove BP4, BP5, BPhardware and BPnose after saving their evidence.
5. **Swivel drawing.** Finish the independent review and check the model limits before any modelling.

## Waiting for the user

- A yes or no to pushing local main to GitHub's `main`.
- Play the [knee cable trial](../../robot-workshop-playtest-checklist.md#knee-crossover-trial-2027-01-02). No other cable changes until then.
- Whether every remaining backpack piece needs its own hand-built page before the backpack goes on the robot. This shift
  used about 82% of a week for some 375 pieces. At that rate the backpack alone needs about six more weeks of quota.
- Design of the head fitting and of CD5. CD1 to CD4 and CD6 await play.

## Changed after the swarm stopped

The first full run of local main failed 12 cases. Fixed on 2 January in `ea3d40ef6` and `7da60ce70`:

- **Ring stands repacked** ([positions](../../workshop-upper-body/bell-placement.md)). They shut the floor hoist out of the
  chest's back and roof racks. Keep X west of .36 clear at Z 33 to 37. The hoist's driver turns there.
- **Bell turnover ride** uses the shared standing spot. Every spot nearer the load puts a crane control behind the rider.
- **Cradle and turnover models** rebuilt without shared faces. `bell-turnover/build.py` now cleans its own `.blend`. Before
  that it saved a home folder path, which the privacy scan caught before the push.
- **Checks corrected:** the lift waits for a rolling part by design, the bells follow the second engine, a bell stands in the
  arm rig's way, and a finished bell's pickup marks are checked in `bell_turnover_test`.

## Keep

- Compact backpack delivery, both engine carts and both arm blocks stay until the real builds can be delivered.
- No rendered review or diagnostics without a request. Never publish M7, M3 or M2 history. The repository is public: run
  `game/workshop/verification/tools/swarm-check-private.py RANGE` before any push.
- Set `GODOT_BIN` and put Godot on PATH for the generators. Without it `author_leg_prototype` and `author_hip_build`
  fail their `--check` for no real reason.
- The 60 s timing warnings and the rack access warnings stay open. Details are in the archive.

## Head pages 99 to 113

HS12 is on main. The [three new stages](../../robot-workshop-playtest-checklist.md#head-power-face-and-crest-2027-01-01) finish the stand build through the yoke on the bench. No fitting, no rendered review of these pages, no player verdict.

- First pass `5695731e7` failed the lower cheek screw and nut on both sides and the second yoke grip from the floor. Follow the cheek slope with the collision boxes and lift from the exposed lip of the yoke. Keep the global sight and reach rules. Runs 53119020820 and 53119024057 reproduced the grip and cheek failures.
- Run 53119002119 projected 834 s for staged saves against the 780 s budget. Now the late stand saves its intermediate pages as it builds, with the independent jobs retained for cached boundaries. The budget stays. Run 53120657362 passed. Local staging from the supplied bridge passed 50 checks.
- The first dispatch 53118906985 started no jobs. Split long lists of names. Check `run_review.py`'s actual selection after fixes and add the new cue walks explicitly. The head data lives in `assets/head/eye-build.json` and the reviewer's changed-page table can miss those pages.
- On `443332032`, all 88 distinct active objectives passed the local cue walks from supplied page starts. Direct input tests for Power, Shut the face and Yoke passed, including mid-grip restores. Scoped geometry checks passed with warnings about walking surfaces and platform access. The roof needs the mobile platform. The geometry sampler did not judge the two lids. The Roof cue walk passed.
- The fresh reviewer caught a separate problem. The manual could pin Power while locked and drop the current cue. On `7e21bfeb7` locked pages remain readable and keep the active step. The revised Power test passed 36 checks, including reading ahead by keyboard. All 15 generator checks passed. Fresh verdict to merge after CI. All thirteen affected runs passed.
- Affected GitHub runs on `443332032` were 53120657362, 53120711690, 53120714632, 53120717429, 53120720473, 53120723386, 53120726303, 53120729035, 53120731738, 53120734542 and 53120737124. Manual follow-ups on `7e21bfeb7` were 53121532107 and 53121534962.
- [Full 53123479958](https://github.com/rissole/gundam-build-simulator/actions/runs/53123479958) on `7e21bfeb7` passed all 1,610 cases across 32 groups and 49 setup jobs, 21:07 to 21:56 AEDT. Save setup took 862 s in the runner. The 780 s planning check passed but actual time exceeded that estimate. The 60 s warnings remain open, including manual order parts 3 and 7 at 178.3 s each. See `game/workshop/verification/HS12/reviewer.md` for independent review and the objective table.
- The user authorised the long run. [Stage sequence 53129503282](https://github.com/rissole/gundam-build-simulator/actions/runs/53129503282) passed all 333 checks on `7e21bfeb7` in 297.1 seconds (timing warning). This checks uninterrupted supplied progress up to the start of `core_shell`. Later stages are covered by staged saves in the routine run and the targeted head checks above.
- [Next agent](board.md#next-agent) takes out the old head block and its dependencies first. Keep the current stand in place and stop at page 113. The robot will put on its own head in a sequence the user will design. Backpack then arms is the proposed order. No new implementation in this handoff.

## Worth knowing

- A staged run places loads for the crane. `stage_fixtures.gd` now judges the platform for each one, fails on a load it
  never judged, and a load that stays behind is an error. `FIND_SIDES=file` writes a clear side for each blocked load.
- Looking at another crane route stows the magnets. A check that does it must give them back (`_back` in
  `crane_ride_check.gd`), or the next steps run with an empty hook and pass.
- To run one staged case without making new saves, set `GUNDAM_STAGE_FIXTURES` to a folder of saves and start the case
  with Godot. A case about a page the old saves never knew needs a fresh save from the stage before.
