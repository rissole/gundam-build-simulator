# HS8: the head's top, ready for main

You are HS8, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HS8/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

`RVH4-handoff.md` has the review of your chapter. In this order, one commit each:

1. **Everything RVH4 lists under "blocks the merge"**, then what "can follow" if it is small; each with a check that fails without it.
2. **Take `_supply_head_arms` out of `workshop_save.gd`** with its test and the comment. The user has decided: no migrations, old saves may break freely. A save that no longer fits is dropped as before.
3. `core_parts_test` red in the full run: two fixed counts in it. The number of sources is 7443 where the sum says 7290: 153 more, your report says 152 pieces. Which is the 153rd? Then the sums.
4. Merge `$SWARM_SCRATCH/JT3/ready.txt`'s commit if the file exists by then (test lists by section, slow cases split). **Not its history:** that branch still holds private paths in `models/rigs/head-bench`; so `git merge --squash` it, take the tests, tools and workflow only, and commit it as one. Your new cases go into the head's list, all under 100 s of GitHub's time (twice yours).
5. Head arms' cases, picker, contract, objectives, completion, manual order, core parts, shelf aims, saves, smoke, `runner_contracts`; `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Final commit to `$SWARM_SCRATCH/HS8/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `.github/workflows/tests.yml`.

## At the end

Write `design/game/handoff/swarm/HS8-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
