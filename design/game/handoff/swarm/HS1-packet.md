# HS1: the robot's head on its stand: frame and signal box

You are HS1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HS1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) The user wants the head finished ("just finish the head build and model"); how it gets onto the robot is the user's own design and is **not** yours. Head A is accepted outside and modelled inside (1,281 pieces, 113 pages); eye and range finder are already playable on the bench. You build the head's frame on its stand: **pages 1 to 22 of `design/head/parts/build.csv`** (frame, signal box, shelf wiring, bridge keepers).

Read: `design/head/parts/README.md`, `frame.md`, `wiring.md`, `bridge.md`, `stand` with its pictures; `design/game/workshop-upper-body/head-stand-floor.md` (where the stand goes and what moves for it); `HP3-` and `HP5-handoff.md` (the eye's and finder's lane: `head_drive.gd`, `eye-build.json`, `author_head*` tools) and `WS7-handoff.md`; `AGENTS.md`; `design/game/review-process.md`. The models wait in `game/workshop/assets/head/rest/` with `head-rest.json`: they move into the game's stock page by page, with shelves in the head's aisle 6.

**Settle first and write down:** the stand itself (HD-901 to 907, 40 pieces, 849 kg: it is equipment and stands finished in the hall, or is it built? by the design); what lifts the heavy frame pieces there (the floor hoist reaches where?); the island count with the stand (63 now); whether the ready-made head on the floor is in its way before the arms and head stages (if so, the stand shows from the head's stage on).

Two stages, each playable, tested, committed in slices:
1. "Head frame" (`head_frame`), pages 1 to 9: hub and baseplate bolted, set on the stand by hoist and turned over, posts, feet, rails, braces with their turnbuckles, both sides set over two locating pins, shelf.
2. "Head signal box" (`head_signals`), pages 10 to 22: box, floating socket, inlet, boards, the fan with coils and rotor and **its first spin**, lid, box on the shelf, head cable drawn and clipped, keepers.
In the stage list they come before "Robot's eye"; the head on the robot stays the old one.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/head/parts/` and `design/game/workshop-upper-body/head-stand-floor.md` (only corrections found while building), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/HS1-handoff.md`.

## At the end

Write `design/game/handoff/swarm/HS1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
