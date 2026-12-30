# DK1: the core dock's cables and cage: pages 1 to 17

You are DK1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/DK1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

The finished neck is in main (merge 67). The chest goes on with the core dock: the round cradle the power core slides into, and the cables that carry its power. Design: `design/torso/chest/parts/dock.md` and `dock.csv` (37 pages); how the chest's builders work, generators, tests to copy, where things may stand: `CP6-handoff.md`. Models are in `assets/chest/rest` and accepted.

1. **Merge `origin/main`.** The shoulder cup (`swarm/chest-sockets`) comes into main soon and stands in the same hall: leave the trestles at x -5.5, z 19.685 and the fork stand S with the cup turned on it free, also on every way you need.
2. **Shelf places first:** 22 kinds have none. One place for each kind, together with the chest's other stock, near its use; limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). No new area. Commit.
3. **Stage "Core dock cables", pages 1 to 8** (while the chest is still low), then **stage "Core dock cage", pages 9 to 17** with the crane trips for cradles and rear ring. The table's column "Control" is the point: a different movement of the hand on each page, felt and visible ("The first plug" and "Branches" are the two to get right: teeth through rubber, then the knob). What repeats goes quickly: a cable that was learnt once is laid with fewer actions. One thing per page; part, place and control glow and can be seen from where the player stands; a load stays on its hook until it holds itself; high fasteners lead back to the crane's deck by the shared rule; saves are never refused; error words from `error-words.md`; no text that a light already says.
4. Cables: laid by a visible path, no stretch, no cable through a beam; sample each path against the chest's full meshes.
5. Each stage opens in the picker only when its last page is finished. Input and cue cases under 100 s of GitHub's time (twice yours), in the chest's own list of cases. Checklist entries with stage, step and question; places for the pictures in `look_places.json`; software projections beside `dock-together.jpg`.

Commit after each page. If you run out of room, stop at a finished page and write the handoff: page 8 is a good end, page 17 a better one. `swarm-check-private.py origin/main..HEAD` says "flagged 0". Final commit to `$SWARM_SCRATCH/DK1/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are), `.github/` only through the merge.

## At the end

Write `design/game/handoff/swarm/DK1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
