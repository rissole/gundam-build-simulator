# HT1: the intakes up to main, then the chest's hatch

You are HT1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HT1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head.** You start on the finished intakes (`IN1-handoff.md`) and build the chest's hatch: 29 pages, 176 pieces. Design: `design/torso/chest/parts/hatch.md`, `hatch.csv`, `hatch.py`, pictures `hatch-together.jpg`, `hatch-apart.jpg`. Models are in `assets/chest/rest` and accepted.

1. **First bring the intakes up to main:** the merge of `origin/main` (merge 68) is committed, chest and layout regenerated once; don't merge main again, `.github/` isn't yours. Check the merged checklist, `case_seconds.json`, `cases_chest.py` and `author_workshop_blockout.py`, import, regenerate chest, layout and lettering, and run the named intake cases plus `runner_contracts`, layout, both shelf aims, core parts and one input and one cue case each of shoulder cup and pedals.
2. **The intakes' open mesh findings:** the lead's answers: yes, the drawer's two inserts and the wire get their own rear approach in the design data before the drawer slides, on both sides; the squeeze table names both drawers. Sending straight to the waiting deck stays. Coil and strap contacts near 1 mm: check whether the design means a press fit and say so there; if it doesn't, leave them red and named. No limit goes up. Commit and write that commit to `$SWARM_SCRATCH/HT1/intakes.txt` at once: it is reviewed and merged first.
3. **The hatch.** Places first: one shelf place for every new kind, with the chest's other stock, near its use; no new area. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). Other lanes hold the core dock, the turning stand and the sockets' rack, the cockpit's track and the head's stand: keep out of their places.
4. Cut it into stages as the design does: catch, opener, frame and armour, works into the frame; each ends with something that moves: the hook springs back, the clutch slips evenly, the catch goes clack. The planets' three rounds and the fourteen wedges: teach the first, the rest go quickly, every piece still handled.
5. **Pages 'On the chest'** need the chest up and its tunnel's edge, which don't stand yet: build everything up to "Seal and red knob", let the finished hatch wait where the design says, kept by the save, and name in the handoff what the last pages need. No substitute for the chest.
6. The usual rules: part, place and control glow and are seen from where the player stands; one thing per page; a different movement of the hand per page as the table says; a load stays on its hook until it holds itself; errors from `error-words.md`; no text a light already says; saves are never refused and never migrated; no player undo; accepted shapes and equipment stay where they are. Wires: the simplest existing means, no new cable mechanism (coils laid between two clicks come later as a shared tool). A stage opens in the picker only when its last page is finished.
7. Input and cue cases under 100 s of GitHub's time each (twice yours), in the chest's section list. Checklist entries with stage, step and question; at most four pictures per stage in `look_places.json`; software projections beside the design's pictures. By name: the new cases, one input and one cue case of intakes, pedals and cup, saves, picker, contract, objectives, completion, manual order, core parts, both shelf aims, storage, racks, `model_location_writes_test`, `runner_contracts`, smoke. `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Commit after each page. If you run out of room, stop at a finished stage and write the handoff. Final commit to `$SWARM_SCRATCH/HT1/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/HT1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
