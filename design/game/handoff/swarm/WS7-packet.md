# WS7: the hall floor makes room for the arm mast, hand bench and head stand

You are WS7, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/WS7/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

Pages: `design/game/workshop-upper-body/floor-budget.md`, `hand-bench-floor.md`, `head-stand-floor.md`. State, measured numbers and the order of what is left: `design/game/handoff/swarm/WS5-handoff.md`, then this branch's commits since.

**The user has not said yes to moves 1, 2 and 3 yet.** They stay on this branch, one commit a move, so that each can be taken out alone. Nothing goes to main from here.

1. **The checkpoint** changes the layout, two game scripts, a tool and eight tests at once, for move 4, the arm floor's new places and the finger stock. Go through it piece by piece. A test may follow a thing that moved, never be loosened. Split what is right into one commit a move; take the rest out.
2. **Move 4** (workbench 4's worktop and end leg 0.115 longer to x 22.405, stand H stays) and **move 5** (x 6.22 to 7.52, z 3.8 to 5.0 clear for the chamber's lifting frames; their height is on `swarm/WM2`).
3. **Arm floor from the mast:** glove stands at mast (±1.7075, 4.25), both turned round, player at (∓2.18, 4.90); buttons' post at (1.25, −0.92). **From the hand bench:** the player stands at x ±1.38 beside it, ±1.30 at the push handles, behind at f 5.65; a place for the finger stock at the mouth of aisle 7. Walk each on paper and with the walking tests of `$SWARM_SCRATCH/WS3/kit/`.
4. Count islands and gaps with `workshop_smoke_test`. **The limits never go up** (65 islands, 10 narrow gaps) and no rule gets an exception. A move that needs either is dropped and reported.
5. Tests: `python3 game/workshop/tools/run_regressions.py --only NAME ...`, named cases only, at most four at a time. Always `crane_ride_clearance_test` and the four carry tests. The coordinator runs the rest on GitHub from your commit: list the names in the handoff.
6. Two sheets, "Now" beside "Planned", for the hip's bed and the ankle cradle's rack: name the place ids in `look_places.json`; the coordinator has them taken on GitHub.

## Your files

`game/workshop/`, `models/workshop/`, `design/game/workshop-upper-body/` and your handoff. Signs and other text the player reads: none new.

## At the end

Write `design/game/handoff/swarm/WS7-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
