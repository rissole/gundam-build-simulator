# AL12: the joined arm, ready for main

You are AL12, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AL12/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue AL10's lane in the same worktree and branch (`swarm/arm-joined`). The coordinator merged main's batch 60 in and pushed it as `c4252a0a4`; its full run on GitHub is 52694330172, the long build test 52694329905. You may read results (`gh run view ID -R rissole/gundam-build-simulator --json status,jobs`, logs with `gh api repos/rissole/gundam-build-simulator/actions/jobs/JOB/logs`), never push or start a run.

**Only finishing work, no new stage.** Read `AL10-handoff.md` ("Resume in order"), `$SWARM_SCRATCH/reports/RVL1-`, `RVJ1-`, `RVJ2-` and `RVW1-handoff.md` with the coordinator's decisions.
1. **The two arms' delivery** (`arm_delivery_test`, four checks: `rig_error` no longer refuses to detach at cup seating and after pins, before brakes and load transfer): find which of the shared changes did it (a suspect is anything that touches `rig_error`, holds or supports by a general rule) and repair the cause; the player must not be able to let go of an arm that nothing holds. Then `arm_preflight_test` ("Dock the foot"): does main show it as well? If main is green, it's ours.
2. Everything the GitHub run shows red, by cause.
3. **The shared lift's sweep:** every load that hangs at the mast in every stage from "Arm bone" to "Wrist power", 100 poses, with load, sling, fall, block and beam against the parts already fitted **on the joined arm** (heel, shoes, lines, shells), the mast, the room and the player, as one test split over cases under 110 s each on GitHub (the Mac is loaded; GitHub is about 1.5 times slower than an idle Mac).
4. Real input on the joined arm for what earlier lanes couldn't prove: cart, straps, pins, splice, driver access in tray, cooler, wrist, ball, rams; blocked motion both ways; the oil stance side on; aisle cue before Slide.
5. "Wrist power" once through as a first-time player, every glow, reach and cold hand restore.
**Answers:** the split form comes off after the lip is seated (a hand movement of its own, or with the lip's last stroke): a tool never stays on the robot's arm. The spent V bench: it goes out of sight as the floor's other machines do between stages, never in the player's way.
Commit in slices. After 1 and 2 write that commit's hash into `$SWARM_SCRATCH/AL12/ready.txt`, again after each later slice: the coordinator pushes from it.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/arms/`, `design/game/rig-redesign/` (only corrections found while building), `models/arms/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/AL12-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AL12-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
