# HP3: the robot's range finder, playable on the workbench

You are HP3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HP3/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) This is game integration in Godot 4.7.2 GDScript: playable steps with real input. The first sub-assembly of the robot's new head, one camera eye, is playable as the stage "Robot's eye" (`head_eye`) on your branch, reviewed and corrected. You make the second one: the **range finder on its folding mast, 85 pieces, 11 pages, 5 kg, everything on the normal workbench**, as a stage of its own after the eye: **"Range finder"**, id `head_range`, group head. What makes it worth building: springs you push down that come back; a catch that clicks upright and lying down until you pull the yellow knob; glasses dropped into two tubes; one yellow screw that walks a red spot into a ring; a glass wedge spun with the finger; and at the end the mast swings up, clicks, and the prism turns.

**Read first, in this order:** `AGENTS.md` ("Player-facing text", "Routine verification") and `.claude/agents/swarm-integration-lead.md` (the rules for steps; what it says about agents and pushing doesn't apply to you), although the rules above say to skip skills; `design/head/parts/range.md`, its pictures `range-apart.jpg` and `range-together.jpg`, `range.csv` and pages 59 to 69 of `build.csv`; the eye's lane from beginning to end: `HP1-handoff.md`, `RVH1-handoff.md` (in `$SWARM_SCRATCH/reports/`: every fault found there is one you must not make again), `HP2-packet.md`, `HP2-handoff.md`, `scripts/eye_drive.gd` and the eye's tests, data and author tool. **Extend what is there, no second way for anything:** drag along an axis, turn round an axis, arrows on the thing itself, catch, carry to the shelf in aisle six, look places. What the eye does for itself alone and you need as well becomes shared.

**Step 0, the data.** The head's models are finished: `swarm/HD1` `cb0b2a168` (read `HD10-handoff.md` there). Take its `models/head/` and `design/head/` by path and run the head's author tool again: 37 changed model files. The eye must still pass its own tests and look right afterwards; if a size rule is now broken by the model, say so, no limits up.

**Questions the design leaves to you, decide by what the player sees and feels:**
- **The catch** has to be tried by the player: up, click, pull the knob, down, click. The mast sinks when let go half way. Direction shown before the hand moves; clear of the player's face at every bench turn.
- **Aiming** (page 7): the red spot and its ring must be seen from where the player stands at the yellow screw. The design has a card on the bench; no sign, no text; the small lamp goes from amber to green.
- **The look through the red filter** and the glint of the turning wedge: real light and material, nothing pasted over the picture.
- **Small screws** are 5 to 7 pixels wide on the screen in the eye's build. Bring the work closer to the player by the means small builds have.
- Sub-assemblies `mast`, `sender` and `receiver` are free in order: let the player start with any of them if the game's manual can do that already; otherwise one order.

**Never:** no player undo, no Z key; no fixtures, no jargon; a finished build doesn't block a bench; no layout limit up, no new island; other stages neither slower nor bigger; nothing about how the head gets onto the robot.

**Slices, each playable and committed before the next:** (1) data, stock, part pictures, cards, stage in the list, chapter with its 11 pages; (2) pages 1 to 4, foot, hinge, catch, mast; (3) pages 5 to 8, sender, receiver, aiming, prism; (4) pages 9 to 11, housing, window, first swing, and the way to its shelf.

For each slice: real-input tests under 60 seconds each through every page, from the real end of the eye's stage, classified in `test_inventory.py`; the cue walk with its table, the last one ending at 9999; save and load half way; look places in `look_places.json` (the stage's start, each special movement, the spot in its ring, the finished range finder upright and lying). Run cases by name only, one Godot at a time, headless. The coordinator pushes, has the full run and the pictures made on GitHub, and gets you a reviewer. List every new player text in `design/game/robot-workshop-playtest-checklist.md` with the entries for the user: **Load / Go to / Judge**, as `AGENTS.md` says.

## Your files

`game/workshop/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions), `models/head/` and `design/head/` (only taken by path from `swarm/HD1`) and `design/game/handoff/swarm/HP3-handoff.md`.

## At the end

Write `design/game/handoff/swarm/HP3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
