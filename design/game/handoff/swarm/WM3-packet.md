# WM3: the crane's two turning frames for the booster chamber

You are WM3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/WM3/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

The brief is `models/rigs/chamber-frames/brief.md`. It was written for a run that commits nothing and changes one file; as the lead you also own its spec, check and sheet.

1. **Check:** `check.py` was being tried on plain blocks with 44 planted faults (`rough.py -- FOLDER all`). Logs and notes: `$SWARM_SCRATCH/WM2/handoff.txt`, `rough/faults.log`, `rough/motion.log`. Finish it: clean blocks pass, every planted fault is refused, a whole run takes under two minutes.
2. **Known hole in the brief:** the ring frame's hoop needs a 1.5 mm relief behind each sleeve lining (bore .0125 on r .542 reaches .5545, the hoop's inside is .554). Put it in brief and spec.
3. **Model** all five GLBs with `build.py`: both frames, the guide pad and the two paint marks. Same make, paint and weight as `models/workshop/output/ring_stand.jpg`. At a glance one must see where a frame grips, that it is shut, and which way it will turn.
4. **Sheet:** `sheet.py` draws them on the real chamber and rings: gripped, half turned, set down. Look at it as the player would, from the ride platform 2.4 m away and from one metre.
5. Handoff for Game Integration: node names, pivots, travels, sizes and weights, storage height for the floor lead (WS7 keeps x 6.22 to 7.52, z 3.8 to 5.0 clear).

## Your files

`models/rigs/chamber-frames/` and your handoff.

## At the end

Write `design/game/handoff/swarm/WM3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
