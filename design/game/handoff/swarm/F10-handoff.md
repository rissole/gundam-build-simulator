# F10 handoff: every step shows the player where to go

Branch `swarm/F10`, worktree `.claude/worktrees/F10`, pushed for its tests. Testable outcome: every manual page of every stage, in the manual's order, on GitHub, a page not reached is a failure; proved by foot F03 and K02 failing on `810b4d78`.

**Done, each proved by real input, each its own commit**
1. `d9e965fb` The glow order was real, on all four suspected pages and on "Service block": the lever up the stair was lit first, and again after the player came down. A machine says when an objective takes the player up (`equipment.gd` `manual_climbs()`; only the leg rig walkways to LOW or HIGH do); its shelves then light first and the manual marks the part's row. `walkway_fetch_input_test`.
2. Crane lift: the walk was at fault. Nobody held the platform's open controls, so the crane rightly stopped. It now holds Space and C there on real ticks.
3. `caee44ff` Ankle adapter: the game was at fault, a dead end. Every stand refused it ("too big") by 2 mm of a collision box. `adapter_stand_input_test`.
4. `a66a70f8` A machine stopped by the crane says to move the crane and lights its console. `47565ea7` "Connection is obstructed" and "View obstructed" are gone (`targeting.gd` `sight_refusal()`).

**The walk** (`tests/kit/manual_walk.gd` on `cue_walk.gd`)
- Whole, no fault: foot, actuator, foot_drives, foot_sole, hip_waist, hip_armour, pelvis, left_leg_build (109 s here, so split it), hip_cylinders_a. hip_waist was rerun after the last ignore line came out: not needed, the walk had left the camera at the console. left_leg_build and pelvis were not rerun after that; foot_drives and foot_sole not since the start of the session.
- hip_frame stops at keel p0.1: the drawer meets the crane, the refusal's console is followed, but the retry finds the slide still "moving". A player lets go of the lever; make `_asides()` let go too, then check it goes on.
- left_leg_dock walks whole with 2 faults, p1.5 and p11.3: the lit cart lever says "Step onto the leg cart first." Put the walk's player aboard before that look; don't add it to `NOT_THERE_YET`.
- Not run: right_leg_build, hip_cylinders_b, right_leg_dock, chest, core_coils, core, backpack, left_arm, right_arm, pauldrons, head, head_sensors. orientation and complete have no walk.
- Objectives an earlier page already did show as `met`. `_hangs()` still counts a gantry rope as a stand; `_control()` checks reach only for controls on the crane's deck.

**Next, in order**
1. The two stages above, then the ones not run.
2. Open findings of the old walk: left pauldron's rear closure and the closures of p28, p29, p32, p33 (`tests/zz_rope_fit.gd`, `PROBE_STAGE`, `PROBE=owner|slot|rope`). The old "no control lit" at left_leg p39.3 did not come back in the walk of left_leg_build, nor pelvis p11.5 in left_leg_dock. Then delete the untracked `zz_*.gd`.
3. Save-and-load look (JSON round trip of `equipment.save_capture()` / `apply()`); prove on `810b4d78` (`asked_entries()` and `fetching_first()` need guards there); one routine case a stage in `test_inventory.py` (`STAGED`, 180 s a case), long ones split by `walk(stage, from, to)`; table for changed pages in `run_review.py`; `review-process.md` "Direction first"; push, green run, report.

**To run:** in `/private/tmp/claude-501/s/864061506470/scratchpad/f10/`: `sweep <label> <stage>...` walks stages and prints only faults, `t <log> <test.gd>` runs one case. Staged saves are in `fx` beside them, made at `f18d110e`; if gone, `tests/kit/stage_fixtures.gd` with `GUNDAM_STAGE_FIXTURE_STAGES`.

**Rules and dead ends:** one headless Godot at a time; sweeps on GitHub. Moving the crane needs 3 physics ticks before anything sweeps against it. Teleporting the player with a two-hand part strands the part. Not this packet: the cue look change and `swarm/L6b`'s pages.
