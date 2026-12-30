# PC2: the power core's door and heart

You are PC2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/PC2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue PC1's lane on `swarm/core-build`: 345 of 770 pieces are playable. `PC1-handoff.md` says what stands; `PC1-packet.md` holds the goal (the player's own core on the robot), the reading list and the rules, all still valid. GitHub tests `092379717` meanwhile: before you finish, look at the runs of `swarm/core-build` (`gh run list -R rissole/gundam-build-simulator -b swarm/core-build`) and mend what is red. Pictures of the running game arrive in `$SWARM_SCRATCH/PC1look/`.

**Slice 3, the door:** door pages 1 to 22 on the bench, hung on the ring, with the controls Heavy door and Door lever from the rig packet. First settle the order: can the door be hung past the seated leads, by a sweep of the real solids over its whole path? If not, the design's order holds (door first, then coils and leads) and the pages move; if so, today's order stays. Say which and why.
**Slice 4, the heart:** heart pages 1 to 18 on the bench, pushed in with the control Lean, door shut, lever thrown. This is the core's great moment: the first glow is seen, and the heart lights the inside as the design has it.

Commit each slice playable and tested by itself. Smaller things from PC1's list belong in the slice they touch: hand movements that are only a click today, where the design gives them a movement of their own (ring nut, taps, presses), as long as neighbouring pages differ and existing gestures can be reused: at least one real movement on every page that has one in the design. Nested small builds need a home: join them to the core's existing rack or drawers.

Then, if quota and context are left, slice 5 (near panel, lid, clamps, pads). Slice 6, into the robot, gets a packet of its own.

## Your files

files under `game/workshop/`, `design/torso/core/` (only corrections found while building), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/PC2-handoff.md`.

## At the end

Write `design/game/handoff/swarm/PC2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
