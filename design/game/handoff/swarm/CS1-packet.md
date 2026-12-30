# CS1: the chest's shoulders: hub motor and turning joint

You are CS1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/CS1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) The chest is the robot's biggest open section (4,475 pieces, 493 playable), and all its bench work can be done in any order. You open a lane beside the skeleton: **the shoulders, where the arms will hang.** Order: hub motors (`hubmotor`, 72 pieces each, 11 pages), turning joints (`turn`, 16 pages), then the sockets (`sockets`, 41 pages; a later packet).

Read: `design/torso/chest/direction.md`, `parts/README.md`, `parts/hubmotor.md`, `parts/turn.md` with their pictures and csv; `CM1-handoff.md` ("Put a kind on a shelf and in a step": the models wait in `assets/chest/rest/`), `CP6-handoff.md` (`author_chest_build.py`, cockpit mounts and mount latch: the nearest pattern) and, on branch `swarm/SE1`, `SE1-` to `SE4-handoff.md` (the seat, a bench lane like yours; it isn't in main yet, read it there, don't merge it); on branch `swarm/arm-elbow2` `AL2-handoff.md` and `shoulder_motor.gd` (a motor built, spun and braked on the bench: same gestures, share its idea and not its file); `AGENTS.md`; `design/game/review-process.md`.
**Branches working in the same files:** `swarm/CP6` (skeleton) and `swarm/SE1` (seat) change `author_chest_build.py`, `chest-build.json` and the chest's tests too. Keep your entries together in one block, and your scripts in files of your own.

**Settle first and write down:** where the two socket stands are and what holds the turning joint there today (accepted equipment: use it as it is); where the 144 + 228 pieces are stored (`homes.csv` plans their bays); whether the second motor and the second joint can be taken finished, as with the arm's motors (default: yes, after the first one has run).

Two stages, each playable, tested, committed in slices:
1. "Shoulder motor" (`chest_hub_motor`): pages 1 to 10 on the bench, with its three moments: turn it by hand and it clicks from magnet to magnet; with the brake it won't turn, press the yellow button and it does; the end cap's twist.
2. "Shoulder joint" (`chest_turn`): the turning joint on its socket stand, ball ring, planets, stops, tongue, motor into the hub, and **the first turn of the whole joint**.
In the stage list they come after the last chest chapter there is and block none.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/torso/chest/parts/` (only corrections found while building), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/CS1-handoff.md`.

## At the end

Write `design/game/handoff/swarm/CS1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
