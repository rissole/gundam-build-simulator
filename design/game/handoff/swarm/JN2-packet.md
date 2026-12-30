# JN2: the join's thirteen red cases

You are JN2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/JN2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

The join (`4d33b6f8c`) had its first full run on GitHub: every job finished, the long tests are green, thirteen cases are red. Logs: `$SWARM_SCRATCH/JN1/logs/<part>/`. The causes, as far as the lead read them:

1. **The raised rack (`f43672b4e`) blocks three other loads.** `ChestRackB2Solid` now catches Front floor (60 mm) and both Bands (48 mm) as they lift: `floor_hoist_rack_input_test`, `chest_bands_crane_input_test`, `chest_base_heads_input_test`, `cue_chest_base_floor_2`, `cue_chest_frame_1`, `cue_chest_frame_2`, `cue_chest_frame_2_later`, `trips_chest_base_legs`, `trips_chest_frame`, and "30 loads come straight up" in `crane_ride_clearance_test`. Find a way for all of them: the solid follows what is really drawn (bearers only under Top plate and Flange, not over the bay's whole length), or those two pieces get their air another way. The hanger stays out of the floor. No place moves to another rack.
2. **The cup's trips in the foot world** (`crane_ride_clearance_test`): Shoulder cup rim: the load meets the beam brace on its approach, rider, platform and hook block meet the detachable knee fork, also at its seat; the saddle's pickup meets "the chest and cockpit". Decide case by case: if a player can really meet that state in the build order, the route changes; if the state can't exist (what that world has standing is only there long before or after), the world is staged rightly. Say which, with the reason.
3. **`chest_turn_drum_corner_input_test`, `chest_turn_plate_corner_input_test`:** "the hoist brakes with the operator" at the corner, 35 to 39 mm of room. Did the cup's fork stand, the head's stock or the test's split change the place? The player must get round that corner as before.
4. **`parts_hall_test`:** ch-804 and ch-806 are deeper than their shelf.

Then: one commit per cause; the thirteen cases, every trip group, every chest cue case, both shelf aims, storage, racks, picker, contract, `model_location_writes_test`, smoke by name, serially. Correct `case_seconds.json` from the logs of this run (parts 10, 12, 4, 8 and 18 took 18 to 19 of 20 minutes, parts 6, 11 and 20 only 12): the parts must come out even. No limits raised, no check dropped. `swarm-check-private.py origin/main..HEAD` says "flagged 0". Final commit to `$SWARM_SCRATCH/JN2/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `.github/`.

## At the end

Write `design/game/handoff/swarm/JN2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
