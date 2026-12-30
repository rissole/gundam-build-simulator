# RVH4: review: the head's arms and top

You are RVH4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/RVH4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

You review "Head arms" (`head_arms`, twenty pages) on `swarm/head-stand`. You didn't build it. Change nothing in the game; write only your report. Play first; read `HS7-handoff.md` and `design/head/parts/build.csv` only afterwards.

1. **Play the stage from its start to its end as a first-time player** by real input at 1280x720, walking between the stations (HS7 staged those walks), nothing supplied within it: what is asked, what glows, where the arrow leads, whether part, place and control can be seen and reached from where the player really stands. Watch above all: the borrowed lid stud on "Two lifting beams" (does the player understand that it goes back?), the eight taper pins, the side beams off the spreader, "Set the top down", the six ring posts, the first brow screw on the bench.
2. **"Set the top down"** is the chapter's moment: can the player see the top come down on the posts while driving the hoist? Can the load be left, dropped, turned or driven off half pinned? Save, quit and load with it in the air.
3. **Shared code** changed against `origin/main` (guidance, targeting, saves, hoist): one page each of the signal box, Robot's eye and one arm bench: anything different there? An older save made at Range finder before this chapter existed: what does the player find?
4. **The way on:** after page 58 to Range finder and to Head entry; does anything of this chapter stand in the way there, for the player, the hoist or the crane?
5. **Texts:** short, with a name, words from `error-words.md`, nothing a light already says.

One Godot at a time; GitHub runs the full routine.

Report: at most one page: findings split into "blocks the merge" and "can follow", with step, what the player sees, how to reproduce, remedy; then: merge, merge after fixes, or don't merge.

## Your files

only `design/game/handoff/swarm/RVH4-handoff.md`.

## At the end

Write `design/game/handoff/swarm/RVH4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
