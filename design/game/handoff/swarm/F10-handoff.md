# F10 handoff: every step shows the player where to go

Branch `swarm/F10`, worktree `.claude/worktrees/F10`. Brief: the coordinator's F10 message (six points), plus its later messages, folded in below.

**Done**
- `11397930` (don't amend; GitHub green): foot STEP 3 and STEP 16. `equipment.gd` `manual_load()` / `manual_refusal()`, `manual_placement_guidance.gd` `machine_load()`, control cue falls back to what a refusal asks for. The ankle ring's close fit is accepted (`solid_handling.gd` `_slides_in`). Real-input cases `manual_load_cue_test`, `manual_load_cue_ring_test`.
- The commit after it: the heavy module rig's insert button is cued (it had no cue on any "Bring … to the heavy module rig" page: chest, core, backpack, head), and the unfinished cue walk.

**The cue walk** (`tests/kit/cue_walk.gd`, run by `tests/kit/cue_walk_run.gd` with `CUE_STAGES=a,b`): a stage-runner observer. Per objective: what is lit empty-handed, holding each part, whether some stand accepts it (floor, crouched, mobile platform deck), the lit control works and draws; again after the first and middle piece and after Z. Samples the first and last hole of each part; `GUNDAM_CUE_EVERY=1` does all. About 5 to 95 s a stage.

**Gaps in it, in order**
1. It misses many pages: the stage runner does work in another order or machine state than the manual, so pages stay locked or are finished unseen (`SKIPPED`, `MISSED` in its output; worst in the legs, core coils, arms, docking). Write a walker that follows the manual's own order and does each objective with a table of (machine, command) → `build_stages.gd` helper. Then a missed page is a failure.
2. No save-and-load look yet. Plan: JSON round trip of `equipment.save_capture()` / `apply()`, then look again.
3. Crane pages: intermediate rows need a real ride (`tests/crane_ride_journey_test.gd`, `tests/kit/crane_ride_check.gd`). "Move within reach" and "Step onto the crane platform first" are treated as "not there yet"; add the leg cart's "Step onto the leg cart first."
4. Never shown to fail on main: run it on `810b4d78` (`asked_entries()` and `machine_load()` don't exist there, so guard them) and see F03 and K02 fail.
5. Not a registered suite, not in `run_review.py` (print the table for changed pages), `review-process.md` "Direction first" not updated.

**Findings to settle** (walk only, no real input yet)
- No stand found: chest services (pelvis p28, both), backpack services (chest p8, both), left and right pauldron front and rear closures (chest p28, p29, p32, p33). They are high on the gantry and the walk doesn't raise the work lifts, so they may be false. The hip's plate hinges (pelvis p50) looked the same and cleared once crouching and the platform counted.
- No control lit: outer calf shell (left_leg p39.3, `gallery_l:low`) and Release the leg rig (pelvis p11.5, `clamps:grab_right`), both "Set the load down and stow the connectors first." Perhaps only the runner's crane still being attached.
- No result yet: head_sensors, hip_cylinders_b; backpack was rerun but stopped. Foot, ankle, drives, sole, hip frame, hip waist, left arm, right arm and head gave no fault on the pages reached.

**Then**
- Cue look, approved by the coordinator, in a commit of its own after the sweep. (2) A part to fetch that is out of sight and far (beyond about 6 m and not in the same aisle) draws no amber shape; the cone stands above the shelf tops over it. Nearer, or when the sight check is in doubt, it glows through as now. Something is always lit. (3) For a new off-screen target the arrow starts big on a ring round the crosshair for 3 s, then goes to the edge, never over the step panel. Don't turn the player. Destinations and controls stay as the user asked on 2026-10-31. Photograph three cases with `swarm/V1`'s tool (in sight, two aisles away, first second at spawn), also on `swarm/V4a`'s pale floor. Playtest entry: behaviour, stage, step, one question.
- Merge `swarm/L6b` (9ef462a8) and check its pages. Words on any page fixed. Fresh `swarm-reviewer`.

**Rules from the coordinator:** one headless Godot at a time; long sweeps on GitHub as a named diagnostic; report dead ends as they are found.

**Dead ends:** `pgrep -f zz_cue` in a wait loop matches its own shell. Teleporting the player with a two-hand part strands the part: walk instead.
