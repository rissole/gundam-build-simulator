# JT1: two tools: join a branch, and every trip against every finished build

You are JT1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/JT1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

You start from main 62 (`b16f35f92`). Getting finished branches into main costs more time than building them. Two causes: every merge conflicts in the same generated files and lists, and finished equipment turns out to stand in the way of a later crane or hoist trip, found one case at a time. No game changes in this packet: tools and tests only.

**1. `game/workshop/tools/join_branch.py BRANCH`.** Merges BRANCH into the current worktree's branch.
- Generated files (layout, lettering sheets and regions, part images and fingerprints, and whatever else a generator writes whole): never merged; after the sources are merged it runs the generators in their right order, imports, runs them again where one needs the import, and commits the result with the merge. Find the list from the generators' own `--check`, not by hand.
- Lists where both sides only add entries (cases, walks, staged saves and times in `test_inventory.py` and its data; places in `look_places.json`; checklist sections): both sides kept, no duplicates, valid syntax.
- Every other conflict stays for a person: it stops, names the files, and `--continue` goes on after they are solved. It never guesses in a script of the game.
- At the end: no conflict markers, `.uid` files present, data and text rules of `run_review.py` green, and one line with the cases both sides touch.
- Prove it on real merges in a scratch clone: `swarm/head-stand` at `88208a2d4` with `ecf4ef515` (17 conflicts), and `4376a231f`'s parents. Say how many files still need a person.
**2. The lists by section, if it stays small:** split what conflicts most in `test_inventory.py` into one data file per part of the robot, read by the same names. The runner, shards and checks must give exactly the same cases and parts before and after.
**3. One clearance test for every trip.** For every crane trip (both ends, platform and landing zone, the waiting crane) and every floor hoist trip (stand, way in, way out empty) in the picker's order: which build, stand, rack or cart that stands there by then is in the way, by how much. Build on `crane_ride_check.gd`, `engine_trips_test` (on `swarm/BPI5k`), `crane_teleporter_test` and the hoist's own hulls; reuse their rules, don't write a second set. It names trip, stage, obstacle and depth for all of them at once, not only the first. Only obstacles that really stand there at that stage count. Under 90 s on GitHub, split if longer; routine, not diagnostic.
What it finds on main: list it in the handoff with stage and step; fix nothing.

One Godot batch at a time. Commit each of the three on its own, so that 1 can go in without 3.

## Your files

`game/workshop/tools/`, `game/workshop/tests/`, `design/game/handoff/swarm/JT1-handoff.md`, `design/game/review-process.md`.

## At the end

Write `design/game/handoff/swarm/JT1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
