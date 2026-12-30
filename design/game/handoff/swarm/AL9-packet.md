# AL9: the robot's left hand: palm, four fingers, thumb, first grip

You are AL9, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AL9/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue the arm's second lane in the same worktree, now on `swarm/arm-hand`, one step beyond `swarm/arm-wrist` (`ca0672c90`), which RVW1 reviews at the same time; don't touch that branch. AL6 works at the mast on `swarm/arm-lines` (rows 174 to 210): rows 341 to 356 (rim clips, wrist lines, first power, boot) wait until both lanes are joined, so your stages supply them as absent, in the one function made for that.

Read `AL8-handoff.md`, `design/arms/parts/palm.md`, `finger.md`, `thumb.md`, `whole.csv` rows 357 to 434; `FG1-` and `FG2-handoff.md` with `finger_drive.gd`: **the stage "Robot finger" (`arm_finger`, 105 pieces) is already in the game and accepted**; the hand's fingers are the same finger in other places.

Stages, each playable, tested, committed in slices:
1. "Palm" (`arm_palm`), rows 357 to 368: on the hand fixture at the mast: wrist plate, posts, liner, pads, rails, blocks, socket bar, strips, wire.
2. "Fingers" (`arm_fingers`), rows 369 to 416: the player has built one finger; the design builds all four. Decide by the user's rules (build from single pieces; no row of the same clicks): default: the first finger comes from the finished stage "Robot finger", the second is built by hand in the same kit if the player wants it or taken by Swap, as with motors and rams; every finger is put on the palm by hand, plugged and bolted.
3. "Thumb and first grip" (`arm_grip`), rows 417 to 434: thumb with its sweep base, on the palm, wires, **the first grip with the control glove: the hand closes and opens with the player's own movement** (the arm's third set piece: make it good, seen from where the player stands), covers, guard, tubes, back plate.
The hand stands on its fixture until the wrist takes it; if the design mounts it at the mast from the start, follow the design.
The finger's known open point: a fist has a hole and is simpler than the picture; don't redesign, note what you see.

RVW1's report appears as `$SWARM_SCRATCH/reports/RVW1-handoff.md`: fix what blocks in commits of their own that touch nothing of your new stages and write the hashes in order into `$SWARM_SCRATCH/AL9/wrist-fix-commit.txt`.
**Loads:** the rules of `RVJ1-` and `RVJ2-handoff.md` in the same folder, with my decisions.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/arms/` (only corrections found while building), `models/arms/` (only bench tools the design names), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/AL9-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AL9-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
