# AL13: the hand joined to the arm, and its fingers brought by the floor hoist

You are AL13, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AL13/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue AL11's lane in the same worktree and branch (`swarm/arm-hand`, `6189cee4d`). **Finishing work only, no new stage.** Read `AL11-handoff.md`, `$SWARM_SCRATCH/reports/AL11-handoff.md` (its last section has the coordinator's decisions), `AL10-handoff.md` on the other branch.

1. **Join.** `git merge c4252a0a4` (`swarm/arm-joined`: main's batch 60, elbow with lines, power and shells, tray, cooler, wrist with its fixes, "Wrist power", and the one shared lift `arm_lift.gd`). About a dozen files conflict; the wrist's six fixes meet themselves (cherry-picked there). Both sides' stages, chapters, tests, look places, checklist sections stay; order by `whole.csv`'s rows; generated files are made again by their tools (`GODOT_BIN` set). `supply_arm()` for the hand's stages then supplies the real thing: powered wrist, boot, returned hardware. AL12 is finishing that branch at the same time; when `$SWARM_SCRATCH/AL12/ready.txt` names a commit, merge that one too, at a point that suits you.
2. **The digits' way.** A finished finger weighs about 150 kg, the thumb about 140: the player takes it from Workbench 4 with the hall's **floor hoist** in one strap, drives it round the bench to the fixture (guide the walk by the arrow), lets it down there, and only then it is seated and unhooked, each an action of its own; save and reload on the way and half down. Use main's straps and hoist as they are; the clear way for hoist and driver decides where it is set down. If Workbench 4 can't be reached by the hoist's legs, the accepted single finger's end place decides: say what you found and use the nearest workbench or rack it can reach, inside the clutter limits. The stage "Robot finger" in main ends with the finger being put on its shelf: see that both stories fit (same finger, same way of lifting it).
3. Repeat what the joined arm can change: covers over the lead, bench in and out, the glove's view (`AL11/grip.jpg` is accepted: keep it), the feeds beside boot and lines.
4. Any case over 110 s on GitHub is split (GitHub is about 1.5 times slower than an idle Mac).
Play all three stages once from load to end by real input with nothing supplied and every trip walked. Then write the commit's hash into `$SWARM_SCRATCH/AL13/ready.txt`.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/` (merge; your own only in `design/arms/`, `design/game/rig-redesign/`), `models/` (merge; your own only `models/arms/`), `.github/`, `.agents/` (merge only), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/AL13-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AL13-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
