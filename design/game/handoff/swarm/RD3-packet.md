# RD3: cases that still describe the old chest

**Goal.** The routine cases about the chest, the order of work and the core describe the joined chest, and pass.

Cases, by likely cause:

1. **The old block's names** (`chest`, `chest_store`, `manual_progress` with no model): `manual_order_test`, `manual_order_2_test`, `manual_order_2b_test`, `manual_order_3_test`, `manual_order_4_test`, `manual_order_5_test`, `manual_order_6_test` (one cause: `manual_progress.gd:31`), `hip_order_freedom_test`, `chest_content_test`, `shoulder_content_test`, `chest_cup_rim_input_test`, `chest_cup_saddle_input_test`, `core_pages_lit_test`.
2. **The core on the built chest:** `core_recovery_test`, `core_shell_input_test`, `core_clamps_input_test` (null at `module_supports.gd:571`).
3. **Data and text:** `test_chest_parts` (order of the base's pieces), `test_review_rules` (the waist goal must start with its verb: "Pull the yellow strap from a front rope until the belly locks down."; it comes from a generator).
4. `pedal_stage_test`.

## How

- Base: `swarm/chest-ride` with `Aiming no longer works out every far hole`. The joined chest replaced the old stand-in block, so some of these cases still describe the old hall or the old block. Others show a real fault a player would meet. **Decide which for each case, and say so.** A real fault is mended in the game or its data. A stale expectation is rewritten to say what is true and intended now, never weakened, skipped or deleted to get green. Delete a case only when what it guarded no longer exists, and name what guards the rest.
- One cause at a time: reproduce it once, find the cause, mend it, run only the cases it explains. Don't chase follow-on errors of a case whose first error isn't mended.
- Every failed case's full log is in `$HOME/.local/share/christmas-swarm/red-logs/logs-routine-*/**/NAME.log`.
- `export GODOT_BIN=~/.cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot`. Headless only, never a window. **One Godot at a time:** four lanes share this Mac. Run cases with `python3 game/workshop/tools/run_regressions.py --only NAME ...`. Staged saves are made again by themselves when the inputs change; to look at a page without that, start Godot on the case with `GUNDAM_STAGE_FIXTURES` set to `game/workshop/verification/stage-fixtures/4c115b85e1cfe472`.
- Never raise a timeout or widen a tolerance to hide a clash. No full run, no `run_diagnostics.py`, no renders, no windows.
- Generated files are written by their generators only: `author_chest_build.py`, `author_workshop_blockout.py`, `author_leg_prototype.py`, in this order.
- Accepted machines (gantry, crane, foot, leg and hip rigs) keep their look, place and controls. New chest stands and racks may move.
- Player text follows AGENTS.md "Player-facing text"; list a changed string (old, new) in the handoff, not in the checklist, so the lanes don't collide.
- Never push. Commit each cause by itself. Commit messages end with `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`. No personal names, email addresses or home paths in committed files.

## Handoff

`design/game/handoff/swarm/RD3-handoff.md`, short: a table of the cases (cause, real fault or stale, what changed, result), and what is left.
