# MK2: the neck cover's lugs, a quarter round

You are MK2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/MK2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue MK1 in the same worktree and branch (`swarm/MK1`, `3b4b3decb`). Your question is answered: shut as recorded, both lugs of CH-371 stand over the slots of CH-363 (84 to 96 degrees, front and rear), so the cover would drop out.
1. Change CH-371 only: turn its two lugs with their feet 90 degrees about the cover's middle, from front/rear to left/right. That is the two pairs of boxes in the CH-371 line of `design/torso/chest/parts/neck.py`; `underside_cover()` in `chest_plates_02.py` takes them from there. Disc, hole, recess, the painted mark and the recorded pose stay. CH-363 stays as it is.
2. Prove on the exported meshes: a quarter turn before shut the lugs pass through the slots with clearance on the whole way up; shut, they bear on the plate over their full width with none of it over a slot; in between nothing touches at 91 poses, screws, washers and rubber parts of the neck included.
3. Export only what holds CH-371; import; collision shapes and part images of that part if they follow from it; the chest's part tests, `chest_wall_cover` cases if the branch has them, data and text review. `parts.csv` and neck.md say how the cover locks.
4. One picture from above and one from below, entering and shut (`$SWARM_SCRATCH/MK2/lugs.jpg`).
Write the hash into `$SWARM_SCRATCH/MK2/ready.txt`; hand off in 12 lines. Don't push.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `models/`, `design/torso/chest/`, `design/game/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/MK2-handoff.md`.

## At the end

Write `design/game/handoff/swarm/MK2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
