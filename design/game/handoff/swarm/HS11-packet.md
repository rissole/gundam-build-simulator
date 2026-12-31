# HS11: the head to page 98, ready for main

You are HS11, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HS11/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

The head pauses after this packet (user, 31 December: the chest and power core go on the robot first; "make sure checkpointing is clear and another agent can pick up the head later"). So no new pages: what is built becomes right, green and easy to take over. `HS10-handoff.md` and `$SWARM_SCRATCH/reports/RVH5-handoff.md` hold the findings.

1. **Merge `7bb201f1d`** (the joined branch after its repair: raised rack, cup flights, CH-804/806 on their shelf, balanced jobs; on its way into main). Regenerate layout, lettering and part images. Commit.
2. **"Into the rails":** HD-701 meets HD-103-R at the start of the carry. The way is changed, not the accepted parts: draw the bridge forward while it is low, then lift and cross, or start from another end of the bench. Resample from rest, with the grip, against everything fixed; the player still sees the rails while carrying. The lead's answers: one grip for both hands is fine; folding the finder above its pad is fine.
3. **RVH5's two blockers:** the red jaws hold the brow (HD-221) in thin air: put the pickup on the folded lip, through the slide and the first two screws. The large stock jumps across the head between two pieces: the empty hook goes back, lifts the next piece clear, crosses and comes down to the grip, visibly, before the grip is offered; then the shelf indexes. Both paths sampled; a save in the middle.
4. **RVH5's two small ones:** the exposed driver for the upper side screws on page 73; "fit" for sweep rows, the driver named on page 72.
5. **HS10's red checks:** `core_parts_test` (the second eye's 139 seats), both shelf aims and `parts_hall_test` (HD-701, 702, 703, 705, 723 and the counts), `runner_contracts` (balance, no limit raised). Find each cause before you change a number.
6. By name, serially: all new head cases, one input and one cue case of each older head chapter, everything in point 5, saves, picker, contract, objectives, completion, manual order, storage, racks, `model_location_writes_test`, smoke; `run_review.py --no-regressions --no-geometry origin/main...HEAD`; `swarm-check-private.py origin/main..HEAD` says "flagged 0". Cases over 100 s of GitHub's time (twice yours) are split.
7. **The handoff is for someone who knows nothing:** `HS11-handoff.md`, at most one page: how to run, change and test a head page (generators in order, with commands); what pages 99 to 113 need that doesn't exist yet (stock places, controls to reuse, the way of mask and faceplate on the hoist, the roof from the mobile platform); traps you met. Link the files; don't retell the design.

Final commit to `$SWARM_SCRATCH/HS11/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are), `.github/` only through the merge.

## At the end

Write `design/game/handoff/swarm/HS11-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
