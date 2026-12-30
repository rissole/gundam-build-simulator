# J61: join: the pilot's seat and the booster's thrust frame, ready for main

You are J61, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/J61/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) `swarm/J61` starts at `a4e24d24b` (`swarm/SE1`: main plus the pilot's seat and pedals, reviewed, all cues repaired). **Your one task, fast:** `git merge a8b59454b` (`swarm/BPI5f`: "Booster thrust frame" steps 4 and 5, "Booster cross beams", "Booster base plate", reviewed and repaired). About a dozen files conflict.
- Both sides' stages, chapters, tests, prompts, look places and checklist sections stay. Main's order of stages with both sides' new ones in their places. `crane_ride.gd`'s new "way up" is the thrust frame's; belt and stroke rules in the cue scripts are the seat's.
- Generated files (layout, lettering, catalogue, part pictures) are made again by their tools, never by hand (`GODOT_BIN` set, two headless imports). Compare both sides' `restraints`. Clutter limits stay: if both together go over, move the newest equipment by the least distance and say so.
- `tests/case_seconds.json`: keep every case of both sides.
Check, serially: data and text review (`run_review.py --no-regressions --no-geometry`), contract, picker, layout, chest and booster storage, core parts, parts hall, both shelf aim cases, runner contracts and inventory, objectives, manual walk cases that conflicted, the first page of seat, pedals, cross beams and base plate, `crane_teleport_input_test`, `chest_frame_crane_input_test`. Nothing else: GitHub runs the full routine.
Commit, write the hash into `$SWARM_SCRATCH/J61/ready.txt`, hand off in 15 lines. No new features, no pictures.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/` (merge only), `models/` (merge only), `.github/`, `.agents/` (merge only), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/J61-handoff.md`.

## At the end

Write `design/game/handoff/swarm/J61-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
