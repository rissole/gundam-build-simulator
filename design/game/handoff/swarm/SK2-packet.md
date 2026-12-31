# SK2: the first shoulder socket, pages 22 to 37

You are SK2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/SK2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head.** Pages 13 to 21 of the first shoulder socket are built (`SK1-handoff.md`: read it first, "Next in order" is your list). Main (merge 68) is merged in by the lead; `.github/` isn't yours, don't merge main again. Design: `design/torso/chest/parts/sockets.md` with its pictures.

1. **Pages 22 and 23, the pull test:** the crane pulls on the ball until its dial says 500 kg and the ring won't let go; then the ring and ball come off again, the bolts go back in their own holes. The pull must be seen and felt: the rope tightens, the dial climbs, the stand holds, slack again. Every load stays on its hook until it holds itself, also over a save.
2. **Pages 24 to 26:** dust cap, yellow peg, the two halves changing places and onto the travelling rack with locked saddles ("From the socket peg to the travelling rack"). The rack is new equipment from the design, not a new idea: build it as drawn, places first, in nobody's way, clear of the dock, the cockpit's track, the intake decks and the head's stand.
3. **Pages 27 to 37:** spine, bridge, clevises, bushes, pins, plugs, armoured plugs. Pages 30 and 35 are cable pages: the simplest existing means, marked in the handoff; coils between two clicks come later as a shared tool.
4. Cut it into stages that end with something that moves or closes. A stage opens in the picker only when its last page is finished.
5. **Stop there.** Pages 38 to 41 need the skeleton standing with its back free: write down what they need. The second side comes after this, by data.
6. The usual rules: part, place and control glow and are seen from where the player stands; one thing per page; a different movement of the hand per page as the table says; screws with a stroke by the shared `linear` travel; errors from `error-words.md`; no text a light already says; saves are never refused and never migrated; no player undo; accepted shapes and equipment stay where they are. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24).
7. New input and cue cases under 100 s of GitHub's time (twice yours), true numbers in `case_seconds.json`. By name: the new cases, both flights of page 19 on the final layout, one input and one cue case of bearing, cup, joint and motor, storage, racks, core parts, both shelf aims, saves, picker, contract, objectives, completion, manual order, `model_location_writes_test`, smoke. `runner_contracts` may be red for the number of GitHub jobs alone: the lead raises that when the branches join; don't move cases around for it. Checklist entries with stage, step and question; software projections beside the design's pictures. `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Commit after each page. If you run out of room, stop at a finished stage and write the handoff. Final commit to `$SWARM_SCRATCH/SK2/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/SK2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
