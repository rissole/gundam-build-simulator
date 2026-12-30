# AM26: the whole left arm, brought together

You are AM26, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/AM26/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

Picture: `design/arms/images/arm-mix.jpg`, chosen by the user. State, tools and traps: `design/game/handoff/swarm/AM23-handoff.md` (its round was stopped half way: only the pauldron frame's result counts) and `AM21-handoff.md` for the thread table.

1. **Threads:** `swarm/AR-27`, "Modelled by Astra". Merge, count the turns on the sheet, run `shape.py -- faults 152 261 382 390 395 433 449 453`.
2. **Common round** over all runs with `$SWARM_SCRATCH/AM23/rounds.sh`, and `batch.py -- bone_simple` for the pole cap's thread.
3. **The forearm's new shape:** `swarm/AR-form` holds Astra's result in `design/arms/parts/` (`form-notes.md`, `form-compare*.jpg`). The coordinator judges it by eye first; its word stands in the last commit message there. Accepted: merge, run `whole_fit.py`, then the elbow from 0 to 140 degrees with the closed barrels (`bend.py`). A clash you can't cure without changing what the picture shows goes under "Questions" with a picture.
4. **Armour in the new shape:** bring briefs 12a, 12b, 12c up to it and model them yourself, one run after the other. Plate 683 is gone if the new shape drops it.
5. The scripted parts and the rest from the handoff's list, starting with what shows from outside: `swarm/A12` (`c0d38ede`), `swarm/hand-gears` (`1a424c77`), the slots of AR-472, briefs 07a3, 08a, 08b, motor core, 09.
6. One sheet for the user: the whole arm in the four views of the picture, each beside it. The hand comes from `swarm/hand-models`.

## Your files

`models/arms/`, `design/arms/` (not finger, thumb, palm) and your handoff.

## At the end

Write `design/game/handoff/swarm/AM26-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
