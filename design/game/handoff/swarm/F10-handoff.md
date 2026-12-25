# F10 handoff: every step shows the player where to go

Branch `swarm/F10`, worktree `.claude/worktrees/F10`. **Not pushed.** Brief: the coordinator's F10 message (testable outcome: every manual page of every stage, in the manual's order, on GitHub, a page not reached is a failure; proved by foot F03 and K02 failing on `810b4d78`).

**1. First: the glow sends the player up empty-handed** (coordinator, found by the V4p lead; not confirmed yet)
- "Feed manifold" (LG-505) and "Inner lower knee bracket" (LG-346-B) light the walkway lever before the part's shelf. Suspected from page data: "Cradle and knee manifold, inner side", "Cradle and knee bracket, outer side".
- Cause to look at: `manual_placement_guidance.gd` `batch_slots()` (line 249) stops at the first machine objective not yet done, so a lever row in front of a fit row hides the part's shelf. Where the walkway must move before the part can be fetched, the order is right: leave it.
- Fix in a commit of its own, with a real-input case that failed before it. That file is F10's now. The walk already names this fault (`leads away`, `manual_walk.gd` `_leads_away()`), but has not reached those pages yet, so it is untested.

**2. The walker** (`tests/kit/manual_walk.gd` on top of `cue_walk.gd`; run `tests/kit/cue_walk_run.gd` with `CUE_STAGES=a,b`)
It follows `manual_progress.tracked()`, looks at each objective, does it by a (machine, command) table over `build_stages.gd` helpers, stops with a `worked` fault when the manual does not go on, and lists every objective `never reached`. State:
- `foot_drives` (34 pages, 118 objectives, 55 s) and `foot_sole` (17 pages, 41 objectives, 27 s): walked whole, no fault.
- `foot` stops at p11.4 and `left_leg_build` at p2.4, `ride_carry`: `_held(crane,1,…)` never gets from the source to `phase=="fly"`, no reason given. All crane pages wait on this. Compare `hold_key(KEY_SPACE…)` in `tests/kit/crane_ride_check.gd`, which does it through the open controls, with `crane_ride.gd` `_route_hold()`.
- `actuator` stops at adapter p0.1: `_lit_station()` gets no station from `placements()` with the adapter in hand, though the prep stands accept it. Not known whether the game or the walk is wrong; settle it by real keys.
- No other stage has been run with it. Only the foot cradle, foot rig and first crane commands of the table have run; the leg rig, hip rig, gantry, core, backpack, shoulder and head ones have not.
- `_hangs()` counts a gantry rope as a stand for a seat. `_control()` still only checks that a lit control accepts and draws, not that it can be reached: add stands, crouch, platform deck, ropes and the crane's deck (`zz_two.gd` has the sight test).
- `Move within reach of the platform control.` is let pass; `crane_controls_test` covers that reach.

**3. Then, in order:** save-and-load look (JSON round trip of `equipment.save_capture()` / `apply()`, look again); prove on `810b4d78` (`machine_load()` is guarded, `asked_entries()` is not); one routine case per stage, long ones split by `walk(stage, from, to)`, in `test_inventory.py` (`STAGED`, limit 180 s a case) and the five GitHub parts; table for changed pages in `run_review.py`; `review-process.md` "Direction first"; push, green run, report.

**4. Findings from the old walk**
- Settled by real keys from the rear ropes (last lead's `zz_rope_fit.gd`; I did not repeat it): both backpack plugs, two pauldron closures. Chest plugs: fixed in `653086a9`, reviewed separately.
- Open: the left pauldron's rear closure (try another rope: `PROBE_STAGE`, `PROBE=owner|slot|rope`), the remaining closure of p28, p29, p32, p33, and no control lit at left_leg p39.3 `gallery_l:low` and pelvis p11.5 `clamps:grab_right` (run `zz_two.gd` with `PROBE_STAGE=left_leg_build`, then `left_leg_dock`).
- `zz_rope_fit.gd` and `zz_two.gd` are untracked on purpose: delete them once these are settled.

**Commits this session:** `f7790a0e` geometry review passes a seat or control a rope reaches (27 unit tests pass; not run against a stage), then the walker, WIP.

**To run:** `/private/tmp/claude-501/s/864061506470/scratchpad/f10/gd kit/cue_walk_run.gd`, with staged saves of all 24 stages in `f10/fx` beside it (made at `f18d110e`; 75 checks pass). If they are gone: `tests/kit/stage_fixtures.gd` with `GUNDAM_STAGE_FIXTURE_STAGES`.

**Not this packet:** the cue look change (far part's cone, big arrow for 3 s) and `swarm/L6b`'s pages.

**Rules:** one headless Godot at a time; sweeps on GitHub. **Dead ends:** `pgrep -f zz_cue` in a wait loop matches its own shell. Teleporting the player with a two-hand part strands the part. Moving the crane's hook without its deck and rider makes the sweep hit the floor.
