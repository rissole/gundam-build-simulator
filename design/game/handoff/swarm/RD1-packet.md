# RD1: chest crane trips and loads

**Goal.** Every crane trip of the joined chest, and the old trips beside it, runs clear, and the cases below pass.

Cases, by likely cause:

1. **The intake stand stands in the foot's way (a real fault, first):** `trips_foot`, `cue_foot_end`, `crane_ride_clearance_test`. The foot's crane platform is in the intake stand by 110 mm at the pickup, so a player can't put the foot on the leg. Move the intake stand, not the foot's pickup or route.
2. **Loads that touch on the way:** `trips_chest_frame_on`, `trips_chest_front_on`, `trips_chest_neck`, `trips_cockpit_hinges`, `trips_hatch_frame`, `trips_left_chest_turn`, `crane_teleporter_test` (the same roof panel waits over the pad), `hangar_shell_clear_test` (ChestRacks in the wall, `pilot_door`'s deck in the wall), `chest_lift_ground_test`.
3. **The rider's side at the lift off:** the check now judges the rise too, and the hand tests ride from the old side: `chest_ball_input_test`, `chest_base_input_test`, `chest_cup_inside_input_test`, `chest_cup_marry_input_test`, `chest_neck_crane_input_test`, `chest_ribs_crane_input_test`. `tools/rider_sides.json` holds the clear sides. A player must be able to find the clear side: the refusal says what to do.
4. **Controls and marks:** `crane_controls_test`, `chamber_ride_test`, `crane_ride_release_test`, `crane_ride_routes_test`, `chest_frame_crane_input_test`, `chest_posts_input_test`, `floor_hoist_rack_input_test`.

Read `AC2-handoff.md`, `tests/kit/crane_ride_check.gd` and `tests/kit/trip_clearance.gd` first.

## How

- Base: `swarm/chest-ride` with `Aiming no longer works out every far hole`. The joined chest replaced the old stand-in block, so some of these cases still describe the old hall or the old block. Others show a real fault a player would meet. **Decide which for each case, and say so.** A real fault is mended in the game or its data. A stale expectation is rewritten to say what is true and intended now, never weakened, skipped or deleted to get green. Delete a case only when what it guarded no longer exists, and name what guards the rest.
- One cause at a time: reproduce it once, find the cause, mend it, run only the cases it explains. Don't chase follow-on errors of a case whose first error isn't mended.
- Every failed case's full log is in `$HOME/.local/share/christmas-swarm/red-logs/logs-routine-*/**/NAME.log`.
- `export GODOT_BIN=~/.cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot`. Headless only, never a window. **One Godot at a time:** four lanes share this Mac. Run cases with `python3 game/workshop/tools/run_regressions.py --only NAME ...`. Staged saves are made again by themselves when the inputs change; to look at a page without that, start Godot on the case with `GUNDAM_STAGE_FIXTURES` set to `game/workshop/verification/stage-fixtures/4c115b85e1cfe472`.
- Never raise a timeout or widen a tolerance to hide a clash. No full run, no `run_diagnostics.py`, no renders, no windows.
- Generated files are written by their generators only: `author_chest_build.py`, `author_workshop_blockout.py`, `author_leg_prototype.py`, in this order.
- Accepted machines (gantry, crane, foot, leg and hip rigs) keep their look, place and controls. New chest stands and racks may move.
- Player text follows AGENTS.md "Player-facing text"; list a changed string (old, new) in the handoff, not in the checklist, so the lanes don't collide.
- Never push. Commit each cause by itself. Commit messages end with `Co-Authored-By: GPT-6.3 Astra <noreply@openai.com>`. No personal names, email addresses or home paths in committed files.

## Handoff

`design/game/handoff/swarm/RD1-handoff.md`, short: a table of the cases (cause, real fault or stale, what changed, result), and what is left.
