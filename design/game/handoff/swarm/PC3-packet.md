# PC3: the power core closed up and into the robot

You are PC3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/PC3/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You finish the lane of PC1 and PC2 on `swarm/core-build`: 661 of 770 pieces are playable. `PC2-handoff.md` says what stands; `PC1-packet.md` holds goal, reading list and rules, all still valid. **The goal is the user's own words: "part of the build process should be getting it into the robot."** At the end the core on the robot is the one the player built.

**1. First merge main** (`effa1927b` or later; batches 53 and 54: front thigh plate, eye, range finder). `workshop-layout.json` has hand-kept `restraints`: compare both sides, keep main's. Two fixes you carry are in main already in another form (rib hoist test in three cases, bracket washers): main's version wins. Regenerate cards and lettering, import, `run_review.py --no-regressions --no-geometry main...HEAD`, search all files for leftover conflict markers. Commit. Then add places for pictures of the running game to `look_places.json` (door on the bench, door hung, heart on the bench, the three stops, the first glow from the front, later the closed core and the core in the robot), and commit that by itself, so that the coordinator can order pictures early.

**2. Slice 5:** shell pages 27 to 36: near panel, lid, clamp press, pads. The locked door stays reopenable only if the design says so; otherwise it stays locked.

**3. Slice 6, into the robot** (`C-I3-handoff.md` "Missing before the prepared core and its stand can go", `design/game/rig-redesign/core.md`, `for-the-game.md`): the crane takes the finished core off the rig, carries it by the known trip to the chest, it docks by today's docking steps, and it stays on the robot with its real models, its glow included. Then the prepared core, its stand, its trip and its supplied milestone go, and what waited for them (backpack gate, stage starts, saves, tests, checklist) asks for the built core and its door lever. Later stages start with the built core filled in. The core docks into the blocky chest: that chest stays until its own build is complete.

**4. Then, with room left,** PC2's points: hand movements that are only a click where the design gives them one of their own (ring nut, taps, presses).

Commit each slice playable and tested by itself. Prove slice 6 in one go with real input: from the last pad to the core docked in the robot, with save and load in the crane trip. Compare the core's mounted size and place with the prepared one: what touched or passed it before (backpack, chest, walkways) must still clear. Look at GitHub's runs of `swarm/core-build` before you finish and mend what is red. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. The weekly reserve is 20% (user, 30 December 2026).

## Your files

files under `game/workshop/`, `design/torso/core/` (only corrections found while building), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions), `.github/workflows/` (only from the merge), what the merge of main brings, and `design/game/handoff/swarm/PC3-handoff.md`.

## At the end

Write `design/game/handoff/swarm/PC3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
