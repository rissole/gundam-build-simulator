# SE5: the seat and pedals up to today's main, ready to merge

You are SE5, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/SE5/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) The cockpit's seat and pedals on `swarm/SE1` (`7da0c7009`) are finished, reviewed and were green on merge 53. Main is now `eab02bd20` (merge 58): power core finished, shoulder beam, arm at the mast, robot finger, boosters. **Your one task: merge main into this branch, once, and prove it.** No new features.

Read `SE4-handoff.md`. Then `git merge eab02bd20`: about 37 files conflict. How:
- Both sides' stages, chapters, tests, prompts, look places and checklist sections stay. Main wins wherever both changed the same shared mechanism (crane, `ring_catch.gd`, cue and manual walks, `tests.yml` with 12 parts, inventory, names); then carry over what the seat needs into main's form instead of keeping a second mechanism.
- Generated files are never merged by hand: take main's, then run their authoring tools (`author_chest_build.py`, `author_core_build.py`, `author_workshop_blockout.py`, import, `render_part_images.py`, `author_lettering.py`, import; `GODOT_BIN` set). `restraints` in `workshop-layout.json` are kept by hand: compare both sides.
- Stock homes: where main has since used a seat drawer's or shelf's place, the seat's stock moves by the organiser's rules; the clutter limits stay (60 islands plus the chest lift's 2, no exceptions, `shelf_aim` ceiling 24).
- The chest lane (`swarm/CP6`) will soon bring the chest's top frame through the same files: change nothing there that the seat doesn't need.
Then prove by real input: every seat and pedal stage from load to end; one neighbour each of core, chest beam, booster and arm; layout, parts, inventory, contract, picker, objectives and review rules. No whole suite: GitHub does that. Any case of the seat that takes over 110 s is split, never given more time.
Order of the chapters: seat and pedals where SE4 put them, before "Chest delivery" and after what they build on.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/` (merge only), `models/`, `.github/`, `.agents/` (merge only), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/SE5-handoff.md`.

## At the end

Write `design/game/handoff/swarm/SE5-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
