# AL6: the arm's lines through the elbow, first power, and the forearm's shells

You are AL6, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AL6/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue AL1 to AL5's lane. This worktree is now on `swarm/arm-lines`, one step beyond `swarm/arm-elbow2` (`6dd8e1e59`), which RVJ1 reviews at the same time; don't touch that branch. `AL5-handoff.md` says what stands; `AL1-packet.md` holds the reading list. **A second lane, AL7 on `swarm/arm-tray`, builds the valve tray and the oil cooler (rows 211 to 272) at the same time**: don't build those, and put your new code into files of your own.

First, one small commit: "Crimp" joins the checker's list of verbs (it is what the hand does).

Your rows are 174 to 210 of `whole.csv`, as two stages, each playable, tested, committed in slices:
1. "Elbow lines" (`arm_lines`), rows 174 to 199: take-up tracks, travelling pins, springs, shoes, hose tails, the bridge and comb, cuffs, the three lines drawn round the drums, the swage; the rams' oil loops; then **the first power**: isolators, the mast's oil charges the rams, the supports retract, and the elbow swings through 100 degrees and back by its own rams while the three lines travel. The second set piece of the arm: the player starts it, holds it, sees it from start to end.
2. "Forearm shells" (`arm_shells`), rows 200 to 210: saddle, ties, front rails, shield, cheeks, gauntlet clamp. The arm gets its armour here: compare with the accepted forearm (`AM28-handoff.md` and the pictures it names) before any check.
Read `design/arms/parts/lines.md`, the shells' page and `design/game/rig-redesign/mast.md` first. Lines are drawn as bodies that follow their course; no line passes through metal at any angle of the elbow.

RVJ1's report appears as `$SWARM_SCRATCH/reports/RVJ1-handoff.md`: fix what blocks in one commit of its own that touches nothing of your new stages and write its hash into `$SWARM_SCRATCH/AL6/joint-fix-commit.txt`.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/arms/` (only corrections found while building), `models/arms/` (only bench tools the design names), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/AL6-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AL6-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
