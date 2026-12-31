# AC1: the pages that put the chest together and onto the robot

Astra lead, alone, on branch `swarm/chest-pages-a`.

**Your stages, in this order:** `chest` (page 1 has every page of the waist: `chest:1:9999`), `chest_front_on`, `chest_belly_on` (15 pages), `chest_hatch_on` (6), `chest_intakes_on` (6), `chest_top_on` (2), `chest_air_test` (2), then `core`, `backpack`, `left_arm`, `right_arm`, `pauldrons` (`stage:1:9999` each).

**Known already.** Pass: `chest_front_on:1`, `chest_top_on:1` and `:2`, `chest_hatch_on:1` and `:2`, `chest_intakes_on:1` to `:4`. Fail:
- `chest:1:9999`: from the ropes no hanging pose sees `chest/washer_1`, `chest/bolt_1`, `chest/washer_4`. Braced poses 10 to 20 degrees to either side of the straight line do see them, but only over 20 to 40 cm of height, and `rope_access.gd _predict_service` samples every 30 cm. A player needs an easy view, so look for a better aim point (`target_offset`, or a shape that hides the hole without a visible part there) before you sample finer; the prediction runs during play and must stay cheap.
- `chest_front_on:2`: washer `W-24__CH037` from every stand; the other three and all four bolts pass now.

## The state you start from

The chest builds from its first stage to its last on this branch and stands on the robot, but only with the hand work supplied. The manual's own walks press real keys and look from real standing places, and they still find pages a player can't finish. Your job is to find those pages in your stages and mend them in the game.

Read first, and no more than this: `AGENTS.md` ("Player-facing text", "Routine verification"), `game/workshop/tests/TESTING.md`, and commit `HEAD~1` (`git show --stat HEAD~1`, then its diff of `scripts/` and `tools/`): it mended six faults of the kinds you will meet.

## How to work

1. `export GODOT_BIN=~/.cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot`. Headless only, never a window. At most two Godots at once.
2. Walk your pages: `$HOME/.local/share/christmas-swarm/checkpoint-2026-12-31/bin/walks.sh $SWARM_SCRATCH/AC1/w1 stage:first:last ...` (pages count from 1 within the stage; one page a walk). It uses the made saves in `game/workshop/verification/stage-fixtures/6b51e8cf9d4bdc6b`. Don't make new saves. A page that needs a later state than its stage's start gets its earlier pages supplied by the walk itself.
3. For each failure find the cause before you change anything. Fix the root once: ten pages that fail on one cause are one fault. Then walk that page again, and one neighbour that shares what you changed.
4. Commit after each mended cause, with a message saying what the player couldn't do.

What the faults have been so far:
- "Blocked by ..." on a held key: `scripts/service_crane.gd _sweep`. Print the shapes with `WORKSHOP_SWEEP_DIAGNOSTIC=1`. A load's own stand belongs in `source_rests()` or the receiver's `hardware`. A stand that really is in the way gets moved or lowered.
- "no stand takes it (Can't see from here)": the aim point is hidden. `target_offset` in the generator, along the fastener's own axis (up to about .08), measured, never guessed. Prefer a point many standing places see over one that barely passes.
- "the floor hoist has no room": the slot's `stood` direction in the generator.
- "never reached": an earlier objective on the page fails, or its `requires_state` is never met. Mend the first one.

Probes to copy into `game/workshop/verification/` (ignored by git) and adapt: `lead_see.gd` (from where a hole is seen), `lead_who.gd` (what stops a load), `lead_down.gd`, `lead_mesh.gd` (do the visible parts really meet), all in `$HOME/.local/share/christmas-swarm/checkpoint-2026-12-31/`.

## Rules

- `chest-build.json`, `workshop-layout.json`, `robot-definitions.json` and `manual-chapters.json` are generated. Change `game/workshop/tools/chest_*.py`, then run in this order: `author_chest_build.py`, `author_workshop_blockout.py`, `author_leg_prototype.py`. Each takes `--check`.
- Never loosen a check, raise a timeout, widen a tolerance to hide a visible clash, or take a page out of the walks. If the walk itself is wrong, say why in the commit.
- Don't redesign a machine the player already knows (foot, leg and hip rigs, the gantry, the crane).
- Text a player sees follows AGENTS.md. List every new or changed string (old, new) in your handoff.
- No full test run, no `run_diagnostics.py`, no renders. After your last fix run `python3 game/workshop/tools/run_regressions.py --plan` and only the cases that touch what you changed.
- Never push. Commit messages end with `Co-Authored-By: GPT-6.3 Astra <noreply@openai.com>`. No personal names, email addresses or home paths in committed files.
- The weekly quota may run out in the middle: commit often and keep the handoff current after every commit, so another agent can take over from it.

## Handoff

`design/game/handoff/swarm/AC1-handoff.md`: a table of your pages (walked, passed, mended, still failing and why), changed strings, what is left.
