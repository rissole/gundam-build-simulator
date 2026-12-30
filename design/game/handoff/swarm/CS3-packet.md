# CS3: shoulder motor and joint ready for main; then the shoulder cup

You are CS3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/CS3/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue CS2's lane in the same worktree and branch (`swarm/chest-sockets`). Read `CS2-packet.md`, `CS2-handoff.md`, `$SWARM_SCRATCH/reports/RVS1-handoff.md` with the coordinator's decisions.

**First part: motor and joint ready for main. This goes before anything new.**
1. Merge `38a68246f` (`swarm/CP6`: today's main with the power core, the arm, the booster's thrust frame, and the chest's top frame, covers and posts; it becomes main when its runs are green). About 24 files conflict. Both sides' stages, chapters, tests, prompts, look places and checklist sections stay. Main's side wins where both changed one shared mechanism (`floor_hoist.gd` got straps and a part that hangs across; your sweeps, centred hook and level descent go into that form). Generated files are made again by their tools, never merged by hand (`GODOT_BIN` set). One pair of trestles, the chest lane's. Stage order: Shoulder motor and Shoulder joint come after "Covers and posts", before what follows it now.
2. Close RVS1's open cases by real input: the pauldron corner with hoist bar and base at ordinary input cadence, the operator who stops while the bar goes on, full meshes through the guided descent (at least 100 poses, both loads, also after a reload), a loaded flip, the stand on every later stage up to `complete`, sustained aim in Motor 5 and 6.
3. The cup's stock that has no steps yet: if part two isn't finished, it must not stand in the player's way: leave it out of the first part's last commit if that is simple, else say so.
4. Commit, and write that commit's full hash into `$SWARM_SCRATCH/CS3/ready.txt` **as soon as the first part is done**: the coordinator pushes it while you go on.

**Second part: "Shoulder cup" (`chest_cup`), pages 1 to 12** of `design/torso/chest/parts/sockets.md`. Your predecessor's draft for pages 1 to 4 is `$SWARM_SCRATCH/CS2/cup-draft.patch` (read "Next in order" in CS2's handoff). Commit in slices.

**Answers:** the cup's existing shell with its recesses is accepted by the coordinator: it speaks the robot's own language; don't smooth it. The stand's stowed bench may stay fixed. The right joint stays on S.
**Loads:** the rules of `RVJ1-`, `RVJ2-` and `RVL1-handoff.md` in the reports folder, with the coordinator's decisions. Every kind of direct operation also from a cold start (a fresh process on a save half way through it).

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/` (merge; corrections of your own only in `design/torso/chest/parts/` and `design/game/workshop-upper-body/`), `models/` (merge only), `.github/`, `.agents/` (merge only), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/CS3-handoff.md`.

## At the end

Write `design/game/handoff/swarm/CS3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
