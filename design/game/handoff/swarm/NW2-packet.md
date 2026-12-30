# NW2: the mounted neck joined with the head, and two better arrows

You are NW2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/NW2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

RVN1 found no blockers: both stages merge. Before that, short and in this order:

1. **Merge `39ae66cd9`** (`swarm/head-full`: main with merge 65, plus the head's frame and signal box; in its full run). Three files conflict: `chest.png`, `workshop-layout.json` (both regenerated, never by hand) and `stage_picker_test.gd` (keep both sides). Then the layout's limits, shelf aim, no two stocks in one bay, crane rides of neck and head with everything standing, picker, contract, `runner_contracts`, smoke. Commit and write it to `$SWARM_SCRATCH/NW2/ready.txt` at once: its full run can start with that.
2. **RVN1's point 1:** with "Move the parts trolley" the arrow picks the bar whose grip the crane's deck hides. The shared choice between two equal grips takes the one the player can see and reach. If neither can, the nearer.
3. **RVN1's point 2:** with washers in hand and beside a drawer the same trip still needs, the drawer comes before the way back to the crane; as soon as the player leaves the drawers, the teleporter. One rule for all high fasteners, no page of its own.
4. Both with a check in an existing case that fails without the change. The cue walks of both neck stages, one booster and one arm walk, `manual_control_guidance_test`, `manual_objectives_test`, `targeting_candidates_test`. Commit, update `ready.txt`.

If 2 or 3 turns out larger than about 30 lines, leave it, say why, and stop. No new pages. Don't push.

## Your files

`game/workshop/`, `design/`, `models/`, `.github/` (the last two only through the merge).

## At the end

Write `design/game/handoff/swarm/NW2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
