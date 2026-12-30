# AM30: the hand's last shape round

You are AM30, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AM30/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(AM29 finished; its handoff `AM29-handoff.md` is your start. There is no checkpoint commit.) The coordinator compared `models/arms/output/hand-poses.jpg` with the approved sheet `design/arms/images/arm-mix.jpg`, by eye. **Accepted, don't touch:** back plate with its four screws, ochre bar, ivory plates on the fingers, the fingers' proportions, the thumb beside the index finger in the fist (no new linkage, no new fold axis). Four things still make it look like boxes instead of the picture's hand:

1. **The thumb is a board.** Its root housing is a flat slab with square ends (HERO, LEFT ARM, HAND), and from the side the thumb is one straight bar from wrist to finger tips (SIDE). In the picture each thumb segment is a short barrel with broad facets, thickest in the middle, narrower at its joints, and the outline bends at every joint; the last one is a blunt, tapered tip. Give root housing, middle and tip that body: facets of a fifth to a quarter of the width, tapering ends, dark hoods over the joints. Then try three fist poses between study A and study B on the existing axes, and take the one that still shows the ivory in HERO but ends near the knuckles in SIDE.
2. **The palm is a box** (HERO left of the plate, BACK). In the picture it has broad slanted faces along its edges, narrows towards the wrist and has a raised cheek where the thumb begins. Shape its outer covers like that; frame, cases and lifting shoes inside stay where they are.
3. **Orange bushes and bare hardware show at the knuckles** (HERO, SIDE, LEFT ARM) between ochre bar and finger plates. The picture has dark rounded hoods there, touching each other, in every pose from open to fist. Close it with hoods on the forks or a skirt under the bar, whichever clears the sweep. What still shows of a bush gets a dark cap; ochre on the hand is only the bar.
4. **The finger tips** end square. Blunt and tapered as in HAND, with the rubber pads still touching the bar.

Work in this order: a study first (plain blocks with the right facets, all five views, `design/arms/parts/hand-form.jpg` shows the way), look at it beside the picture and correct it until the outline agrees; only then the finished models of the parts it changes. Keep the parts, their numbers, screws and pages; a new cover needs its place in a page and in the stock. All sweeps of `hand_sweeps.py` stay green, file sizes stay under their limits.

**Decided on your questions:** the thumb's axes stay; crossing over the fingers isn't needed. The straight hand is never loaded: any loaded trial is done with the fist only, and the wrist's red check for the straight hand becomes a stated rule in `wram.md` and in the trial's page, not a design task. The stud and the lever stay as they are.

Then write the stops (`finger.FIST`, `thumb.FIST`) and the hand's file list into the handoff in the form AM26 and the hand bench need them, and bring `whole.csv`, `whole-stock.csv` and `groups.csv` up to date for the hand's rows if the branch has them.

At the end: `hand-poses.jpg` new, five pairs, and in the handoff for each pair one honest line on what is still worse than the picture.

## Your files

`models/arms/`, `design/arms/parts/` (finger, thumb, palm, hand, wrist, wram, whole, groups), `design/arms/model-briefs/` (the hand's), your handoff.

## At the end

Write `design/game/handoff/swarm/AM30-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
