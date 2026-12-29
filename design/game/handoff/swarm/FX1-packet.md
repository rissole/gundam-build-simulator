# FX1: the torso core without collision after a stage starts

You are FX1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/FX1/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(You replace nobody: there is no checkpoint commit. This is game code, not modelling; the approved picture and the montage rule don't apply.) The fault, found by chance and not understood:

- Start the stage "Left-leg construction" (`left_leg_build`) directly: the torso core stands in its store without any collision shapes (0 solids; made again, it has 4). The player walks through it, and nothing can be aimed at there.
- `leg_armour_knee_input_test` fails when it runs alone on this Mac and passes on GitHub, where other cases run before it. Probably the same cause: something is filled in the first time something else runs.

1. **Reproduce** with a small headless probe (`python3 game/workshop/tools/run_regressions.py --only leg_armour_knee_input_test`, then a probe that starts each stage of `build-stages.json` once and lists every body on the floor, in a store or on a stand that has a mesh and no enabled shape). One Godot at a time, `--headless`, and it must quit by itself.
2. **Find the cause, not the case.** Order of start, a cached or shared resource, a stage's staged builds, a late load of `leg-armour.json` or the core's own shapes: prove it by a log line that shows when the shapes are missing.
3. **Fix it at the source**, for every build that takes that way. No "make it again after loading" patch in one stage.
4. **A test that keeps it away:** after starting any stage, every build the player can see and touch has its solids. Put it into an existing fast case if one fits (`game/workshop/tests/TESTING.md`, `game/workshop/tools/test_inventory.py`); it may not add more than a few seconds. It has to fail on the old code: show that.
5. Run what your change touches by name with `run_regressions.py --only`, never the whole suite. If another case turns out to depend on what ran before it, name it in the handoff.

## Your files

`game/workshop/scripts/`, `game/workshop/tests/`, `game/workshop/tools/test_inventory.py` and your handoff.

## At the end

Write `design/game/handoff/swarm/FX1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
