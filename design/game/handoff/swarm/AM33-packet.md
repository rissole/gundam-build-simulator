# AM33: the inside of the finger, modelled

You are AM33, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AM33/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) The stage "Robot finger" is playable (branch `swarm/finger`, worktree FG1, `FG1-handoff.md` in `$SWARM_SCRATCH/reports/`), but only 16 of its 105 pieces have finished models; the other 89, of 20 numbers, are drawn from the design's plain solids. They are just what the player holds in their hand in the first four pages. **Model these 20:** AR-541 drive plate, AR-542 worm bush, AR-543 turn sensor, AR-544 finger motor, AR-545 worm, AR-546 motor gear, AR-547 brass worm gear with its six holes, AR-548 dark quadrant, AR-549 lead ring, AR-554, AR-556 to AR-560, AR-567, and the fasteners H-10030, H-08050, H-10040 and R-32.

**Read first:** `design/arms/parts/finger.md`, `finger.csv`, `finger.py` (the shapes and seats win over everything), `finger-apart.jpg`, `finger-together.jpg`; the existing runs `arms_finger_bones`, `arms_finger_ends`, `arms_finger_armour` in `models/arms/` with their sources and briefs, as the pattern for method, finishes, names, budgets and checks; how `author_arm_parts.py` on `swarm/finger` takes models by number (so that yours drop in without a change in the game; its `--complete` must pass with them). Fasteners: look first whether `models/hardware/` has that size already; if so reuse its method and builder, no second kind of screw.

**What makes them good:** these are the first pieces of the arm a player ever handles, seen from half a metre. Real teeth that mesh (worm on quadrant, small gear on brass gear: check by turning them through one whole tooth pitch in the design's own seats), a motor that reads as a motor at a glance (wound body, sealed end, two lugs for its quarter turn), brass that shines, black plates with machined pockets, bright bearing faces, rubber that looks like rubber. The seats, bores and lugs stay as designed: nothing may touch where it didn't.

New runs, e.g. `arms_finger_drive` and `arms_finger_fittings`, all shape and acceptance checks green; budgets as in the design's brief, small pieces cheap (a screw stands in the hall dozens of times). A sheet beside the design's pictures: each piece large, the drive joined, and the open finger with the existing models: `models/arms/output/finger-inside.jpg`.

One Blender at a time, commit in slices. Don't touch files of other runs: another lead (AM32) works on the arm's covers in `RV3`.

## Your files

`models/arms/` (only new files for these runs, and shared lists that must name them), `models/hardware/` (only if a size is missing there), `design/arms/parts/finger.md` (only facts you measured) and `design/game/handoff/swarm/AM33-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AM33-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
