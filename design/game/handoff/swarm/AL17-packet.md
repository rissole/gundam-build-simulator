# AL17: the hand: the review's blockers and the arm's shading

You are AL17, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AL17/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue AL15 in the same worktree and branch (`swarm/arm-hand`, `288b51b76`, which already holds the whole arm, the pilot's seat and the thrust frame). No new stage. Read `$SWARM_SCRATCH/reports/RVK1-handoff.md` with the coordinator's decisions at its end (pictures and logs in `$SWARM_SCRATCH/RVK1/`).
1. **RVK1's blockers 1 to 4**, in that order, each a commit of its own. Prove each with the check that found it, on the full meshes and with the fingers already mounted, both directions of travel and the empty returns.
2. **The three smaller things named under "Fix now"**, as rules and not row by row.
3. **The arm's shading, one cause for all parts.** The arm's stages store points and triangles only (`assets/arms/*.json`), and `rounded()`/`neighbours()` in `shoulder_motor.gd` (used by `arm_elbow.gd` and `arm_ring.gd` too) average every face direction within 25 degrees at a point with equal weight. A narrow bevel tilts a large flat panel: light smears in diagonals (`$SWARM_SCRATCH/HANDlook/arm-grip-back.png`, AR-638). Measured on faces over 40 cm2 that lean more than 6 degrees: 7 parts in `thumb-and-first-grip.json`, 3 in `forearm-shells.json`, 2 in `elbow-rams.json`, one each in cooler, wrist, palm and both finger files. The JSON keeps the finished model's split points: two corners that share an index were smooth in the model, two indices at one place are an edge. Averaging by index and weighted by area clears the hand and the shells, but leaves large round parts in `elbow-joint.json` and `wrist.json` worse than today. Find the rule that does both (flat panels flat, round parts round); carrying the models' own normals through the author tools is allowed if the files don't grow by more than a tenth. Give the numbers before and after for every file, and a comparison picture of AR-638, one forearm shell, one barrel and one wrist part. Nothing but the shading may change.
4. Serially: all hand and arm cases the changes touch, arm_forearm_look_test, contract, picker, layout, smoke, hangar shell, targeting and prompt cases, data and text review. Clutter limits stay.
Write the hash into `$SWARM_SCRATCH/AL17/ready.txt` after 1 and 2, and again after 3. Hand off in 25 lines. Don't push.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/arms/`, `design/game/` (what belongs to the hand), `models/arms/`, `models/rigs/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/AL17-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AL17-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
