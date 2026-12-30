# AM31: the left arm with its hand, and its red sets mended

You are AM31, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AM31/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

AM26 stopped at its context limit; `AM26-handoff.md` is your start. There is no checkpoint commit. The coordinator compared `design/arms/parts/arm-comparison.jpg` with the chosen picture by eye. **Accepted, leave the outline alone:** forearm shell, intake with its ochre frame, red stripe, upper arm skirt, shoulder armour, wrist ring. The elbow's drums and the open shoulder linkage are another lane's job (AF2, a study): don't touch their look.

In this order:

1. **Bring the hand in.** Merge `swarm/hand-models` (`c94de98c`; it contains `hand-gears` `1a424c77`, which answers your question). Conflicts are in `groups.csv`, `whole-stock.csv`, `whole.csv`, `whole.md`, `whole.py` and `models/arms/parts.csv`: resolve `whole.py` and the hand-written tables by meaning, then let the scripts write the generated ones again. The merge also brings handoffs and pages under `design/game/`: take them as they are, change nothing else there. The hand is **accepted by eye**, its shape stays.
2. **Finish AM30's bookkeeping** (it was cut off; `AM30-packet.md`): all sweeps of `hand_sweeps.py`, the stops `finger.FIST` and `thumb.FIST`, the hand's rows in the ledgers, and the hand's file list in your handoff in the form the hand bench needs. The moves for 198, 356 and 489 in `whole.py` still carry the old shoe wording: bring them in line. The straight hand is never loaded: state that as a rule in `wram.md` and on the trial's page, so that the wrist's red check for it goes.
3. **The arm's picture again,** with the real hand in its fist, `arm-comparison.jpg`, same five views. Commit it as soon as it stands.
4. **The red sets,** in the order of AM26's list, 1 to 6. Commit after each set.
5. If room is left: list for every number of the arm whether its export is accepted, provisional or missing (`models/arms/parts.csv` or a table beside it). The next packet puts the arm's models into the game data from that list, the way `HG1` did it for the head.

**Decided on your questions**
- **The 5% form rule on folded armour:** the limit stays. The outline of these leaves was drawn plain because the chosen picture is plain, so the drawing already is the finished form. For exactly the leaves in the table of `form-notes.md` whose faces are plain in the picture, add a named exception with its reason in `known.csv` (kind `form`, one row per part, read by the check like the other kinds). They still have to pass edges, budget, seats and walls. No row for any other part.
- **AR-526** is one hose. The brief's 4,000 triangles are its budget; the tool counted 96 rods and is wrong there. Correct the tool's reading for a hose drawn as chords, not the number.
- **Cheek AR-732 on its way in:** the overlap comes from turned bounding boxes. Measure that pair with the swept surfaces themselves whenever boxes overlap, for every pair the check looks at, and keep the 2 mm. If the exact sweep is red too, mend the way in, not the outline.
- **The bone box** needs no further correction unless a check names a contact.

## Your files

`models/arms/`, `design/arms/`, your handoff. Through the merge only, unchanged: `design/game/handoff/swarm/A*`, `design/game/rig-redesign/`.

## At the end

Write `design/game/handoff/swarm/AM31-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
