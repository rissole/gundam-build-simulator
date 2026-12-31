# DK5: the core dock joined with main

You are DK5, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/DK5/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

The core dock's pages 1 to 28 (`DK4-handoff.md`) are built; cables and cage are reviewed and fixed, the rails are in review elsewhere. Main has meanwhile taken the neck box, the shoulder motor's neighbours, the shoulder cup and the head's arms and top (merge 68). **You make this branch ready for main; no new pages before point 4 is green.**

1. **Merge `origin/main`.** Both sides changed the chest's generators, storage, equipment factory, head's stand bays, tests' numbers and generated models, images and lettering. Merge the sources by hand so that nothing of either side is lost; take generated files from main and make them again with their generators, never by hand. `.github/` must end exactly as in main (`git diff --quiet origin/main HEAD -- .github`), it is on your list only because of the merge. Commit the merge as soon as sources and data are consistent.
2. **Places:** both sides put stock into the same aisles. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24); main's places stay where they are, yours move. Head-room under racks: the hanger of a crane or hoist load must not pass through the floor (main's `trips_*` cases).
3. **The chair under the rail (CH-162 in the cradle CH-152, 2.1 mm overlap):** the lead's answer: the chair gets a curved underside to the bore, in the design data and the model; it is a hidden face, nothing else changes. The four upper H-12080 heads: a screw that can be seen and gripped while it stands proud is enough; the audit measures at that pose if it has one, otherwise leave it red and named.
4. **Checks by name:** all cases of both stages, neck box, cup, motor and head arms (one input, one cue each), every `trips_*`, storage, racks, core parts, both shelf aims, picker, contract, objectives, completion, manual order, `model_location_writes_test`, saves, `runner_contracts`, smoke. `case_seconds.json`: true numbers for new cases; every GitHub job stays under its limit; cases near 140 s are split. `swarm-check-private.py origin/main..HEAD` says "flagged 0".
5. Write the commit to `$SWARM_SCRATCH/DK5/join.txt` at once; the lead orders the full run. Then, if there is room, **pages 29 to 31** of the dock (32 to 34 wait for the coil cables).

Commit after each point. Final commit to `$SWARM_SCRATCH/DK5/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/`, `.github/` (only as main has it).

## At the end

Write `design/game/handoff/swarm/DK5-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
