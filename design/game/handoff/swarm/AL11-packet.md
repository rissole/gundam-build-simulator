# AL11: the robot's hand, ready for main

You are AL11, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AL11/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue AL9's lane in the same worktree and branch (`swarm/arm-hand`, `fe443021b`). **Repairs only, no new stage.** Read `AL9-handoff.md` (its last section in `$SWARM_SCRATCH/reports/AL9-handoff.md` has the coordinator's decision about the fork) and `$SWARM_SCRATCH/reports/RVG1-handoff.md` with the decisions at its end; `design/game/rig-redesign/hand_cart.md`, `hand_holders.md`, `lifting_head.md`.

In this order, each a commit of its own:
1. **The first grip's view** (finding 4). Before you finish it: draw the player's real view, camera and field of view as in the game, at open, half and closed, into `$SWARM_SCRATCH/AL11/grip.jpg`, look at it yourself and change it until both hands read at a glance. The coordinator looks at this picture too.
2. Player strike and spinning plate at 433 (finding 1).
3. Order of the flange screws and the lifting head at 426 to 428 (finding 2), data and page together.
4. The plate's holder and the double holders in "Palm" (finding 3).
5. Digits carried in both hands from Workbench 4 to the fixture (finding 5), with save and reload on the way.
6. Covers' ways at 430 and AR-644 (finding 6).
7. The outer fork against AR-568 and AR-564: the fork gives way, all four feeds clear at 100 poses.
8. Swap's marker (finding 7), then the three small ones.
Then play all three stages once through from load to end by real input, without supplied steps, and one cold start (fresh process) for each kind of direct operation you changed.

AL10 works at the same time on `swarm/arm-joined` on one shared lift for everything that hangs at the mast (`arm_lift.gd`): don't write another; where a hand load hangs, keep your change small and name it in the handoff, so that it can move over when the branches join.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/arms/`, `design/game/rig-redesign/` (only corrections found while building), `models/arms/`, `models/rigs/` (only the hand bench's fork, post and glove stand), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/AL11-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AL11-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
