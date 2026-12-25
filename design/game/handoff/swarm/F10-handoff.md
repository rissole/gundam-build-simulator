# F10 handoff: every step shows the player where to go

Branch `swarm/F10`, worktree `.claude/worktrees/F10`. Testable outcome: every manual page of every stage, in the manual's order, on GitHub, a page not reached is a failure; proved by foot F03 and K02 failing on `810b4d78`.

**Game fixes, each proved by real input, each its own commit**
1. `d9e965fb` Shelves light before the lever up the stair (`manual_climbs()`); `walkway_fetch_input_test`.
2. `caee44ff` The roll adapter goes on a stand again (dead end); `adapter_stand_input_test`.
3. `a66a70f8`, `47565ea7` Refusals by the crane and out-of-sight places name the obstacle and what to do.
4. `e117322b` The hip manifold goes into the keel (HF-21, dead end: the housing's solid box hid the seat from everywhere; `sight_depth` in `author_hip_build.py`); `keel_manifold_input_test`, 0 of 3 stands before, 3 of 3 after.
5. `8ef9fa3c` What failed in run 51784776786 on `0b22352d`: `sight_refusal()` without an equipment registry, a test stub, a staging order, one expected wording, and seven backpack reach entries that are reached now.

**The walk on GitHub** (`a2ca3a2e`): `CUE_WALKS` in `tools/test_inventory.py` makes a routine case a stage (`cue_<stage>`), run by `tests/kit/cue_walk_run.gd -- --walk=stage[:from:to]`; `runner_contracts` fails if a stage has none. A lit control's refusal is asked again with the player stood at it (replaced the ignore list); a stopped handle is let go before the retry; a row the same work ticked is `met`.

**Walked here, whole, no fault:** hip_frame, hip_armour, left_leg_dock, right_leg_build, hip_cylinders_b, right_leg_dock, chest, pauldrons, head, head_sensors. Clean last session, not rerun here since the walk changed: foot, actuator, foot_drives, foot_sole, hip_waist, pelvis, left_leg_build, hip_cylinders_a.

**Faults left, five cases, game or walk not yet known**
- `cue_core_coils`: coil p5.2 `pc-311` and p6.1 `pc-312`, every stand aims at a neighbour (the walk looks only at the exact point; `coil_terminals_input_test` and `coil_cap_input_test` say if a player can: try a few points round it); lead p1.3, `lock:core_lead_1/lock_2` is lit but draws nothing; coils 2, 3, 4 p2.1, `pc-307` refused with "Move the coil off stand F first." (E, and the earth cap off C) and its place unlit: does anything send the player to that stand?
- `cue_core`: chest p2.6, "the work changed nothing" (see `operate()` for `core_guide`); p2.7 on not reached.
- `cue_backpack`: chest p6.1, both `hinge_keeper` places, "the hip assembly is in the way" from all 6 stands and no rope serves them; p9.1, `take_weight`: "Refit both magnetic connectors with the matching crane down at the backpack." The walk has flown the crane off by then, or the page order is wrong.
- `cue_left_arm` chest p14.2 and `cue_right_arm` p22.2: `drive_1_b_keeper`, the same as the hinge keepers.
These rigs are due for replacement: fix the cue or the place, don't redesign.

**Next, in order**
1. The five cases above, one commit each, a real-input case for each game fault.
2. Pauldron rear closures: the new walk finds no fault, but `_hangs()` counts a gantry rope as a stand. Check left pauldron rear, p28, p29, p32, p33 with `tests/zz_rope_fit.gd` (`PROBE_STAGE`, `PROBE=owner|slot|rope`), then delete the untracked `zz_*.gd`.
3. Save-and-load look (JSON round trip of `equipment.save_capture()` / `apply()`); prove the check fails on `810b4d78` (`asked_entries()` and `fetching_first()` need guards there); changed-pages table in `run_review.py` (its `CAP` can drop a changed stage's walk); `review-process.md` "Direction first" and `tests/TESTING.md`; `ci_seconds.py` after a green run; report.

**To run:** in `/private/tmp/claude-501/s/864061506470/scratchpad/f10/`: `case <log> <stage[:from:to]>` walks a stage and prints only faults, `t <log> <test.gd>` runs one case. Staged saves are in `fx` beside them, made at `f18d110e`.

**Rules and dead ends:** one headless Godot at a time. Moving the crane needs 3 physics ticks before anything sweeps against it. Teleporting the player with a two-hand part strands the part. Right-leg p23.4 (table to the build station) ticks itself: the right lane is the build station. Not this packet: the cue look change and `swarm/L6b`'s pages.
