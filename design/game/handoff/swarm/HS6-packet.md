# HS6: the head's frame and signal box joined with the neck box and the hand

You are HS6, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HS6/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

HS5 is accepted. Next into main is `d632e4852` (`swarm/neck-full`: main 64 with the hand and the closed booster engine, the neck box, the shoulder motor and joint). It is in its full run. The head goes in right after it.

1. **Merge `d632e4852`** into this branch, 22 files conflict. Try `game/workshop/tools/join_branch.py` from the worktree JT1 (`.claude/worktrees/JT1`, `git show swarm/JT1:...`, copied to scratch, not committed here): it regenerates layout, lettering and part images and keeps both sides of the case lists. Solve the rest by hand: both sides' stages, stock, cases, checks. `targeting.gd`, `manual_objectives.gd` and `workshop.gd`: read both sides' reasons first; the neck side's rule for controls on work that stands on the floor stays. The tests run in 18 parts now.
2. **The ten-gap question:** Head entry with the backpack inserts stands at 65 islands and 12 gaps before the head's stand is there, so that is inherited, not yours. Check that main 64 shows the same 12 there. If so, leave it, don't change inserts, don't add an exception: the head may not add a gap to it. Note it in the handoff for the rig's owner.
3. **Check with everything standing:** limits, shelf aim, no two stocks in one bay, the head's stand and hoist against every crane trip that comes later or earlier with them up, the neck's trestles and spoke's waiting place included.
4. **Run by name:** the head's input and cue cases, neck and shoulders one case each, ring nut, storage and shelves, manual order 1 to 6, objectives, completion, picker, stage contract, smoke, `runner_contracts`, rides of head, crown and spoke, `crane_teleporter_test`.

No new pages. Write the commit to `$SWARM_SCRATCH/HS6/ready.txt` once 1 to 3 are committed and the first cases are green, then finish 4. If `swarm/neck-full` gets a fix meanwhile, a file `$SWARM_SCRATCH/HS6/take.txt` names the commit to merge as well: look for it before you finish. Don't push.

## Your files

`game/workshop/`, `design/`, `models/`, `.github/` (the last three only as far as the merge brings them).

## At the end

Write `design/game/handoff/swarm/HS6-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
