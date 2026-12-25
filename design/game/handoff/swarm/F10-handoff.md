# F10 handoff: every step shows the player where to go

Branch `swarm/F10`, worktree `.claude/worktrees/F10`. Testable outcome: every manual page of every stage, in the manual's order, on GitHub, a page not reached is a failure; proved by foot F03 and K02 failing on `810b4d78`.

**Game fixes, each proved by real input, each its own commit**
1. `d9e965fb` Shelves light before the lever up the stair (`manual_climbs()`); `walkway_fetch_input_test`.
2. `caee44ff` The roll adapter goes on a stand again (dead end); `adapter_stand_input_test`.
3. `a66a70f8`, `47565ea7` Refusals by the crane and out-of-sight places name the obstacle and what to do.
4. `e117322b` The hip manifold goes into the keel (HF-21, dead end: the housing's solid box hid the seat from everywhere; `sight_depth` in `author_hip_build.py`); `keel_manifold_input_test`, 0 of 3 stands before, 3 of 3 after.
5. `8ef9fa3c` What failed in run 51784776786 on `0b22352d`: `sight_refusal()` without an equipment registry, a test stub, a staging order, one expected wording, and seven backpack reach entries that are reached now.

**The walk on GitHub** (`a2ca3a2e`): `CUE_WALKS` in `tools/test_inventory.py` makes a routine case a stage (`cue_<stage>`), run by `tests/kit/cue_walk_run.gd -- --walk=stage[:from:to]`; `runner_contracts` fails if a stage has none. A lit control's refusal is asked again with the player stood at it (replaced the ignore list); a stopped handle is let go before the retry; a row the same work ticked is `met`.

6. `d6275b6a` (local, not pushed) `cue_core_coils`, a real fault: with the benches in use the cue led to a stand in the locked orientation room, or to a bench where the strip was then refused with nothing lit. `station_accepts()` skips a hidden stand; `in_the_way()` lights the build to move; `coil_bench_room_input_test`, 39 pass, fails on the old scripts. Checked beside it: guidance, rack, coil lead, winder and undo cases, `orientation_test`, `hip_build_drive_test`.

**Walked here, whole, no fault:** core_coils, hip_frame, hip_armour, left_leg_dock, right_leg_build, hip_cylinders_b, right_leg_dock, chest, pauldrons, head, head_sensors. Clean two sessions ago, not rerun here since the walk changed: foot, actuator, foot_drives, foot_sole, hip_waist, pelvis, left_leg_build, hip_cylinders_a. Only core_coils was walked after `d6275b6a`, which changes the walk (`_make_room()`, `_lit_station()`) and every bench stand's cue.

**The last cases of run 51786977851**
7. `fc9bd454` Game fault, a dead end: the backpack's hinge keepers (chest p6.1) and shoulder drive 1's lower keeper (p14.2, p22.2) were aimed at their middle, behind a bracket or the arm from every floor and rope. They aim at a rim that shows (`target_offset` in `author_backpack.py`, `author_shoulders.py`; regenerate with `author_leg_prototype.py`). `keeper_rope_input_test`, `drive_keeper_input_test`; both fail on the old definitions.
8. `e9e4f7f4` Walk fault, `take_weight`: a ridden pack holds itself and the page never lights it; the walk presses what `manual_control_actions()` gives.
9. `c568329a` Walk fault, `cue_core`: the same held C drives the landed core on to its seat; the walk let go at the landing.
10. Left-leg walks by time: about 100 s each on the Mac (over 180 s on GitHub), because each part worked all 63 pages a piece at a time, and `jog()` in `build_stages.gd` pushed 1600 ticks (26 s) against the crane at "Move the crane clear.". A jog held by something that does not move gives up after 20 ticks; pages outside a part's range are filled at once; a part stops after its last page. Now 35, 37 and 51 s. Walked clean after this change: left_leg_build (all three), left_leg_dock, right_leg_build, right_leg_dock. core, backpack and both arms passed before it. Not rerun here since it: every other stage and every routine case that uses `stages.jog()`; the GitHub run is their first check.

**Sixth lead, 2026-12-26** (`24a925c7` was green, run 51792805110)
11. Pauldron pages 27 to 33: no player fault. All four panels fit from the ropes with keys and mouse, the panel carried in both hands from the gate; the restraint releases have a rope or a floor. `eb2b475c` only makes the walk's table say "rope".
12. `22c6f9fd` Review item 1: any refusal with "Move the crane " lights the console (foot rig, foot cradle clamp beams); the walk shows the live guide the whole refusal. `foot_rig_crane_input_test`. Other machines use the shared sentence. The jaws, core and backpack say "Clear ... (crane)." in their own sweeps: not a "Move the crane" text, not changed.
13. Review item 2: "Tilt the stand" with the TILT wheel lit (`targeting.gd` `tilt_would_expose()`, `work_stands.gd` `refusal_controls()`). `coil_strap_tilt_input_test`. The ghost cue before aiming still shows no dial for a near-side seat; the wheel lights once the refusal is read (0.4 s).

**Next, in order**
1. Read the run of this branch's tip.
2. Review item 3: four finished hip cylinders on all four benches with `cyl_1` wanted: `cyl_3` glows, but once lifted nothing is lit. Probe: `loop.gd` in the scratchpad's `review-f10/`.
3. Save-and-load look: `F10-save-look.patch` beside this file (`patch -p1` in `game/workshop/tests/kit`; delete it once in). It saves as an objective opens, loads the file into a second workshop and compares what is lit, at each page's opening and each machine's first command. Passed on foot, pauldrons, actuator, core_coils and left_leg_dock while it still loaded at every objective; the thinned version in the patch has not been run. Each load is about 0.5 s here, three times that on GitHub, and a case stops at 180 s: `cue_left_leg_build_3` already takes 177 s, so split it (`left_leg_build:45:53`, `:54:9999`) and `left_leg_dock` in `CUE_WALKS`. Then the header of `cue_walk.gd` may claim the look again.
4. Proof on `810b4d78`: scratch copy in the scratchpad's `f10/old810` (old game files, new walk, guards for `asked_entries()` and `fetching_first()`). `cue_walk_run.gd -- --walk=foot` there stops at `place.current_objective()`, which needs a guard too; not proven yet.
5. Changed-pages table in `run_review.py` (its `CAP` can drop a changed stage's walk); `review-process.md` "Direction first", `tests/TESTING.md`; `ci_seconds.py 51792805110` (works, not committed); report.

**To run:** in `/private/tmp/claude-501/s/864061506470/scratchpad/f10/`: `case <log> <stage[:from:to]>` walks a stage and prints only faults, `t <log> <test.gd>` runs one case. Staged saves are in `fx` beside them, made at `f18d110e`. A place refused from every stand: print the stand's id and position first (the coil's was in the locked room).

**Rules and dead ends:** one headless Godot at a time. Moving the crane needs 3 physics ticks before anything sweeps against it. Teleporting the player with a two-hand part strands the part. Right-leg p23.4 (table to the build station) ticks itself: the right lane is the build station. Not this packet: the cue look change and `swarm/L6b`'s pages.
