# NW3: the mounted neck's red cases

You are NW3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/NW3/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

The full run on GitHub of your last state came back with three red cases; its logs are in `$SWARM_SCRATCH/NW3/github-logs/`. The branch's history was rewritten since (a private path in three model files): the tip is `bf0165df4` with the same game files. Don't merge or cherry-pick any older commit of this branch or of `swarm/head-stand`, `swarm/head-full` again.

1. **Merge `origin/main`** (merge 66, the head). It differs from what you have only in documents.
2. `cue_right_leg_build_1`, four rows of "Secure the ankle flange": the cue walk's new rule wants a lit way back to the crane's deck; the leg lights the teleporter's button and the arrow stays at the place. Find out what the player really sees there with the bolts in hand on the floor: can they be driven from the floor or from the deck? If the way back is really missing, the shared rule must cover it (not the leg alone); if the walk judges a job that needs no way back, correct the walk. Say which it was.
3. `chest_covers_trolley_input_test`: "Foot on", "Neck on", "Earth strap" is done; `chest_neck_trolley_input_test`: "End plates is done". Do these cases still expect the build to end where it did before the new pages, or does a trolley really block a new page? A finished chapter must stay finished with a parked trolley anywhere it may stand.
4. **The same kind of fault elsewhere:** run by name every trolley case, `cue_right_leg_build_*`, `cue_left_leg_build_*`, `cue_left_leg_dock_*`, the two walks of the neck stages and `chest_neck_*`. Then smoke, objectives, completion, `runner_contracts`.

No new pages. Final commit to `$SWARM_SCRATCH/NW3/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, and what the merge brings.

## At the end

Write `design/game/handoff/swarm/NW3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
