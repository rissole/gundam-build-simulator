# SH2: the shoulder motor and joint join the neck box and the arm

You are SH2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/SH2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue SH1 in the same worktree and branch (`swarm/shoulders`, `3c9e0e11c`). Nothing new is built. Two batches go into main ahead of you: the thrust frame with the whole left arm, then the neck box.
1. **Merge `731d2474f`** (local branch `swarm/CP6-s6`: main with the pilot's seat, thrust frame, arm, neck box). 23 files conflict. Both sides stay. Order in the picker: Covers and posts, Neck box, Pilot's seat, Pilot's pedals, Shoulder motor, Shoulder joint, Power core shell. If the build itself needs another order between the neck box and the shoulders (what stands on the chest, what the hoist or crane must pass), say why and choose what the parts demand.
2. **Two things were done on both sides; keep one of each:** the split of the slow manual order cases (the neck box's walk goes straight to its own pages, which made part 4 four times as fast; keep that method and bring your page ranges into it) and the check that test parts are even (`regression_support.py`, `test_runner.py`: theirs counts staged saves for each part and is the stricter one). The geometry review has five parts now (`tests.yml`): stays.
3. Generated files (chest build and parts, layout, lettering, part images, robot content) are made again by their tools with `GODOT_BIN` set, two headless imports, never merged by hand.
4. **The clutter limits hold with everything standing**, the neck's trestles and crane pick places as well as your three rings on the shelves: 62 islands, 8 narrow gaps at the start, 65/68 and 10 with inserts. No limit goes up, no accepted equipment moves. Walk the trips of the neck box and of the two shoulder stages that pass each other.
5. Serially: every conflicted case, contract, picker, layout, storage, racks, both aim cases, parts hall, robot content, objectives, manual walk and order, all shoulder and neck cases, the crane rides, hangar shell, `test_runner.py`, data and text review.
Write the hash into `$SWARM_SCRATCH/SH2/ready.txt` only when all of it holds; hand off in 20 lines. Don't push.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/`, `models/`, `.github/`, `.agents/`, `.claude/`, `.codex/` (all by the merge only), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/SH2-handoff.md`.

## At the end

Write `design/game/handoff/swarm/SH2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
