# HS10: the head's second eye and sensor bridge: pages 80 to 98

You are HS10, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HS10/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

The skull (pages 70 to 79) is finished and in review elsewhere. Start with `HS9-handoff.md`; older ones explain the builders. Design: rows 80 to 98 of `design/head/parts/build.csv`, `camera.md`, `bridge.md`, `README.md`; pictures `bridge-together.jpg`, `bridge-apart.jpg`, `camera-together.jpg`.

1. **Merge `4d33b6f8c`** (shoulder cup, head's top, split test lists; on its way into main). Both sides' stages, stock, cases and look places stay; layout, lettering and part images are regenerated, never merged by hand; your cases go into the head's section list. Commit; write it to `$SWARM_SCRATCH/HS10/joined.txt`.
2. **Stage "Second eye", pages 80 to 85.** The player has built this camera once in sixteen pages; this time it goes quickly, as the design says: each stack lights its next piece and its seat, each fastener is still handled, but no page explains again. The second camera test is the reward. Reuse the first camera's code by data, no copy.
3. **Stage "Sensor bridge", pages 86 to 98:** ribs, camera pads and handles, runners, latches, rubber mounts, rear plug, cables, both eyes on the bridge, range finder on the bridge, into the rails, three plugs, bridge home, mast up. The moment is "Into the rails" and "Bridge home": the loaded bridge slides on the frame's rails by the player's own hand and catches, seen and felt; then the mast comes up through the open roof. Finished eyes and range finder come from where they stand; name what carries them and how the player gets them there.
4. Everything that goes into the skull goes in **through an opening that is really open**: sample each way against bowl, guards, brow, arms and catches. If the skull makes a page impossible, say so in the handoff and propose the order; don't force a part through.
5. The usual rules: part, place and control glow and are seen from where the player stands; one thing per page; a different movement of the hand where the table says so; errors from `error-words.md`; no text a light already says; saves are never refused and never migrated; no player undo; accepted shapes stay; no equipment is moved (the head's stand stands where HS9 put it). Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). A stage opens in the picker only when its last page is finished.
6. Input and cue cases under 100 s of GitHub's time each (twice yours). Checklist entries with stage, step and question; places for pictures of pages 85, 93, 97 and 98; projections beside `bridge-together.jpg`. By name: the new cases, one input and one cue case of each older head chapter, saves, picker, contract, objectives, completion, manual order, core parts, both shelf aims, parts hall, `model_location_writes_test`, smoke. `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Commit after each page. If you run out of room, stop at a finished page (85 or 92 are good ends) and write the handoff. Final commit to `$SWARM_SCRATCH/HS10/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are), `.github/` only through the merge.

## At the end

Write `design/game/handoff/swarm/HS10-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
