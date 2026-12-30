# IN1: the chest's intakes on the bench

You are IN1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/IN1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head.** You build the chest's intakes: ochre grille, vanes, filter, fan; 28 pages, two alike. Design: `design/torso/chest/parts/intake.md`, `intake.csv`, `intake.py`, pictures `intake-together.jpg`, `intake-apart.jpg`. How the chest's builders, generators and tests work: `CP6-handoff.md`, `CS5-handoff.md`; bench sections to copy: `cockpit_pedals`, `chest_hub_motor`. Models are in `assets/chest/rest` and accepted. The branch starts on `4d33b6f8c`; thirteen red cases there (raised rack, cup trips, corner by the turning bench, two shelf depths) are being repaired by another lane: leave them.

1. **Places first:** one shelf place for every new kind, together with the chest's other stock, near its use; no new area. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). Other lanes hold the core dock, the shoulder socket's stand, the cockpit's bench and track and the head's stand: keep out of their places.
2. **The first intake is taught, page by page; the second goes quickly** with the same code by data: each stack lights its next piece and its seat, every fastener is still handled. Cut the 28 pages into stages of a sensible length, each ending with something that moves: the fan runs, the vanes open and close.
3. The finished intakes wait where the design says until the chest front is there; they stand in nobody's way and are kept by the save.
4. The usual rules: part, place and control glow and are seen from where the player stands; one thing per page; a different movement of the hand per page as the table says; errors from `error-words.md`; no text a light already says; saves are never refused and never migrated; no player undo; accepted shapes and equipment stay where they are. A stage opens in the picker only when its last page is finished.
5. Input and cue cases under 100 s of GitHub's time each (twice yours), in the chest's section list. Checklist entries with stage, step and question; places for four pictures in `look_places.json`; software projections beside the design's pictures. By name: the new cases, one input and one cue case of pedals and shoulder motor, saves, picker, contract, objectives, completion, manual order, core parts, both shelf aims, storage, racks, `model_location_writes_test`, smoke. `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Commit after each page. If you run out of room, stop at a finished page (the first intake complete is a good end) and write the handoff. Final commit to `$SWARM_SCRATCH/IN1/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/IN1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
