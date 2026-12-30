# AL2: the shoulder motors on the arm mast

You are AL2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AL2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue AL1's lane on `swarm/arm-bone`: the bone hangs in the mast. `AL1-handoff.md` says what stands; `AL1-packet.md` holds the reading list and the rules, all still valid (reserve 20%). Your rows are 20 to 62 of `whole.csv`: the cart goes back, a shoulder motor is built from single pieces on the bench (13 pages, 112 pieces), runs for the first time, and three of them are hung on the bone at 100, 180 and 260 degrees. Read `design/arms/parts/motor.md` and `motor.csv` first.

**Work in slices, each playable, tested, committed:**
1. Row 20, then the first motor's pages 1 to 7 (block, lead screw, twin gears, gear plate, stator, rotor, brake). Its moments are the design's: the screw that spins but can't slide, three gears that turn together, and the brake that stops it all.
2. Pages 8 to 13 (tube, travelling nut and rod, guide tube, switches and lead, nose, rod eye) and the first run on the bench plug: the rod runs out 0.29 m and back, and stops when the plug is pulled half way.
3. Row 34, seating at 100 degrees; then the second and third motor and rows 48 and 62.

**The second and third motor are the same 112 pieces again.** Use the game's existing answer for repeats: a finished one can be taken instead of building it, as the axle, the second chamber and the second calf engine do; look at how those offer it and do the same. A player who wants to build all three can. The three seats differ by angle: make the hanging differ in what the player does and sees as far as the design gives it, and don't add chores.

`arms_motor_core` is provisional only because two parts have square teeth by design (AR-108, AR-112): accepted by the coordinator, use the model as it is.

A review of the bone (RVB1) runs at the same time in another worktree; when its report appears as `$SWARM_SCRATCH/reports/RVB1-handoff.md`, fix its findings here first, in a commit of their own. GitHub's runs of `swarm/arm-bone`: look at them before you finish and mend what is red. Two test traps found today: `tests/kit/stage_recipes.gd` BASES entries are read by the Python runner too; and `work_stands._away` keeps an answer by the clock, a fixed `cue_walk.gd` comes with the next merge of main.

Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/arms/` (only corrections found while building), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/AL2-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AL2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
