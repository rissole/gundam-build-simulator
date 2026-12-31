# RD2: what stands in the hall

**Goal.** Nothing in the joined chest's hall blocks a machine that worked before, and the hall's own contracts hold.

Cases, by likely cause:

1. **Machines that no longer move (real faults, first):** `hand_bench_input_test` and `arm_bench_exit_test` ("Path blocked" about x 23.3, z 1.8 to 3.4), `arm_palm_covers_test`, `parts_trolley_test` and `parts_trolley_look_test` (the trolley rolls 0 m). Find what stands or lies in the way. New chest equipment moves, the arm's bench and the trolley don't.
2. **The hall's plan:** `parts_hall_test` (the head lane mended this on `swarm/head-join` in `1be67e8e3`: take its part about the chest's bays and the CH-282 rail), `workshop_surfaces_test`, `gantry_dressing_test` (53 rail runs where it counts 47, a triangle limit, a group `bulky_insert_chest` that is gone), `gantry_layout_test` (rope stations at the rear, `rear_11.0`), `empty_stands_test`.
3. **Aim and way in:** `arm_bone_lugs_test` (the aim takes CH-601-R instead of the arm's bone), `chest_turn_drum_route_input_test`, `chest_turn_plate_route_input_test`, `chest_turn_plate_corner_input_test`, `chest_cup_petal_input_test`.

Read `design/game/workshop-state.md` for the hall's rules first. At most 62 islands and 8 narrow gaps are allowed, and both are used up.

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

`design/game/handoff/swarm/RD2-handoff.md`, short: a table of the cases (cause, real fault or stale, what changed, result), and what is left.
