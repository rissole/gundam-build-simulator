# AL10: the arm's two lanes joined, then the wrist's lines and first power

You are AL10, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AL10/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) This worktree is now on `swarm/arm-joined`, one step beyond `swarm/arm-lines` (`ba07c501e`), which RVL1 reviews at the same time; don't touch that branch, nor `swarm/arm-hand`, where AL9 builds the hand.

1. **Join.** Merge, in this order: `swarm/arm-elbow3` (`df5d4ad2d`: main's state of the finished power core with elbow and frame, the stage order with "Arm mast" first, twelve GitHub parts), then `swarm/arm-wrist` (`ca0672c90`: valve tray, oil cooler, wrist, ball, wrist rams). In `arm-elbow3` elbow and frame fixes came by cherry-pick (`3340091e2` and others), so the same change meets itself: keep one. Keep both sides' stages, chapters, tests, look places, checklist sections; stage order by `whole.csv`'s rows. Generated files are made again by their tools, never merged by hand (`GODOT_BIN` set). Then `supply_arm()` really supplies: lines, first power, returned heel, shells stand when tray, cooler and wrist begin. Recheck by real input what AL7 and AL8 said they couldn't: cart, straps, pins, splice, driver clearances against heel, shoes, shells and lines, on the way in and at the seats. What doesn't fit any more is solved in the later stage, by the design. Run every arm case by name once.
2. **"Wrist power" (`arm_wrist_power`), rows 341 to 356:** rim clips, rolling bends, oil lines cut and plugged, gates, jumper, **the first stroke** (the player drives the wrist on its own two rams in both axes, lines following), the sweep, venting, cooler supply, boot stretched on and its lip, dock screw.
3. **Look machines:** tray jaws, valve test stand, cooler cart with its ways, transfer jib, wrist fixtures were drawn as plain boxes in code. List them with size, script and stage in the handoff: a modelling run makes them real next. Don't model them yourself.

RVW1's report on the wrist appears as `$SWARM_SCRATCH/reports/RVW1-handoff.md` and is fixed by AL9 on its branch (`$SWARM_SCRATCH/AL9/wrist-fix-commit.txt`): cherry-pick those commits when they are there. RVL1's report appears as `$SWARM_SCRATCH/reports/RVL1-handoff.md`: you fix what blocks there, in commits of their own (`$SWARM_SCRATCH/AL10/lines-fix-commit.txt`).
**Loads:** the rules of `RVJ1-` and `RVJ2-handoff.md` in the same folder, with my decisions.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/` (merges; only corrections of your own in `design/arms/`), `models/`, `.github/`, `.agents/` (merges only), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/AL10-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AL10-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
