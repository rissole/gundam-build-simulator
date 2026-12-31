# JF1: the joined chest's other faults

You are JF1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/JF1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- **Build, don't test for hours** (user, 31 December: "absolutely bogged down by tests"). On this Mac run only the input and cue case of the page you just built, the one check of its stock and the smoke test. No test command longer than five minutes; no lists of neighbours, saves, picker, manual order, shelf aims or whole chapters: write those names into `$SWARM_SCRATCH/<your run's name>/ask.txt`, one line, and go on building; the lead runs them on GitHub. No new test where an existing one already proves the same movement.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head,** and "be more aggressive". Six lanes run at the same time on the chest; the week's quota can end any of them at any minute: **commit after every cause or page,** always in a state that loads. The assets must be imported again after the change of branch (once, headless). The staged saves are quick to make now: `run_regressions.py --make-saves --only CASE ...`.
 This branch is the joined chest (`JN3-handoff.md`). `$SWARM_SCRATCH/reports/JOIN-reds.md` sorts what its two full runs found, logs in `$SWARM_SCRATCH/REDS/join` and `join2`. Another lane has the hatch, the intakes and the core frame's sides ("Wrong side"; 1, 2, 13 and `hatch_over`): leave those. **No new pages.** In this order, a commit after each cause:

1. **What a player can't do:** `dock_wide` refused with "Clear stand G" (3); both cradles can't be set down, "Move the chest base" (5, 14); the ring halves' crane rides through rack and knee fork (6); E doesn't take CH-702-R (16); pedals after a load, "the shoulder motor follows the pedals" (7).
2. **Saves with a load on the crane** (18): "Inactive crane assembly has no declared support": a load that has done its trip and lies in a new place must count as supported, by one rule for all of them. Then the trip of flange_1 and the axle nut.
3. **Script errors** (4, 15): 'press' on a Dictionary; `thread_wind.gd:99`; 'assemblies' on a Dictionary. Tell a fault of the game from one of the test.
4. Empty hoist against the finished head (17), the clamps' save (10).
5. Shelves, drawers, paint, part numbers, data and text rules (8, 9, 11, 12, 19) by moving or turning stock; limits stay.
6. Tests: each red case once after its fix, one at a time. Generators at the end, `author_booster_parts.py` last. `runner_contracts` may stay red for the forecast of the saves job alone: the lead records the times. `swarm-check-private.py origin/main..HEAD` says "flagged 0". `.github/` isn't yours; don't merge anything.

Final commit to `$SWARM_SCRATCH/JF1/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/JF1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
