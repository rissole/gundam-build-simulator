# HS9: the head's skull: pages 70 to 79

You are HS9, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HS9/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

Pages 1 to 69 of the head are built (frame, signal box, robot's eye, arms and top, range finder). This branch starts on `475ae9899`; another lane is joining that commit into main with the shoulder cup and split tests, so don't touch those two. Now the skull: the pieces that make it look like a head. Design: rows 70 to 79 of `design/head/parts/build.csv`, `bowl.py`, `guards.py`, `ring-holes.md`, `README.md`; pictures `bowl-together.jpg`, `bowl-apart.jpg`, `whole-front.jpg`, `whole-quarter.jpg`. How the head's builders work: `HS6-handoff.md`, `HS7-handoff.md`, `HS8-handoff.md`.

1. **Check first:** are models and stock for every kind on these pages there (`assets/head`, `assets/head/rest`, `head-parts.json`)? Accepted shapes stay as they are; only what has no model at all is made, in the same look, from the design's own geometry. Every kind has one place on a shelf, near its use, with the head's other stock; no new area. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24).
2. **Stage "Head skull", pages 70 to 79,** after "Range finder": hoops hung, bowl rings laid in, back plates bolted, side plates hooked over, front plate pressed in, crest stud, lower, middle and upper guard on the hoist, brow. The column "Control" is the point: hang, lay in, hook over, press, quarter turns are different movements of the hand, felt and visible, not one bolt loop ten times. A pair (left and right) is learnt on the first side and goes quicker on the second.
3. The guards and the brow come on the stand's hoist, each held until it holds itself; the hoist's empty way stays clear (HS7 found that the finished frame catches the empty hoist near x -7.5, z 4: check it again with the skull on). Every fastener is reachable from the floor or the step that is already there, and its place can be seen from where the player stands; no part passes through frame, arms, catches or range finder on its way.
4. The usual rules: part, place and control glow; one thing per page; errors from `error-words.md`; no text a light already says; saves are never refused and never migrated; no player undo. The stage opens in the picker only when page 79 is finished.
5. Input and cue cases under 100 s of GitHub's time each (twice yours). Checklist entries with stage, step and question; places for pictures of page 74, 76, 78 and 79 in `look_places.json`; software projections beside `whole-front.jpg` and `whole-quarter.jpg`, and say plainly where they differ.
6. By name: the new cases, one input and one cue case of each older head chapter, saves, picker, stage contract, objectives, completion, all manual order cases, core parts, both shelf aims, parts hall, `model_location_writes_test`, smoke; `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Commit after each page. If you run out of room, stop at a finished page and write the handoff; page 75 is a good end. Final commit to `$SWARM_SCRATCH/HS9/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/HS9-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
