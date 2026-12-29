# WS8: the hall floor green, each move ready on its own

You are WS8, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/WS8/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(You follow WS7, which finished cleanly: read `design/game/handoff/swarm/WS7-handoff.md` first. There is no checkpoint commit. Its last nine commits have new hashes since, same content: find them by their titles.) The branch has main at merge 45 merged in (`69cd457c`). The full run on GitHub was green but for two cases:

1. **`test_foot_sources`, `test_build_homes_hold`:** `roll_drive`'s home is 0.91 m away from what the foot's sources say. That is your bench move. Correct the source that holds the old place and regenerate what comes from it; don't write the new number into the test. Then look for other homes, crane ends, stage starts and look places that still mean the old place of benches 3 and 4 and that no test caught.
2. **`chamber_ride_test`:** "the bed's boxes are bodies only: 43". On main it passes. Find out which box is new (the low bed's stand, the longer top, main's cooling jacket?) and whether the player or a ridden load can bump into something that isn't there to see. The logs are in `$SWARM_SCRATCH/WS7logs/`.
3. **Five centimetres at the arm mast's controls.** The chest base's brace ends at x 20.633 and stops the player at 20.894, the control place wants 20.84. First work out whether it matters: from x 21.05 and 20.90, are the hoist's hand chain and the two buttons (`git show swarm/RM1:models/rigs/arm-mast/integration.md`, mast at (23.29, 0, -4.78) turned 180 degrees) in reach and in sight, standing? If they are, only correct the walk in `hand-bench-floor.md`. If not, name the smallest cure; the chest base is accepted equipment and stays where it is.
4. **Each move on its own.** The user may say yes to some moves and not to others. Prove that these three can go to main separately, each with its tests: pallet's rest; hip's bed; ankle cradle's rack. And say what moves 4 and 5 (benches 3 and 4, the chamber frames' place) need of them. If two hang together, say which and why. Write the exact list of commits or files per move into the handoff. Stay on `swarm/WS6`: a run that switches branches is stopped. Where one move's files are mixed into another's, give the hunks (file and lines), so that the coordinator can build one branch per move from main. To prove a move alone, set the other moves' values back in the working tree, run its cases, and restore them with `git checkout -- <files>` before you go on.
5. Run by name what you touched, at least `test_foot_sources chamber_ride_test test_workshop_layout zone_register_test foot_build_content_test workshop_smoke_test`, and `equipment_clearance_test`.

## Your files

`game/workshop/`, `models/workshop/`, `models/foot-fa01/`, `models/foot-fa02/`, `design/game/workshop-upper-body/` and your handoff.

## At the end

Write `design/game/handoff/swarm/WS8-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
