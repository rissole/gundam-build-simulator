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

**Seen, not fixed:** a coil terminal hidden by the coil's own winding on the near side says "Step to one side: the outer winding is in the way." from five places along the bench, where only TURN or TILT helps (coil on stand A, TILT half a turn, `pc-310`). `coil_terminals_input_test` shows it can be fitted. `turn_would_expose()` leaves the near side out on purpose.

**Next, in order**
1. Read the run of this branch's tip: `gh run list --branch swarm/F10 --limit 1`, then `ci_result.sh`. Each cue case should pass under 180 s. A case that newly says "The jog did not reach its stop" points at the 20-tick limit in `jog()` (`build_stages.gd`): something other than the gantry was about to move out of the way.
2. Pauldron rear closures: the new walk finds no fault, but `_hangs()` counts a gantry rope as a stand. Check left pauldron rear, p28, p29, p32, p33 with `tests/zz_rope_fit.gd` (`PROBE_STAGE`, `PROBE=owner|slot|rope`), then delete the untracked `zz_*.gd`.
3. Save-and-load look (JSON round trip of `equipment.save_capture()` / `apply()`); prove the check fails on `810b4d78` (`asked_entries()` and `fetching_first()` need guards there); changed-pages table in `run_review.py` (its `CAP` can drop a changed stage's walk); `review-process.md` "Direction first" and `tests/TESTING.md`; `ci_seconds.py` after a green run; report.

**To run:** in `/private/tmp/claude-501/s/864061506470/scratchpad/f10/`: `case <log> <stage[:from:to]>` walks a stage and prints only faults, `t <log> <test.gd>` runs one case. Staged saves are in `fx` beside them, made at `f18d110e`. A place refused from every stand: print the stand's id and position first (the coil's was in the locked room).

**Rules and dead ends:** one headless Godot at a time. Moving the crane needs 3 physics ticks before anything sweeps against it. Teleporting the player with a two-hand part strands the part. Right-leg p23.4 (table to the build station) ticks itself: the right lane is the build station. Not this packet: the cue look change and `swarm/L6b`'s pages.
