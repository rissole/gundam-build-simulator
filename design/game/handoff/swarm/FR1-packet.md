# FR1: the chest's front, then its top

You are FR1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/FR1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- **Build, don't test for hours** (user, 31 December: "absolutely bogged down by tests"). On this Mac run only the input and cue case of the page you just built, the one check of its stock and the smoke test. No test command longer than five minutes; no lists of neighbours, saves, picker, manual order, shelf aims or whole chapters: write those names into `$SWARM_SCRATCH/<your run's name>/ask.txt`, one line, and go on building; the lead runs them on GitHub. No new test where an existing one already proves the same movement.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head,** and "very little code is actually written, just absolutely bogged down by tests": page after page, a commit each. Known movements by the shared implementations and data; a movement that is really new gets its own code. This branch carries the finished intakes and the hatch (`HT2-handoff.md`); both are in test on GitHub: leave them. Design: `design/torso/chest/parts/armour.md` with `front.py`, `front.csv`, `top.py`, `top.csv` and the pictures there. Models are in `assets/chest/rest` and accepted.

1. **Places** for the kinds of front (219 pieces) and top (114), with the chest's other stock; no new area. Other lanes hold the core dock and core frame, the turning stand and the sockets' rack, the cockpit's track, the pilot's benches and the head's stand.
2. **Front:** all pages that can be built before the skeleton stands with the cockpit in it, on the stand the design names; stages that end with something that locks, turns or swings. What comes left and right: the first side is taught, the second goes quickly by data.
3. **Top** the same way.
4. Pages that need the standing chest (hang the front, press in the intakes, stand the hatch's lugs, top onto the shoulders): name in the handoff exactly what they need; the finished pieces wait where the design says, kept by the save.
5. The usual rules: part, place and control glow and are seen from where the player stands; one thing per page; movements from the shared ones wherever one fits, with travel to be seen; a load stays on its hook until it holds itself; errors from `error-words.md`; no text a light already says; saves are never refused and never migrated; no player undo; accepted shapes and equipment stay. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). A stage opens in the picker only when its last page is finished. Wires and cables: the simplest existing means.
6. Checklist entries with stage, step and question; one montage beside the design's pictures at the end. **The approved picture decides:** say where the model shows raised panels, ribs or grooves the picture doesn't have; don't change accepted models. `swarm-check-private.py origin/main..HEAD` says "flagged 0". `.github/` isn't yours; don't merge main.

If you run out of room, stop at a finished stage and write the handoff. Final commit to `$SWARM_SCRATCH/FR1/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/FR1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
