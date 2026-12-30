# CK2: the cockpit's review, ready for main

You are CK2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/CK2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

"Cockpit wheels" and "Cockpit floor" (26 pages, `CK1-handoff.md`) are reviewed: **merge after fixes** (`$SWARM_SCRATCH/reports/RVK3-handoff.md`, pictures in `$SWARM_SCRATCH/RVK3/`). This branch is that work with main (merge 68) merged in by the lead, not regenerated or run yet. `.github/` isn't yours; don't merge main again.

1. **Regenerate and import** (chest, core build, layout, part images, lettering, each by its generator) and check the merged data: `runner_contracts`, layout, core parts, both shelf aims, storage.
2. **"First roll":** only wheels, rims, axles and what turns with them rotate. Ears, studs and frame keep their pose through the whole travel, checked at several points and after loading. Search the other rolling and turning moves for the same fault.
3. **"Floor plates":** a lit control goes before a gated socket when aiming, by the shared rule, not for this page alone; run the aim cases that rule touches.
4. **The parked floor is in the way of the loaded hoist at "Front brackets" (Top frame 7).** The lead's answer: earlier lifts stay possible after parking. First look for a parking place on the same track, or a turn of it, that clears all hoist and crane loads; the floor must still roll 15 cm there and take the cage later. If none exists, the floor's drop onto its wheels waits for the brackets by the same means other chapters use for their order, with one short reason at the control. Prove it with the replay of the review for every load that comes later in the chest's order.
5. **Wheels 1 to 4 and 6:** bearing, shaft, key, rings and hood get a stroke of their own with travel to be seen, by the shared strokes (`linear` travel). The second drive stays quicker.
6. **Small ones that cost little:** an ear holds by hand until two bolts bite; "Crouch" where crouching clears the view; the wedge and the handle follow the hand on the screen; the 20 mm drop ends in a landing one sees.

Checks by name: all cases of both stages, the cases of the shared rules you touched, one input and one cue case of seat, pedals, motor and cup, saves, picker, contract, objectives, completion, manual order, `model_location_writes_test`, `lift_ground` through the sequence of these stages only, smoke. Limits stay. New cases under 100 s of GitHub's time (twice yours). Checklist: what changed for the player. `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Commit after each point. Final commit to `$SWARM_SCRATCH/CK2/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/CK2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
