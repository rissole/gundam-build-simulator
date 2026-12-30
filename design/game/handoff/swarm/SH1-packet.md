# SH1: shoulder motor and joint: onto the seat's branch, ready for main

You are SH1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/SH1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) `swarm/shoulders` starts at `71589ed14`: the stages "Shoulder motor" (`chest_hub_motor`) and "Shoulder joint" (`chest_turn`), reviewed (RVS1) and repaired (CS2, CS3). **Your task: ready for main, nothing new.** Handoff: `$SWARM_SCRATCH/reports/CS3-handoff.md`, `CS2-handoff.md`. The shoulder cup is built elsewhere and stays out.

1. First commit main's copies of `.claude` and `.codex` if they differ (`git checkout origin/main -- .claude .codex`). Then `git merge bfa2f4578` (`swarm/SE1`: main's batch 60 plus the pilot's seat and pedals, which go into main next). About 38 files conflict, mostly generated ones: both sides' stages, chapters, tests, prompts, look places and checklist sections stay; main wins where both changed one shared mechanism; generated files (`chest-build.json`, `chest-parts.json`, the rest and stock meshes, layout, catalogue, lettering, part pictures) are made again by their tools, never by hand (`GODOT_BIN` set, two headless imports). Clutter limits stay. When `$SWARM_SCRATCH/SE7/ready.txt` names a commit, merge that too.
2. **Stage order:** … Covers and posts → Pilot's seat → Pilot's pedals → Shoulder motor → Shoulder joint → Power core shell, unless the build itself needs another: then say why.
3. **One red on GitHub** (`$SWARM_SCRATCH/shoulder-review.log`): the geometry review of `chest_hub_motor`, "Twelve coils: Contact ring (CH-485) refused from every stand, 'Sweep the copper coils round'". The review doesn't do the hand's step that comes before the ring. Give the operation to the review the way other stages with a hand step on a page do it; the refusal stays. Then the same review locally for both stages' pages.
4. Any case over 110 s on GitHub is split (GitHub is about 1.5 times slower than an idle Mac).
5. Check: data and text review, contract, picker, layout, chest storage and parts, parts hall, shelf aim, runner contracts and inventory, objectives, the input cases of both stages, start and first page of seat and pedals. Serially.
Commit, write the hash into `$SWARM_SCRATCH/SH1/ready.txt`, hand off in 25 lines.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/` (merge only), `models/` (merge only), `.github/`, `.agents/`, `.claude/`, `.codex/` (merge only), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/SH1-handoff.md`.

## At the end

Write `design/game/handoff/swarm/SH1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
