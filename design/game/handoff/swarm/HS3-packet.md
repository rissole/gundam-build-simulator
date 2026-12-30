# HS3: the head's frame, ready for main; then the head's arms

You are HS3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HS3/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue HS2's lane in the same worktree and branch (`swarm/head-stand`). Read `HS2-handoff.md`, `HS2-packet.md` (reading list), `design/game/workshop-upper-body/head-stand-floor.md`.

**First part: ready for main. This goes before anything new.**
1. Merge main `3b924f2aa` (batch 60: power core, arm, booster frame, shoulder beam, the chest's top frame and covers). About ten files conflict. Both sides' stages, chapters, tests, prompts, look places and checklist sections stay; main wins where both changed one shared mechanism; generated files are made again by their tools (`GODOT_BIN` set), never merged by hand.
2. **The narrow gap beside the chest lift.** Answer to your question: the chest lift stays, the limits stay. The head stand isn't in main yet, so **it** moves: by the least distance that keeps the walk round it and the lift's work room and brings the survey to 10 narrow gaps or fewer, at the start and with the frame standing on it (try x −0.10 to −0.35 and z −0.10 to −0.35 first; the player's start moves along only as far as `head-stand-floor.md` already says). Repeat the walks, the 15 standing views and the survey for every state of the stand.
3. Any case over about 110 s is split (GitHub is about 1.5 times slower than an idle Mac).
4. Commit, and write that commit's full hash into `$SWARM_SCRATCH/HS3/ready.txt` **as soon as the first part is done**: the coordinator pushes it and starts its review while you go on. "Head arms" with its three pages may stand in main only if it reads as a finished stage; else leave it out of the picker until it does, and say which you chose.

**Second part: "Head arms"** on from build.csv page 42 to 58, by HS2's "Next in order". The review's report appears as `$SWARM_SCRATCH/reports/RVH3-handoff.md`: fix what blocks in commits of their own, hashes into `$SWARM_SCRATCH/HS3/fix-commit.txt`.
**Loads:** the rules of `RVJ1-`, `RVJ2-` and `RVL1-handoff.md` in the reports folder, with the coordinator's decisions. Every kind of direct operation also from a cold start (a fresh process on a save half way through it).

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/` (merge; corrections of your own only in `design/head/parts/` and `design/game/workshop-upper-body/head-stand-floor.md`), `models/` (merge; your own only `models/rigs/head-bench/`), `.github/`, `.agents/` (merge only), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/HS3-handoff.md`.

## At the end

Write `design/game/handoff/swarm/HS3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
