# NW1: the chest's neck walls and the neck onto the chest, finished

You are NW1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/NW1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

You take over the chest's skeleton from its builder: read `CP6-handoff.md` first, it has generators, tests to copy, places and traps. This branch (`swarm/CP6-s8`) holds two finished but unproven stages: 7a "Neck walls" (`chest_neck_walls`) and 7b "Neck on" (`chest_neck_on`). The neck box and shoulders below them are on their way into main through `swarm/neck-join`.

1. **7b, the review's faults, one commit each:**
   - Foot on: with washers or screws in hand on the floor, their places glow, but none can be aimed at from there and nothing lit leads the player back up. The way to where the work is must be lit, by the shared rule for work on the chest lift, not for this page alone.
   - Foot on: the chest lift goes up while the crane still holds the unfastened foot, and the foot leaves its straps. The lift waits until the foot is fastened and the crane is off, and says so in a few words; also the other way round, the crane may not lift while the foot is fastened. Look whether other loads over the chest lift have the same gap.
   - A save made halfway through turning the foot must go on by hand after loading.
   - The cue walk passed over the first fault: close that gap in the walk for all stages, if it stays small.
2. **Play both stages whole** by real input (headless), from their stage start, nothing supplied within a stage; every row: what glows, where the arrow leads, whether part, place and control are visible and reachable from where the player really stands. "Neck on" and "Earth strap" were never reviewed at all. Sweep the neck's trip onto the chest at 100 poses with full meshes against the ribs, the band floors and the lifting posts.
3. **Pictures as software projections** beside `design/chest` and the concept: the walls on, the neck on the chest from the front and from below, the earth strap. Say what differs. Name good places for the real pictures in `look_places.json`.
4. When `$SWARM_SCRATCH/NK1/ready.txt` exists, merge that commit; use `game/workshop/tools/join_branch.py` from the worktree JT1 if it helps. Then the affected cases by name, limits and shelf aim.

No new pages. Commit often. Write the final commit to `$SWARM_SCRATCH/NW1/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/`, `.github/` (the last only through the merge).

## At the end

Write `design/game/handoff/swarm/NW1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
