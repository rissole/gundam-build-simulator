# HP4: eye and range finder: the last faults before main

You are HP4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HP4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) Branch `swarm/head-range` holds two finished stages: "Robot's eye" (`head_eye`, 16 pages) and the range finder (`head_range`, 11 pages, HP3), with the shared `head_drive.gd`. The eye's tests are green on GitHub; a second reviewer played it: **merge after fixes**. Read `$SWARM_SCRATCH/reports/RVH2-handoff.md` whole (its point 5 is done), then `HP3-handoff.md`. Pictures of the running game of the finder arrive in `$SWARM_SCRATCH/HP3look/` while you work (sheet.jpg, and `coordinator.md` with my judgement): look before you finish. Both stages go to main together when you are done.

**Solve once in the shared code, for eye, finder and what comes after them:**
1. **Arrows** follow the camera and the turned work while the hand is still, before the first drag. Dragging the way the arrow points always advances. Prove it with the work turned by R in several poses, for every drag of both stages.
2. **What can't be done from here doesn't glow.** Lift, Focus, Turn, Wind, Close and the finder's screw, wedge, catch and mast: if the grip can't be seen or reached, the turn cue leads there first, and only then the control glows. After the test, with a part in the hand, only the way home of that part glows.
3. **The cable HD-602** runs through the housing as it turns (47% of Test, +30° gaze: HD-647, HD-648). It gets a course with room over the whole sweep and at both stops, by moving with the head where it is fastened to it. The model files stay; if the drawn shape itself is the fault, say so. Check the finder's wiring on its swing in the same way.
4. **After it was on its shelf and hangs on a stand again the eye runs as tested:** gaze, lens and light together, also after loading. Bringing it to the shelf counts only by the player putting it there: a load that rescues the carried eye to the deck, or anywhere, doesn't finish the step. The same for the finder.
5. **The eye's start:** the supplied chamber ring lies already at its floor place, so that a stand is free and the player starts with the foot of the camera, not with clearing up. (Only the supplied start; whoever comes from the booster by playing keeps the cue that clears a stand.) If the real predecessor leaves all eight stands taken, say in the handoff what a player sees in the first ten seconds.
6. **The finder:** the small catch knob hides behind its own glow; the arrows over the housing are hard to see. One solution for controls smaller than their glow, not for these parts.

Then both stages by real input in one go each, from the real predecessor's end, nothing supplied, with save and load half way in each hand movement. The red or touched cases by name, one Godot at a time; the full run is GitHub's. No limit up, no exception for a part, no player undo.

## Your files

files under `game/workshop/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/HP4-handoff.md`.

## At the end

Write `design/game/handoff/swarm/HP4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
