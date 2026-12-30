# HS4: the head's frame and signal box into main: only what is missing

You are HS4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HS4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue HS3 in the same worktree and branch (`swarm/head-stand`, `0df4c1533`). Read `HS3-handoff.md` and `$SWARM_SCRATCH/reports/RVH3-handoff.md` with the coordinator's decisions and the list of red cases at its end. **No new pages.** In this order:
1. **The twenty red cases** of run 52704022511, by cause (`$SWARM_SCRATCH/HS3/red/`; at least eleven are one cause: "Camera models stay closed until the drawer or manual is used"). Lists and counts that don't know the new parts are completed, never loosened. Commit.
2. **RVH3 items 2, 3 and 4** (knees first, capped rails lifted whole; the fan housing's rest and the cable's first clip; lug and seat hang on their first screw). Commits of their own.
3. **"Head arms" stays out of the picker and the manual's chapter list** until page 58 is in; its pages, stock and tests stay in the branch and run by name. Its stock and eight arms must not appear in the hall for a player who can't build them.
4. **Then merge `f72663e87`** (`swarm/arm-joined`: main 61 with the pilot's seat, the thrust frame and the whole arm; it goes into main ahead of you): about a dozen conflicts, both sides stay, generated files are made again by their tools (`GODOT_BIN` set, two headless imports). Clutter limits stay with everything standing.
5. Every case of the red list by name, the head's and eye's cases, contract, picker, layout, storage, objectives, completion, manual walk and order, shelf aim, paint, data and text review. Serially. Cases over 110 s on GitHub are split.
Write the hash into `$SWARM_SCRATCH/HS4/ready.txt` only when 1 to 5 hold; hand off in 25 lines. If your context runs short after 1 and 2, commit and hand off there.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/` (merge; your own only in `design/head/parts/` and `design/game/workshop-upper-body/head-stand-floor.md`), `models/` (merge; your own only `models/rigs/head-bench/`), `.github/`, `.agents/` (merge only), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/HS4-handoff.md`.

## At the end

Write `design/game/handoff/swarm/HS4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
