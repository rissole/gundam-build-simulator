# AL3: the roll ring under the arm bone

You are AL3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AL3/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue AL1's and AL2's lane. This worktree is now on `swarm/arm-ring`, one step beyond `swarm/arm-bone` (`37f33bfbc`), which GitHub tests and RVM1 reviews at the same time; don't touch that branch. `AL2-handoff.md` says what stands; `AL1-packet.md` holds the reading list and the rules, all still valid (reserve 20%). Your rows are 63 to 90 of `whole.csv`: the split pad under the bone, the roll ring (21 pages, 106 pieces), the drawn lead (lines 2), the junction lid and the cap (bone 15b and 16), then the bone goes up to 4.50 m. Read `design/arms/parts/ring.md` with `ring.csv`, and `design/game/rig-redesign/mast.md` first.

**A stage of its own:** "Roll ring" (`arm_ring`) after "Arm bone", beginning with the bone and its three motors on the mast.

**Work in slices, each playable, tested, committed:**
1. Rows 63 to 73: split pad, hollow post, stop block, centre pin, thrust rings, roll gear, turning plate, rim screws, lower collar, pad away. Its moment: from now on the lower half hangs from the post and turns.
2. Rows 74 to 78: the spokes, the bar sockets, the closed rim, and **the capstan walk**: the player pushes the bar and walks the ring round from 20 degrees out through 80, back to centre, until the yellow peg drops. This is a set piece that builds something: give it room, weight and a clear path on the floor; check the walk against everything standing round the mast.
3. Rows 79 to 90: the drive on the bench (six coils in the sleeve, the rotor's coloured poles, the pinion, the spin), meshed into the ring, its lead, the junction lid, the cap with its five quarter turns, the raise to 4.50 m.

The bench tool "centre plug" (`ring.md`, "What holds the poles") needs a model and a home on the bench: build it simply by the design's measures.

RVM1's report appears as `$SWARM_SCRATCH/reports/RVM1-handoff.md`: fix its findings here, in a commit of their own that touches nothing of the ring, so that it can be taken to `swarm/arm-bone` by itself. Look at GitHub's runs of `swarm/arm-bone` before you finish.

Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/arms/` (only corrections found while building), `models/arms/` (only the centre plug), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/AL3-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AL3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
