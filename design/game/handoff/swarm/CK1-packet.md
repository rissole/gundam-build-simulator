# CK1: the cockpit from its wheels up: wheels and floor

You are CK1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/CK1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head.** The chest's biggest untouched section is the cockpit. You build its first two parts: wheels (12 pages) and floor (14 pages). Design: `design/torso/chest/parts/hull.md`, `wheels.csv`, `floor.csv`, their `.py`, the pictures `wheels-together.jpg`, `floor-together.jpg`, `design/torso/chest/direction.md` (step 4 and "How the cockpit gets in"). How the chest's builders, generators and tests work: `CP6-handoff.md`, `CS5-handoff.md`; bench sections to copy: `cockpit_seat`, `cockpit_pedals`. Models are in `assets/chest/rest` and accepted. The branch starts on `4d33b6f8c`; thirteen red cases there (raised rack, cup trips, corner by the turning bench, two shelf depths) are being repaired by another lane: leave them.

1. **Places first:** one shelf place for every new kind, together with the chest's other stock, near its use; no new area. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). Other lanes hold the core dock (behind the chest), the shoulder socket's stand and the head's stand: keep out of their places.
2. **Stage "Cockpit wheels",** 12 pages on the bench: two geared drives with brakes, two plain wheels. The first drive is taught, the second goes quicker. A first movement before each closes: the wheel turns by hand, the brake holds it.
3. **Stage "Cockpit floor",** 14 pages on the track in front of the chest lift: frame, battery, cables; then it drops onto its wheels and rolls a little way, which is the reward. Check that the floor on the track leaves the chest lift, its yellow line, the hoist and the crane's trips free in every state of the chest; if the track is blocked by the chest's present state, say so and propose the order.
4. The usual rules: part, place and control glow and are seen from where the player stands; one thing per page; a different movement of the hand per page as the table says; a load stays on its hook until it holds itself; errors from `error-words.md`; no text a light already says; saves are never refused and never migrated; no player undo; accepted shapes and equipment stay where they are. A stage opens in the picker only when its last page is finished.
5. Input and cue cases under 100 s of GitHub's time each (twice yours), in the chest's section list. Checklist entries with stage, step and question; places for four pictures in `look_places.json`; software projections beside the design's pictures. By name: the new cases, one input and one cue case of seat, pedals and chest base, saves, picker, contract, objectives, completion, manual order, core parts, both shelf aims, storage, racks, `model_location_writes_test`, smoke. `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Commit after each page. If you run out of room, stop at a finished page (the wheels are a good end) and write the handoff. Final commit to `$SWARM_SCRATCH/CK1/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/CK1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
