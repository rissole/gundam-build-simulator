# HS5: the head's frame and signal box joined with the booster's engine

You are HS5, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HS5/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

Your branch `swarm/head-stand` already holds main 62; all six manual-order cases, stage, smoke and shell cases pass on it. The booster's last engine stages (`swarm/BPI5k` `ecf4ef515`: Booster pump mounting, Booster chamber mounting, Booster engine covers) go into main just before yours. They are under test and review now, so small fixes may follow.

1. **Merge `ecf4ef515` into your branch.** 17 files conflict, most of them generated or lists of cases. Keep both sides' stages, stock, cases and checks; for the manual walk keep main's form (`from`, `to`, `parts` with six parts) and split again only if a part comes near 150 s. Regenerate layout, lettering and part images with the generators, never by hand.
2. **Check with everything standing:** limits (62 islands and 8 narrow gaps at the start; with inserts at most 65/68 and 10), shelf aim at most 24 wrong picks, no two stocks in one bay, the booster cart's two crane trips past the head's stand and the head's hoist, and the head's ride past the finished engine.
3. **Run** the cases both sides touched: your head input and cue cases, the booster's frame, pump, chamber, covers and `engine_trips_test`, manual order, completion and objectives, stage picker, storage, smoke, `runner_contracts`. One Godot batch at a time.
4. **No new pages.** "Head arms" stays out of the picker.
5. Name in the handoff the places in `look_places.json` that show the frame and the signal box as a player sees them, including the fan's hub and the first clip, and whether each is free to stand in.

Write the commit to `$SWARM_SCRATCH/HS5/ready.txt`. Don't push.

## Your files

`game/workshop/`, `models/`, `design/`, `.github/` (the last two only as far as the merge itself brings them).

## At the end

Write `design/game/handoff/swarm/HS5-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
