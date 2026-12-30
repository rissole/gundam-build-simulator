# JT2: the clearance test made useful

You are JT2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/JT2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

JT1 is accepted: the join script and the lists by section go in as they are. The clearance test (d94c67b65) is red on main with 42 contacts, most of them not faults. A test that is always red helps nobody. Two decisions:

1. **What receives a load may touch it.** On the last leg of a landing, and on the first of a pickup, contacts with the station that holds this load, its jaws, pins and guides, and with the part it is being joined to, don't count: the ride check (`crane_ride_check.gd`) already judges those with its mating allowance, and it is green. Use the station's and the trip's own data for that, no list of names and no depth that hides something else. Everything else still counts at every leg: other builds, stands, carts, racks, stairs, the pad.
   Check by hand which of these are which: calf shells against ankle braces (56 mm) and shroud against the left leg (98 mm): are the braces and the leg what it joins? The chest and backpack stores against the heavy module rig's jaws: open or closed jaws in that state? If a contact would be a real one in play, it stays red and goes into the handoff with stage, step and a picture from above.
2. **A way out counts if there is one.** The empty hoist passes a stand if it can roll out straight or up to 10 degrees to either side, far enough to turn (1.5 m). Red only if none works; print the free angles. The same for its way in where that is in question.

Then prove that it catches what it's for: on a scratch copy put the neck's trestles back to `4376a231f`'s place (spoke's crane over the teleporter pad) and to `fea7065e2`'s (platform on the trestles): both must be red and name the obstacle.
Time: 40 cases are too many for the routine. Group them so that each stays under 90 s on GitHub (twice your time here) and there are at most 12.
Leave the inventory's split as it is; when the neck box and the head are in main, this branch takes main with your own script.

Write the commit to `$SWARM_SCRATCH/JT2/ready.txt`. Don't push.

## Your files

`game/workshop/tools/`, `game/workshop/tests/`, `design/game/handoff/swarm/`, `design/game/review-process.md`.

## At the end

Write `design/game/handoff/swarm/JT2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
