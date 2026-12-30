# HP1: the robot's eye, playable on the workbench

You are HP1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HP1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) This is game integration in Godot 4.7.2 GDScript: playable steps with real input. The robot's new head (head A) is designed and modelled, 113 pages and 1,281 pieces, and none of it can be played yet. You make its best sub-assembly playable first: **one camera eye, 139 pieces, 16 pages, everything light enough for the hands**, as a stage of its own: **"Robot's eye"**, id `head_eye`, group head. Glasses dropped into a tube, eight iris leaves laid in a fan and closed by turning a ring, a wheel that walks the glasses, an amber ring of lamps, and at the end the eye runs: ring lit, hole closes and opens, it turns to the player. That ending is the reward: make it good.

Your branch holds today's main (`1b9c56ef`), HG1's game data for the head (`HG1-handoff.md`) and the joined head's design and models from `swarm/HD1` `2a43a16f`.

**Read first, in this order:** `AGENTS.md` ("Player-facing text", "Routine verification") and `.claude/agents/swarm-integration-lead.md` (the rules for steps; what it says about agents and pushing doesn't apply to you), although the rules above say to skip skills; `design/head/parts/camera.md`, its pictures `camera-apart.jpg` and `camera-together.jpg`, `camera.csv` and pages 23 to 38 of `build.csv`; `design/game/review-process.md` (cue check); the cockpit mounts as the nearest pattern in main: `tools/chest_mounts.py`, `scripts/mount_latch.gd`, tests `mount_*`; the winding of nuts `nut_wind.gd` and the mallet in `chamber_build.gd`.

**Step 0, the data:** run HG1's author tool again with the joined models. `--complete` should pass now except for pieces that really have no model; for the camera none may be missing. All its byte checks and web exclusion stay as HG1 left them.

**The player's experience decides, not the count of pages.** For every page answer before you write it: what does the player fetch and which drawer glows; where does it go and does that place glow, from where they really stand; what do the hands do, and is that different from the page before; what shows that it worked. Reviews keep finding the same faults, so build against them:
- a light on a control that refuses: the light belongs on what clears the refusal, held mid-motion and after loading too;
- full hands that aren't refused: what needs both hands says "Hands full", asked in one place;
- a movement whose direction isn't visible before the hand starts: teal chevrons on the thing itself (`arrows` in `mount_latch.gd`), curved where something turns;
- something that passes through the player or through the bench;
- long lists in the panel: identical rows become one with a count ("Lay the leaves 0/8").

More rules that have cost time before:
- no text for what light, shape or motion already says; a goal has a verb and names the part; refusals two to four words from `design/game/error-words.md`; no jargon ("saddle", "yoke" only if the drawer says it and the picture shows it);
- no fixtures: normal workbench and its stands, all places visible and aimable from in front of the bench; pieces are 2 to 14 cm, so check that small screws and leaves can really be seen and aimed at, and bring the work nearer to the eye in its stand if they can't, by the means other small builds use;
- the player turns the piece only with R held. **No Z, no undo.**
- controls: reuse the game's own. The iris ring turned with a finger, the focus wheel spun, the worm that creeps, the lock pin that snaps back are what makes this build: each its own movement, no buttons in their place;
- **a finished build must not block a bench.** Later stages supply the finished eye somewhere that isn't a workbench or a stand: a bay in the head's aisle. The last page's row puts it there, or it goes there by the way the game already has for finished things;
- identical parts are interchangeable; left and right have their own numbers;
- new stock (78 numbers) goes on shelves of the parts hall where the head's parts belong, together, with drawers labelled by the tools; it must not make an old part harder to take: `shelf_aim_test`'s ceiling stays. No layout limit goes up, no new island on the hall's floor;
- models load only for their stage (HG1's on-demand way): the other stages must not get slower or bigger.

The stage needs nothing of the robot: it can be picked in the list and starts with everything before it supplied. In the open game its chapter comes after the last one there is and never blocks or hides another. The second eye, frame, signal box and stand are later packets; how the head gets onto the robot is **parked by the user: no work on it**.

**Slices, each playable and committed before the next:**
1. Data, stock, part pictures, cards, stage in the list, chapter with its 16 pages.
2. Pages 1 to 7: foot with its lock pin, turning table, worm, saddle, lens tube, leaves, slot ring.
3. Pages 8 to 13: iris motor, barrel, picture board, rods, focus, housing.
4. Pages 14 to 16: ring of lamps, signal board, cap, and the first look. Eye glow as in the approved picture `design/head/images/sheet-a.jpg`: warm, with a white-hot core and a soft halo (HG1 found `K.CoreHot` drawn as dull as `K.CoreGlow`).

For each slice: real-input tests under 60 seconds each through every page, classified in `test_inventory.py`; the cue walk with its table; save and load half way; look places in `look_places.json` (the stage's start, each special movement, the finished eye from in front, the running eye). Run cases by name only, one Godot at a time, headless. The coordinator pushes, has the full run and the pictures made on GitHub, and gets you a reviewer. List every new player text in `design/game/robot-workshop-playtest-checklist.md` with the entries for the user: **Load / Go to / Judge**, as `AGENTS.md` says.

## Your files

`game/workshop/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and your handoff. Head design and models are read only: another lead (HD10) is finishing them on `swarm/HD1`; a fault you find goes into your handoff.

## At the end

Write `design/game/handoff/swarm/HP1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
