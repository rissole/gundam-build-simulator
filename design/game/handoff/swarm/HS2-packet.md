# HS2: the head's frame and signal box: finish, prove, and a real hoist

You are HS2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HS2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You finish HS1's lane on `swarm/head-stand`. Read `HS1-packet.md` (task and reading list), `HS1-handoff.md`, then the code. I looked at the pictures (`$SWARM_SCRATCH/HS1/frame.jpg`, `signals.jpg`, `stand.jpg`): frame, braces, box, boards, fan and stand are right, keep them.

In this order, each a commit:
1. **Finish pages 18 to 22** (box on the shelf, head cable, neck socket, clips, keepers). `head_cable_input_test` and `head_keepers_input_test` are refused with "Can't see from here": the player's real floor positions decide; if a grip or seat can't be seen from any, give the page a reachable one, by the design. Don't pose the test's player where no player can stand.
2. **Loads:** the ram review in the arm's lane found loads through metal and the player, and slings let go too early (`$SWARM_SCRATCH/reports/RVJ1-handoff.md`, blockers 1 to 3 with my decisions). Check every lift of the hub, the inverted baseplate, both gates by the same rules: hung from a real hook by its centre until the pins hold it, clear of bench, stand, posts and player over the whole way with full meshes, solid at rest and in motion, saved half way.
3. **The bench with its travelling hoist is drawn as plain boxes in code** (`head_hoist.gd`, "HeadBench"). It is a machine of the hall: model it in Blender in the look of the others (`models/rig-kit/`, `models/rigs/`, the floor hoist and the arm mast in the game are the nearest; blue-grey steel, ochre moving parts, real sections, feet, end stops, trolley with wheels, hook block, spreader with shackles, hand wheel or pendant as its control is). Same dimensions, reach and route as now unless step 2 needs otherwise. Source, script and picture under `models/rigs/head-bench/`, export to the game like the others. Compare your render with the floor hoist's.
4. **Prove both stages** by real input from their start, all nine input cases and five cue walks with the current saves, look places standing, eye bench test. Local GitHub parts are dealt by time, 180 s a case at four at once: anything over 100 s here is split.
5. **Clash to avoid:** the chest's neck work (another lane) stands its trestles at x −4.8 to −3.8, z 18.9 to 20.6; nothing of yours goes there, nothing of theirs into your stand's working room.

When both stages are proven, go on with `build.csv` pages 39 to 58 (hinge and catches, arms, top and brow arms) as "Head arms" (`head_arms`), if your context allows; otherwise stop there. Pages 23 to 38 (the first camera) are the stage "Robot's eye" and stand.

**Rules that have cost time before:** the design's pages, seats and order win; a gap is solved and recorded. Every step's part, place and control glows and can be reached, proved by real input, with save and load inside hand movements. **Vary what the hands do** (the user's rule): no row of eight identical clicks where one gesture can stand for the run. Text by `AGENTS.md`: names from the parts list, short refusals, a drag's word is a verb. No two visible pieces of stock or tray share a solid. A load on a hoist or jib travels by its centre, never through rig, floor or player. Accepted machines aren't redesigned or moved. No limit up (islands 65, 68 with inserts, 10 narrow gaps, shelf aim 24, 180 s a case): split a case, or give it a prepared save (`tests/kit/stage_recipes.gd`). `GODOT_BIN` must be set for the generators. Other lanes run Godot at the same time: don't wait for them; one run at a time in this worktree is enough. No player undo, no migrations of old saves, no sound, no speed measurements, no window. Keep changes in shared scripts small and general. The weekly reserve is 20% (user, 30 December 2026).

Add five or so places to `look_places.json` for each new stage, from the player's eye, with names no other stage uses. Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/head/parts/`, `design/game/workshop-upper-body/head-stand-floor.md` (only corrections found while building), `models/rigs/head-bench/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/HS2-handoff.md`.

## At the end

Write `design/game/handoff/swarm/HS2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
