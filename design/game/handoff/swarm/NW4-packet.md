# NW4: the rest of the full run's red cases

You are NW4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/NW4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

When NW3 began, the full run on GitHub hadn't ended. These came after it; logs of 3, 6, 15 and 18 are in `$SWARM_SCRATCH/NW4/github-logs/`, the jobs of the others were cut off, run them here:

1. **`crane_teleport_test`: a real fault, first.** "half way through the turn: the moment saves: Saved lift progress disagrees with its crane route" (live and reloaded, the hip's trip). `1b57acbb5` saves and checks the guided lift's progress; for a trip that turns outside your new guided lift the check refuses the save. **No save may ever be refused** (user). Every moment of every trip saves and loads; a value that doesn't fit is put right at loading, not refused. Check it for every trip that turns or tips, not for the hip alone: a loop over all trips at five moments each, in the existing case for saves or teleports.
2. `cue_left_leg_build_1`, `cue_left_leg_build_2` ("Fasten the Upper-leg beam flange"), `cue_right_leg_build_1`, `_2`: "no lit way back to the crane deck from the floor". If NW3 settled that already, only prove it; one rule, no page of its own.
3. `chest_turn_brake_input_test` (91 checks) and `manual_placement_guidance_test`: find the reason; both were green in merge 65.
4. The look tool stops at "Earth strap" with "page unfinished" (`neck-front`, `neck-below`, `neck-earth`, `neck-on`; `tools/look_shots.gd`, `finish_page`). Does the page not count as finished in the game either, or only when the tool supplies it? Those four pictures must come out of the next run.
5. These jobs were cut off by GitHub, so nobody has seen the rest of their cases: `python3 game/workshop/tools/run_regressions.py --shard N/18` for N = 1, 4, 12, 17 on your state, one after the other, `--jobs 3`. Leave out no red one; a pure time-out here is a note, not a fault.

Final commit to `$SWARM_SCRATCH/NW4/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`.

## At the end

Write `design/game/handoff/swarm/NW4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
