# HD7: the head's pages 70 to 98 onto the joined chest

Astra lead, alone, on branch `swarm/head-join` (from the joined chest, `swarm/chest-ride`).

**Goal.** Branch `swarm/head-bowl` (`db94dc047`, never delete or change it) holds head pages 70 to 98: "Head skull", "Second eye", "Sensor bridge". Bring them onto this branch so the player can build them after the range finder, with everything mended that is known to be wrong. It goes into main after the chest. No new head pages: 99 to 113 are a later packet, and fitting the head to the robot is parked by the user. Don't build it.

Read, in this order: `HEAD-resume.md` in the main checkout's `design/game/handoff/swarm/` (state, "Next, in order" point 1), then on `swarm/head-bowl` `HS11-handoff.md`, then `AGENTS.md` ("Player-facing text", "Routine verification") and `game/workshop/tests/TESTING.md`. The test strategy there is newer than the head's branch: where they disagree, this branch wins.

## Steps, each its own commit

1. **Merge `swarm/head-bowl`.** Conflicts are expected in generated files (layout, lettering, part images): take this branch's version, then generate again. In tests and `tests/kit/` keep both sides' meaning. This branch retired repeated page tests and changed the runner; don't bring retired ones back. The part image check needs `GODOT_BIN`.
2. **The four guards** HD-101 and HD-102 still touch HD-111, HD-112 and HD-570 in the last tenth of their way in (`scripts/head_motion.gd`). Mend the way in, not the check.
3. **`run_review.py`'s seven references of the first eye:** `scripts/eye_drive.gd` must assign each name as a literal.
4. **Walk pages 70 to 98** with the manual's own walk and mend every page a player can't finish. Pages 80 to 98 were never reviewed. Look for the kinds of fault the chest had: a load whose own stand blocks its lift, a hole nobody can see, arrows that stop short of what the machine accepts, a control that glows but refuses.
5. The later stages that start from a finished head still load and pass their own walk (`head`).

## How

- `export GODOT_BIN=~/.cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot`. Headless only, never a window. **At most one Godot at once until 01:30, then two:** another lead uses this Mac.
- Generators, in this order: `author_head_parts.py`, `author_head_stand.py`, `author_head.py`, `author_chest_build.py`, `author_workshop_blockout.py`, `author_leg_prototype.py`. Each takes `--check`.
- Walks: `$HOME/.local/share/christmas-swarm/checkpoint-2026-12-31/bin/walks.sh $SWARM_SCRATCH/HD7/w1 stage:page:page ...`, pages counted from 1 within the stage, with `SAVES=` a folder of saves. Ready ones up to the range finder: `game/workshop/verification/stage-fixtures/4c115b85e1cfe472`. Make only the missing head saves (`GUNDAM_STAGE_FIXTURE_STAGES` with `tests/kit/stage_fixtures.gd`).
- Find the cause before you change anything, and mend it once. Never loosen a check, raise a timeout or widen a tolerance to hide a visible clash.
- `python3 game/workshop/tools/run_regressions.py --plan`, then only the cases that touch what you changed. No full run, no `run_diagnostics.py`, no renders.
- New or changed player text follows AGENTS.md and is listed (old, new) in the playtest checklist.
- Never push. Commit often and keep the handoff current: the weekly quota may end in the middle. Commit messages end with `Co-Authored-By: GPT-6.3 Astra <noreply@openai.com>`. No personal names, email addresses or home paths in committed files.

## Handoff

`design/game/handoff/swarm/HD7-handoff.md`: a table of pages 70 to 98 (walked, passed, mended, still failing and why), checks run with results, changed strings, what is left before main.
