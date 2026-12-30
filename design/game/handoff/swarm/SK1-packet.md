# SK1: the rest of the shoulder sockets

You are SK1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/SK1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head.** "Shoulder cup" (pages 1 to 12 of `design/torso/chest/parts/sockets.md`) is built; this branch starts on it. You build the rest of the first socket, pages 13 on, and then the second. Design: `sockets.md`, `sockets.csv`, `sockets.py`, pictures `sockets-together.jpg`, `sockets-apart.jpg`, `turn.md`. How it is made: `CS5-handoff.md`, `CP6-handoff.md`, `chest_cup.py`, `chest_turn.py`. Models are in `assets/chest/rest` and accepted.

1. **Places first:** one shelf place for every new kind, together with the chest's other stock, near the turning stand; no new area. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). Other lanes hold the core dock, the chest's track with the cockpit floor and the head's stand: keep out of their places.
2. **The first socket is taught, page by page;** cut it into stages of a sensible length, each ending with something that moves or closes. **The second socket goes quickly** with the same code by data, joint, motor and cup included: name in the handoff what of the second side exists already and what doesn't.
3. Where the finished sockets wait until the lift is down and the back is free: as the design says, in nobody's way, kept by the save.
4. **Cables:** the user wants them picked up as coils and laid between two clicks (queued, a shared tool comes later). Pages that are only a cable: build them by the simplest existing means and mark them in the handoff; no new cable mechanism.
5. The usual rules: part, place and control glow and are seen from where the player stands; one thing per page; a different movement of the hand per page as the table says; a load stays on its hook until it holds itself; errors from `error-words.md`; no text a light already says; saves are never refused and never migrated; no player undo; accepted shapes and equipment stay where they are. A stage opens in the picker only when its last page is finished.
6. Input and cue cases under 100 s of GitHub's time each (twice yours), in the chest's section list. Checklist entries with stage, step and question; places for at most four pictures per stage in `look_places.json`; software projections beside the design's pictures. By name: the new cases, one input and one cue case of shoulder motor, joint and cup, saves, picker, contract, objectives, completion, manual order, core parts, both shelf aims, storage, racks, `model_location_writes_test`, `runner_contracts`, smoke. `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Commit after each page. If you run out of room, stop at a finished page (the first socket complete is a good end) and write the handoff. Final commit to `$SWARM_SCRATCH/SK1/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/SK1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
