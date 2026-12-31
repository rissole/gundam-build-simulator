# Test handoff, 31 December 2026

## Current testing workflow

Use [TESTING.md](../../../../game/workshop/tests/TESTING.md) and the repository
AGENTS.md for current instructions. The original notes below record the starting
problems. The chest checkpoint remains in the separate ST1 worktree. Both working
trees have the testing changes. No swarm, full suite or diagnostics were started.

Run `python3 game/workshop/tools/run_regressions.py --plan` before an edit check.
A clean checkout needs `--since REF` or named cases. Keep the data audit separate
from the changed pages' live cue walks and from actual controls.

### Checkpoint evidence

Using isolated copies of existing ST1 fixtures, the boundary check judged all
six expected pickups at Chest base legs. It caught all six obstructions and stopped
before publishing Chest base floor. The independent `trips_chest_base_legs` sweep
checked 17 of 17 transfers across those two stages. Six loads hit obstacles.
At pickup, `spine_block_1` overlapped ArmourCoversSolid by 0.230 m and
Shelf_ch-978-a by 0.265 m. These are collision measurements.

Two further checkpoint problems remain. The `chest_storage_test` report names
CH-896 in hip_1 position three with only two levels. In an isolated
`chest_rear_posts_input_test` run the third post was visible from two sampled
stands and the parts shelf blocked the pickup descent. It failed in 13.2 seconds
before the rest of the journey. This cannot establish the original timeout cause.

Keep the 60-second warning and current timeouts. Inspect phase durations in the
run report before changing concurrency. The GitHub workflow, full head snapshot
batch and a complete cold run still need evidence at the scheduled or merge run.
Shared geometry and equipment changes still invalidate the entire saved world.

## Original handoff

For the agent who takes over the tests. Nothing is running. State of the code: [CHECKPOINT.md](CHECKPOINT.md).
**Measured** means read from a run; **suspected** means my reading, not tested.

## The short version

The tests are too many, too slow and too tied to exact layouts. One change to a shared part makes hours of machine work
stale, one early fault turns dozens of later cases red, and some green checks proved nothing. I mostly mended single red
cases and split slow ones, which added more cases. That did not get ahead of the problem.

## Size and time (measured)

- 745 test files with 57,000 lines, beside 249 game scripts with 76,000 lines.
- Last full run of the joined chest (GitHub run 52906980848): 49 minutes from start to end, 44 jobs. Its 32 routine
  jobs alone took about 6.4 machine hours, 9 to 16 minutes each. Three review jobs hit the 20-minute limit.
- The last 60 runs: 15 green, 17 red, 28 cancelled, mostly by newer pushes to the same branch.
- Locally, 16 cases plus the saves they needed took 14 minutes.

## The problems, by weight

1. **Saves go stale on almost any change.** Cases start from staged saves. Their key (`fixture_key` in
   `tools/regression_support.py`) hashes every runtime script, scene and asset plus `tests/kit`. Moving one stand remakes
   all saves, well over ten minutes on the Mac. A key per stage, from what that stage uses, is untried.
2. **One fault, dozens of reds.** Saves are made in sequence. In the last local run the core stage failed, and every
   later group (boosters, head, arms) went red for that one reason. The report should show the first cause
   and mark the rest as not run.
3. **Time limits.** Many cases in that run died at the 180 s limit with no failed check. Some had only loaded their save
   (`cue_left_calf_11`, `cue_foot_drives_3`); one printed its final PASS and was then killed (`chest_rear_posts_input_test`).
   Each job runs four Godot processes at once. Suspected: they starve each other; `--jobs 3` is untried.
   Splitting a case repeats its start-up and its earlier pages, so total work grows.
4. **Checks that pass without checking.** Today's new platform check reported "clear" for every stage but had never been
   called, because those stages place loads without flying the crane. Its corrected form also counts what it judged, but
   has not yet been seen to catch a known fault. `stage_sequence_test` made the same 168 checks with and without the
   hand's stages, so it probably skips standalone stages.
5. **"Stage completes" is weaker than it sounds.** `scripts/build_stages.gd` supplies most parts and loads straight into
   place. It does not prove that a player can reach, see, carry or fly them.
6. **Judged in the wrong world.** `crane_ride_clearance_test` flew every trip in the foot stage, where later stock is in
   the way and earlier stock is not yet gone. That gives false reds and can hide real ones. Judging at stage start is also
   wrong when a lift moves during the stage.
7. **Tests that pin totals and lists.** Shelf-aim counts "vs main", part and piece counts, the stage picker's order and
   lists of known faults break on every correct addition. I changed shelf aim to judge by the part in sight; the storage
   counts and stage picker still need it.
8. **The same hand movement tested again on every page.** Page-by-page input tests are most of the slow cases.
   `hand_motion.gd` and data checks for pages exist (batch 69), but the old cases were never retired.
9. **Coarse collision boxes.** Each chest part is one box, so rings, rods and split plates "block" what fits through
   them. Red there may be the box and not the design. `tools/core_passage.py` settles it for the core only.
10. **Generated files and order.** After a chest change six or more generators run in a fixed order, some of them twice around an
    import, and booster parts last. A missed one shows up as an unrelated red. There is no single command for it.
11. **Slow checks on small edits.** `test_review_rules` took 75 to 109 s and `test_chest_parts` 131 s locally; a data and text
    review took 11 minutes beside other tests.

## Red cases in that run

Raw list with the last lines of each: `REDS/join4-why.txt` in the `checkpoint-2026-12-31` folder beside the usage files.

- **Probably real faults:** crane platforms inside shelves; `chest_beam_back_input_test` and `_second_test` (chest rack in
  the way); `crane_ride_arm_rig_test` (ghosts 2.2 m and 1.2 m beside their place); `chest_base_legs_input_last_test` (CH-155 has
  no glowing place, and it also ran out of time); `axle_build_test` ("the nut first").
- **Probably the test:** `parts_trolley_look_test` (its own box has a negative size); `robot_content_test` (reads -L and -R in a
  part number as words); `stage_picker_test`, `chest_storage_test` and `range_foot_test` (old lists and states).
- **Only time:** the rest that end at 180 s.

## Changed on the branch today, untested as a whole

`swarm/chest-ride`, `8b6372520`, on this Mac only: shelf aim judged by the part in sight; chest trips judged as each load goes;
the lift-ground check knows the base's own stands; more save groups; crane loads in `build_stages.gd` go through `_carry`.

## What I would do first

1. Take one known fault (`spine_block_1`, platform in the shelf) and prove that the new check catches it.
2. Stop at the first broken stage and report one cause.
3. Measure where a 180 s case spends its time: start-up, load, or play. Then choose between fewer processes and splitting.
4. Retire page input tests whose hand movement is already tested once. This is the largest cut, and the user asked for it.
5. Key saves per stage.

## Limits the user has set

Test only what changed, on the Mac, while working; one full run before a merge of shared code, and twice a day on main. Each new hand
movement is tested once, pages are checked from their data. Headless only. Don't raise the time limits. Never touch the
user's own save or running game. Old saves may break freely.
