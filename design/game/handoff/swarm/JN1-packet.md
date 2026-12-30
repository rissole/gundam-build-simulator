# JN1: cup, head's top and test tools joined for main

You are JN1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/JN1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

Three finished pieces go into main with one full run. This branch (`swarm/chest-sockets`) holds the shoulder cup. In this order:

1. **Merge `origin/main`** (merge 67: the finished neck; you have it but for its last two commits), then **`475ae9899`** (`swarm/head-stand`: the head's arms and top, reviewed). Both sides' stages, stock, cases, checks and look places stay; layout, lettering and part images are regenerated, never merged by hand; fixed counts are worked out again. Limits, both shelf aims, no two kinds in one bay, the crane trips of cup, neck and head with everything standing. Commit; write it to `$SWARM_SCRATCH/JN1/ready.txt`.
2. **The test tools, as soon as `$SWARM_SCRATCH/JT3/ready.txt` exists** (it should within the hour; do point 3 meanwhile): `git merge --squash` that commit and commit it as one. **Never merge its history:** it holds private paths in `models/rigs/head-bench`; leave that folder and everything outside tests, tools, workflow and documents as it is here. Then the cases that are newer than JT3's branch (finished neck, cup, head's top, crane saves) go into their section's list; those over 100 s of GitHub's time (twice yours) are split as JT3 did; seconds into `case_seconds.json`; every job at most 13 minutes by its own reckoning. No check gets lost: the sum of checks before and after in the handoff.
3. **By name:** one input and one cue case of each new chapter, saves and teleport, guidance, placement guidance, targeting, objectives, completion, all manual order cases, picker, contract, core parts, both shelf aims, storage, racks, `model_location_writes_test`, smoke, `runner_contracts`, the inventory's own tests; `run_review.py --no-regressions --no-geometry origin/main...HEAD`.
4. `tests.yml`: the logs are uploaded when a job is cancelled too, not only when it fails.
5. `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Final commit to `$SWARM_SCRATCH/JN1/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `.github/`, `models/` only through the merge.

## At the end

Write `design/game/handoff/swarm/JN1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
