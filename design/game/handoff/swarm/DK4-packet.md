# DK4: the cage's review, then the dock's rails

You are DK4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/DK4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

`DK3-handoff.md` says where you stand; `$SWARM_SCRATCH/reports/RVK2-handoff.md` is the cage's review: **merge after two fixes.**

1. **"Hang the ring" loses its draw** on loading and in staged fills: the mounted ring's pose is worked out again from all four strokes, after component sync, also where the mesh is missing (`thread_wind._draw`). Test poses, not only saved values; no 8 mm gap at release, at Shoulder motor or at core delivery.
2. **The fork hides the upper rear nuts,** and E still tightens through it: the fork counts for sight, and the cue leads to clear footing, from where the closing gap can be seen at an angle.
3. The small ones that cost little: the bearer rises with the stands for this job (the lead's answer: yes, by itself); the short sleeve's stroke is shorter; "Move the floor hoist" gives way to the over-obstacle cue when it is clear above.
4. Commit; that is what goes into main first: write it to `$SWARM_SCRATCH/DK4/cage.txt` at once.
5. **Stage "Core dock rails", pages 18 to 28,** by point 6 of `DK3-packet.md`, "Next in order" of your handoff and the drafts in `$SWARM_SCRATCH/DK3`. The lead's answers: one bench step per rail with its lip screws, the second quicker; the gauge's rest hangs on the rear ring. Places first. Open in the picker only when page 28 is finished; pages 21 and 25 are good stops.

**No new cable pages:** the user wants cables picked up as coils and laid between two clicks (`CABLES-task.md` in main, queued). Pages 32 to 34 wait for that; don't change the finished cable pages.

`swarm-check-private.py origin/main..HEAD` says "flagged 0". Commit after each page. Final commit to `$SWARM_SCRATCH/DK4/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/DK4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
