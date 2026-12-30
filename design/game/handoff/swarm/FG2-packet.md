# FG2: the robot finger: real inner parts, up to date, green

You are FG2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/FG2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) The stage "Robot finger" plays; its pictures are in `$SWARM_SCRATCH/FG1look/sheet.jpg`. Read `$SWARM_SCRATCH/reports/FG1-handoff.md` and, on `swarm/finger-models`, `AM33-handoff.md`.

1. **Merge `02b1c92b1`** (`swarm/head-range`: main, arm mast, floor, thigh plate, eye and range finder with the latest `head_drive.gd`), then **`swarm/finger-models`** (the 20 inner numbers, finished). Resolve by meaning, keeping both sides' work; for conflicted JSON use `python3 $SWARM_SCRATCH/bin/json3.py FILE`, then run the generators. A generated file is regenerated, never picked by side. Afterwards, with `GODOT_BIN` set and nothing else running Godot: import, `render_part_images.py`, `author_lettering.py`, `--check`, import, then `run_review.py --no-regressions --no-geometry main...HEAD`. Search the whole tree for left conflict markers: the review doesn't find them in every file.
2. **The real models in:** retire the plain drawn stand-ins (`drawings.glb`, the list in `author_finger_meshes.py`); `author_arm_parts.py --complete` and `--complete --check` pass. Look at the shelf cards and the manual's pictures again with the new parts.
3. **The short finger's lead** has another shape than the long one's: by the project's rule that is another part with its own number. Give it one in the design (`design/arms/parts/finger.py` and its tables) and in the models' data; the playable long finger stays as it is.
4. **Red on GitHub** (`$SWARM_SCRATCH/FG1ci/`): `parts_hall_test` (null instance, `global_basis`); `shelf_aim_test` (the count of the legs' cards follows the stock; none missed, no limit up); routine part 5 was cut off at 20 minutes: take the split into eight parts and its fresh `case_seconds.json` from commit `7aaa1f7e4` on `swarm/SE1`.
5. **What the pictures show:** in `finger-crank` and `finger-half` the prompt "Robot finger: Curl the finger" stands beside the crank, while the crank itself is the thing to hold: aimed at the crank it must offer the crank's own action. In `finger-shelf` the panel says "ROBOT STRUCTURE COMPLETE" while this stage stands alone: right for the game's other stand-alone stages too? Handle it as they do. The arrows, small controls and turning cues now come from the shared head drive: use its fixes, delete the finger's own copies.
6. **A player's check** of all 11 pages by real input in one go from the stage's start, with save and load inside each hand movement, each control seen and reachable, the finger carried to aisle 5 without its 1.4 m going through walls or racks.

## Your files

everything the two merges bring; your own changes only in `game/workshop/`, `design/arms/parts/finger*`, `models/arms/` (only the lead's number), `.github/workflows/tests.yml` (only the eight parts), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` and `design/game/handoff/swarm/FG2-handoff.md`.

## At the end

Write `design/game/handoff/swarm/FG2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
