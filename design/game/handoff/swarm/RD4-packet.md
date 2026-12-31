# RD4: hand movements of the chest that fail

**Goal.** Each hand movement below works for a player with real keys and mouse, and its case passes.

Cases, by likely cause:

1. **The dock's pushed and turned pieces** (one cause is likely: "reverse and release", "partial load", "one pixel left"): `chest_dock_across_input_test`, `chest_dock_pull_input_test`, `chest_dock_plugs_input_test`, `chest_dock_sockets_input_test`, `chest_dock_coils_input_test`.
2. **E at the shelf takes nothing, or the aim means another part:** `chest_trial_input_test` (OR-754), `chest_dustcap_input_test` (CH-825), `chest_hub_input_test` (CH-480's drawer).
3. **A build let go on the crane or bench has no home** (`workshop.gd:762 suspend_build`, a script error a player would meet): `cue_chest_frame_bench_9`, `cue_chest_frame_bench_13`.
4. `chest_power_light_input_test` ("gauge out and lamps dark").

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

`design/game/handoff/swarm/RD4-handoff.md`, short: a table of the cases (cause, real fault or stale, what changed, result), and what is left.
