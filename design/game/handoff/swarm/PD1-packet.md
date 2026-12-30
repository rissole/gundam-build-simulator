# PD1: the pilot's pedals, built on the workbench

You are PD1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/PD1/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit, nobody worked on this before you.) This is game integration, in Godot 4.7.2 GDScript: playable steps with real input. The robot's cockpit gets its two foot pedals: 69 single pieces, 28 numbers, 15 pages on the workbench, everything light enough for the hands. Designed, and all models finished; the data lies ready in `game/workshop/assets/chest/rest/chest-rest.json` (pages `pedals`). You make them playable, page by page, as a stage of its own: **"Pilot's pedals"**, id `cockpit_pedals`, group chest.

**Read first, in this order:** `AGENTS.md` ("Player-facing text", "Routine verification") and `.claude/agents/swarm-integration-lead.md` (the rules for steps; what it says about agents and pushing doesn't apply to you) although the rules below say to skip skills; `design/torso/chest/parts/pedals.md` with its two pictures; `design/game/build-detail.md`; `design/game/review-process.md` (cue check); `design/game/handoff/swarm/CM1-handoff.md` ("Put a kind on a shelf and in a step") and `CP6-handoff.md` (slice 1: mounts on the workbench: `tools/chest_mounts.py`, `scripts/mount_latch.gd`, tests `mount_*`). Your branch starts from the pilot's seat's first slice (`swarm/SE1` `b3f47119`): look at how that lead stocked the seat, added its stage and pages, and do it the same way. That lead goes on at the same time in the seat's own files: keep your recipe, script and tests in files of your own (`tools/chest_pedals.py`, `scripts/pedal_bench.gd`), touch shared files only where a list needs your entry, and never change a seat file.

**Where it stands in the game:** needs nothing of the chest; can be picked in the stage list and starts with everything before it supplied. In the open game its chapter comes after the seat's and never blocks or hides another chapter. Pages 16 to 19 (into the cockpit) aren't built: the finished pedals stay on the bench.

**The player's experience decides.** For every page answer before you write it: what does the player fetch and which drawer glows; where does it go and does that place glow, from where they really stand; what do the hands do, and is that different from the page before; what shows that it worked. Rules that have cost time before:
- every step's part, place and control glows, held mid-motion, after Z and after loading; proved by running it, by reading the glow itself and not a list;
- no text for what light, shape or motion already says; the goal sentence has a verb and names the part; refusals two to four words from `design/game/error-words.md` (the long sentences in the design's table are older than that rule);
- no fixtures: the normal workbench with its stands. All places of a page visible and aimable from in front of the bench; turn the piece in its stand where needed;
- identical parts are interchangeable, dampers and pedals too; the sector the player presses on makes a pedal left or right;
- the player may start with dampers, floor plate or pedals; what waits has a visible place on the bench;
- no sound: the first puff is shown (a breath of dust or air, the speed of the piston), never described;
- new stock goes to the bays the plan gives it (`design/game/workshop-upper-body/homes.csv`, read by `tools/chest_storage.py`). It must not make an old part harder to take: `shelf_aim_test`'s ceiling stays. No layout limit goes up.

**The three moments that carry this build,** make them good: **first puff** (push the piston, turn the yellow screw, push again: now it is slower); **the pedal springs up** when its damper goes in; **first stomp**: the player presses each pedal down to the rubber with a real push of the mouse, lets go, and it comes slowly back.

Real-input tests under 60 seconds each through every page, classified in `test_inventory.py`; the cue walk with its table; save, load and Z half way; look places in `look_places.json` (the start, first puff, first stomp, finished pedals). Regenerate generated files with their tools, never by hand. Commit after data and stock, after the dampers (pages 1 to 5), after the plate and pedals (6 to 12), after the rest (13 to 15).

Run cases by name only (`run_regressions.py --only ...`), one Godot at a time, headless. The coordinator pushes, has the full run and the pictures made on GitHub, and gets you a reviewer. List every new player text in `design/game/robot-workshop-playtest-checklist.md` with the entry for the user: **Load / Go to / Judge**, as `AGENTS.md` says.

## Your files

`game/workshop/` (not the seat's own files), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and your handoff.

## At the end

Write `design/game/handoff/swarm/PD1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
