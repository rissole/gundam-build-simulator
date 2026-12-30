# PC1: the power core from single pieces, all the way into the robot

You are PC1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/PC1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) The user's rule of 30 December 2026: **getting a section into the robot is part of its build.** The power core is the nearest section: all 770 pieces have models and data, but only 146 are playable (shell pages 1 to 3; coils, leads, cap). The goal of this lane is that the player builds the whole core and that this core, not the prepared one, is the core on the robot. The blocky chest stays until the chest's own build is complete: the core docks into it as today.

**Read first:** `C-I1-handoff.md` (table "Pages to build next": the order), `C-I2-handoff.md`, `C-I3-handoff.md` ("Missing before the prepared core and its stand can go"); `design/torso/core/direction.md`, `for-the-game.md`, `shell.md`, `door.md`, `heart.md`; `design/game/rig-redesign/core.md` and `language.md`; `AGENTS.md` (player text, real targets glow); `design/game/review-process.md`. In the game: `author_core_parts.py`, `author_core_build.py`, `core_parts.gd`, `core_saddles.gd`, `core_clamps.gd`, `core_guide.gd` and the newest bench stages as a pattern (ribs, engine benches).

**Work in this order. Each slice is playable by itself, tested and committed before the next begins:**
1. The shell on the rig up to the rear ring and front contact (shell pages 4 to 25).
2. The coils' existing stage follows on from that by the real order: the coils drop into this shell, leads and cap plug in, then the nose cover.
3. The door on the bench and hung on the ring (door 1 to 22), with the Heavy door and Door lever controls.
4. The heart on the bench and pushed in (heart 1 to 18), with the Lean control; door shut, lever thrown.
5. Near panel, lid, pads, clamps (shell 27 to 36).
6. **Into the robot:** the crane takes the core that was built, it docks in the chest, and it stays on the robot with its real models. Then the prepared core, its stand, its trip and its supplied milestone go; stages and starts that need a core get the built one filled in.

Stop at a clean slice when quota or time runs out; a finished slice 1 is worth more than six begun. In the handoff say which slice is done, what the player sees at the end of it, and the exact next page.

**Rules:** the design's pages, seats and order win; where the data shows a page can't be done as designed, C-I1 already names some, solve it and record it. Every step's part, place and control glows and is reachable, proved by real input from the real predecessor's end, with save and load inside hand movements. Neighbouring pages differ in what the hands do. Text by AGENTS.md: names from the parts list, short refusals. No sound, no speed measurements, no window: headless only. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case. Accepted machines aren't redesigned or moved; if new drawers or a stand need floor, join them to existing storage. `GODOT_BIN` must be set for the generators. One Godot at a time; run the cases you touch by name, the full run is GitHub's.

Other lanes own the chest (`swarm/CP6`), the boosters (`swarm/BPI5d`), seat (`swarm/SE1`) and head (`swarm/head-range`): keep changes in shared scripts small and general.

## Your files

files under `game/workshop/`, `design/torso/core/` (only corrections found while building), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/PC1-handoff.md`.

## At the end

Write `design/game/handoff/swarm/PC1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
