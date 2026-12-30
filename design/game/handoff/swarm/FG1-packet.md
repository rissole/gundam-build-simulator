# FG1: a robot finger, playable on the workbench

You are FG1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/FG1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) This is game integration in Godot 4.7.2 GDScript: playable steps with real input. The robot's new left arm is designed and most of it modelled (496 pages, 2,431 pieces) and none of it can be played piece by piece yet. You make its best small build playable first: **one finger, 105 pieces, pages 1 to 11 of its design**, as a stage of its own: **"Robot finger"**, id `arm_finger`, in the group of the arms. A motor hangs in by a quarter turn, a brass gear spins a worm, the worm climbs round a dark quarter wheel; three stiff boxes become a finger; you wind it closed with a crank, and it stays. That first curl is the reward in the middle, the finished finger with its rubber pads and ivory plates curling once more is the one at the end: make both good.

**Your branch** holds main as of merge 50, the head's game data and the stage "Robot's eye" (reviewed, corrected). The arm's models and design are on `swarm/arm-base` `c608db431` (read its `AM31-handoff.md`): take `models/arms/` and `design/arms/` from there by path, never rebuild or change them. The finger's saved models are `models/arms/output/arms_finger_bones.glb`, `arms_finger_ends.glb`, `arms_finger_armour.glb`; its lead and what else has no model is drawn from the design's solids by the author tool, and listed.

**Read first, in this order:** `AGENTS.md` ("Player-facing text", "Routine verification") and `.claude/agents/swarm-integration-lead.md` (the rules for steps; what it says about agents and pushing doesn't apply to you), although the rules above say to skip skills; `design/arms/parts/finger.md`, its pictures `finger-apart.jpg` and `finger-together.jpg`, `finger.csv`, `finger.py`; `HG1-handoff.md` (how a designed limb's data comes into the game: author tool, on-demand models, web exclusion, `--complete`); the eye's lane: `HP1-handoff.md`, `RVH1-handoff.md` in `$SWARM_SCRATCH/reports/` (every fault found there is one you must not make again), `HP2-packet.md`, `HP2-handoff.md`, `scripts/eye_drive.gd` with its tests; the winding of nuts `nut_wind.gd` and the mallet in `chamber_build.gd`.

**Another lead (HP3) builds the head's range finder at the same time** on the branch `swarm/head-range`, worktree `HG2`, and turns what the eye's drive does for itself into shared code. Before you write a movement look there whether it exists already; when HP3 has written its handoff, merge its branch and drop your double. Never edit its worktree.

**Step 0, the data:** the arm's author tool after the head's pattern: all pieces with number, name, seat and way in from the design, only the finger's stock put on shelves; models load only for their stage; the web build leaves out what no stage uses. Repeats are stock of one number, taken in any order.

**What to decide by what the player sees and feels:**
- **Three drives alike** (pages 1 to 4): the player builds one, then the other two go quickly: identical rows as one with a count, pieces of all three open at once, no page that is only repetition. Shorten where nothing is learnt, but never bundle or drop a part.
- **The quarter turn, the spun brass gear, the crank:** each its own movement by hand, direction shown on the thing itself before the hand moves, controls that refuse don't glow, hands full is refused, let go half way it stays (the worm holds). The curl is seven turns in the design: as many as feel good, with the finger really following the crank, and room for it beside player and bench at every turn of the work.
- **Side cheeks** come from both sides, the finger lies on its side: the turn cue leads the player round.
- **The lead** goes in at the tip and out at the foot: a pull with three clicks at the motors.
- **No fixtures:** normal workbench and stands, the nearest free one of all; nothing asks for one stand by name. The finished finger goes by hand to a deck of its own on a shelf where the arm's parts belong (`finished_rest`, as the eye does) and never blocks a bench; from there it can be taken again.
- Nearly all stock is 4 to 28 cm: still check small screws and rings for size on the screen, and use the eye's zoom guidance.
- Look: black boxes, brass gears, dark quadrants, ivory covers, rubber pads as in the pictures of `design/visual-design/arm-sheets.md`; compare your own pictures with them and say honestly what is worse.

**Never:** no player undo, no Z key; no jargon in player text; no layout limit up, no new island; other stages neither slower nor bigger; nothing of the accepted equipment moved; page 12 (onto the palm) isn't yours.

**Slices, each playable and committed before the next:** (1) data, stock, part pictures, cards, stage in the list, chapter with its pages; (2) pages 1 to 4; (3) pages 5 to 8 with the first curl; (4) pages 9 to 11, last curl, way to its shelf.

For each slice: real-input tests under 60 seconds each through every page, classified in `test_inventory.py`; the cue walk with its table, the last one ending at 9999; save and load half way; look places in `look_places.json` (start, each special movement, curl half way and closed, finished finger). Run cases by name only, one Godot at a time, headless. The coordinator pushes, has the full run and the pictures made on GitHub, and gets you a reviewer. List every new player text in `design/game/robot-workshop-playtest-checklist.md` with the entries for the user: **Load / Go to / Judge**, as `AGENTS.md` says.

## Your files

`game/workshop/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions), `models/arms/` and `design/arms/` (only taken by path from `swarm/arm-base`), what the merge of `swarm/head-range` brings, and `design/game/handoff/swarm/FG1-handoff.md`.

## At the end

Write `design/game/handoff/swarm/FG1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
