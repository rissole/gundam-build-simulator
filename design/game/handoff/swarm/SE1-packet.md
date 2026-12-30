# SE1: the pilot's seat, built on the workbench

You are SE1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/SE1/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit, nobody worked on this before you.) This is game integration, in Godot 4.7.2 GDScript: playable steps with real input. The robot's cockpit gets its own seat: 171 single pieces, 66 numbers, 36 pages, everything light enough for the hands. It is designed and all its models are finished; its data lies ready in `game/workshop/assets/chest/rest/chest-rest.json` (pages `seat`). You make it playable, page by page, as a stage of its own: **"Pilot's seat"**, id `cockpit_seat`, group chest.

**Read first, in this order:** `AGENTS.md` ("Player-facing text", "Routine verification") and `.claude/agents/swarm-integration-lead.md` (the rules for steps; what it says about agents and pushing doesn't apply to you) although the rules below say to skip skills; `design/torso/chest/parts/seat.md` with its two pictures; `design/game/build-detail.md`; `design/game/review-process.md` (cue check); `design/game/handoff/swarm/CM1-handoff.md` ("Put a kind on a shelf and in a step") and `CP6-handoff.md` (slice 1: four mounts on the workbench, the nearest pattern: `tools/chest_mounts.py`, `scripts/mount_latch.gd`, tests `mount_*`). Your branch holds that slice (in review) and today's main.

**Where the seat stands in the game.** Another lead is building the chest's frame on the lift, page after page, on another branch; the seat goes into the cockpit much later. So your stage needs nothing of the chest: it can be picked in the stage list and starts with everything before it supplied, as the other stages do. In the open game its chapter comes after the last chest chapter there is, and must never block or hide another chapter. The last two pages (carry into the cockpit, floor screws) aren't built: the finished seat stays on the bench, with "Sit down" as its end.

**The player's experience decides, not the count of pages.** For every page answer before you write it: what does the player fetch and which drawer glows; where does it go and does that place glow, from where they really stand; what do the hands do, and is that different from the page before; what shows that it worked. Rules that have cost time before:
- every step's part, place and control glows, held mid-motion, after Z and after loading; proved by running it, by reading the glow itself and not a list;
- no text for what light, shape or motion already says; the goal sentence has a verb and names the part; refusals two to four words from `design/game/error-words.md`;
- no fixtures: the seat is built on the normal workbench with its stands. All places of a page visible and aimable from in front of the bench; turn the piece in its stand where the design turns it;
- controls: reuse the kit's (hold and circle, mallet, crank, push, pull, snap). The mallet and the winding of nuts exist on `swarm/BPI5` (`chamber_build.gd`, `nut_wind.gd`), not on your branch yet: take the pattern, keep yours small, and say where the two should become one;
- a sub-assembly that waits (reel, struts, slide) has a visible place to wait on the bench, never a hidden one;
- identical parts are interchangeable; left and right have their own numbers;
- new stock goes to the bays the plan gives it (`design/game/workshop-upper-body/homes.csv`, read by `tools/chest_storage.py`; the seat's numbers are planned in aisle 4 west). It must not make an old part harder to take: `shelf_aim_test`'s ceiling stays. No layout limit goes up.

**Slices, each one playable and committed before the next:**
1. Data: all 171 pieces in stock on their shelves, part pictures and lettering made by the tools, the stage in the list, chapter and 34 pages in the manual with their titles in plain words.
2. **The back:** pages `blocks`, `bar`, `lugs`, `pan`, `panbar`, `web` (straps stretched and hooked), and the belt reel: `spool` (wind the belt by hand), `ratchet`, `clock`, **the tug test** (pull slowly: it runs; jerk: it locks), `reelon`.
3. **The slide:** struts `rod`, `rings`; `rails`, `slide`, `bridge`, `lock`, `pull`, `front`, **five clicks** (lift the yellow bar, push the seat's slide from hole to hole), `guides`, `feet`.
4. **Together:** `drop`, `lap`, `pads`, `bolster`, `shoulder`, `guide`, `hblock`, `posts`, `tongues`, `buckle`, `suit`, and **"Sit down"**: the player sits in the seat they built, sees the hall from it, buckles up with four snaps, presses the button, stands up. This is the reward: make it good.

For each slice: real-input tests under 60 seconds each through every page of it, classified in `test_inventory.py`; the cue walk with its table; save, load and Z half way; look places in `look_places.json` (at least: the stage's start, each special gesture, the finished seat from in front, the view while sitting). Regenerate generated files with their tools, never by hand.

Finish a slice, commit, go on with the next. If your context runs out, stop after a finished slice: that is a success, a fresh lead goes on. Run cases by name only (`run_regressions.py --only ...`), one Godot at a time, headless. The coordinator pushes, has the full run and the pictures made on GitHub, and gets you a reviewer. List every new or changed player text in `design/game/robot-workshop-playtest-checklist.md` with the entry for the user: **Load / Go to / Judge**, as `AGENTS.md` says.

## Your files

`game/workshop/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and your handoff.

## At the end

Write `design/game/handoff/swarm/SE1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
