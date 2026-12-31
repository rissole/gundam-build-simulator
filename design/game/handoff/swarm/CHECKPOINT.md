# Checkpoint, 31 December 2026, evening

**The user stopped the swarm to get the tests under control. Start no lane, agent or full run until the user says so.**
Nothing is running. Every worktree is committed. Main has none of the work below.

## Where the chest is

Branch `swarm/chest-ride` (worktree `ST1`), checkpoint commit `8b6372520`, **on this Mac only, not on GitHub**. It holds
everything from `on-shoulders`, `on-front`, `on-waist` and `chest-join`: all 4,475 chest pieces have a step, and the
chest is built on the lift and flown onto the waist. In the game on main, chest, backpack, both arms and head are still blocks.

Shown by a local scripted run: the finished chest leaves the lift, flies and lands on the waist.
The core gets past the place where it was blocked, as far as its first stop (0.85 of 2.2 m); **the rest of its way is not shown.**

**Not tested:** the checkpoint commit as a whole. No full run, no long tests, no review, no pictures.

## What to finish, in order

1. **Crane platforms.** Judged at each stage's start, about 30 chest trips had their platform or rider inside a shelf or
   the chest. The belly, intake and other later ones may be false: the lift stood at the wrong height for them. The new check in
   `tests/kit/stage_fixtures.gd` judges each trip as its load goes. Its first version never ran and passed empty. The
   present one also covers loads and loose parts placed without a flight, and fails on a trip it never judged, but
   **it has not been seen to catch a blocked trip yet: prove that first**, on `spine_block_1` in `chest_base_legs`.
   `FIND_SIDES=file` makes it write a clear side for each blocked trip. Reading those sides into
   `author_workshop_blockout.py` is not written.
2. **The core's way in.** `tools/core_passage.py` compares the real models and lists the parts whose boxes only seem to
   block it. Run the `core` stage to its end; the core's rig and platform have not been swept past the first stop.
3. The left shoulder's stand was moved to where the right one stood. Check its crane trips and the chest lift's ground.
4. Pages never reached in a test: "Two service plugs", and the new "Pull the belly down".
5. Regenerate part images and lettering, then `run_regressions.py --make-saves`, the affected cases, a review, one full run.

Other known red cases of the last joined run: `crane_ride_arm_rig_test`, `axle_build_test`, `chest_beam_back_input_test`,
`parts_trolley_look_test`, `robot_content_test`, `range_foot_test`, `stage_picker_test`, `chest_storage_test`,
`chest_base_legs_input_last_test`; plus cases over 180 s.

## The tests: what is known

Full handoff: [TESTS-handoff.md](TESTS-handoff.md).

- Any change to scripts, assets or `tests/kit` makes every staged save stale; making them all takes well over ten minutes on the Mac.
- On GitHub one job makes the saves for 32 routine parts. Several cases still pass 180 s. Not tried: `--jobs 3` instead of 4.
- Stages place most crane loads directly, so a stage that "completes" does not prove that its loads can be flown.
- A check can pass without checking anything. New checks should count what they judged.
- The time saved by the shared saves has not been measured.

## The rest

Head: paused, [HEAD-resume.md](HEAD-resume.md). Cables from a coil: [CABLES-task.md](CABLES-task.md). Second booster engine:
`BPI5-handoff.md`. Astra is paused at its 10% reserve. Next batch number: 70.
The coordinator's scripts, probes and run notes are copied to `checkpoint-2026-12-31` beside the usage files (`claude.json`).
Open question to the user: smooth the chest's outer armour as in the approved design?
