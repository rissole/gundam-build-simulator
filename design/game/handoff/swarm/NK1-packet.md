# NK1: the neck box and the shoulders joined with the hand and the booster's engine

You are NK1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/NK1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

You start from `04d89be51` (`swarm/CP6-s6`: main 62 with the neck box, the shoulder motor and joint, all reviewed; its five red cases fixed). Two reviewed batches go into main within the hour: the booster's engine `fdf27e753` (`swarm/BPI5k`) and the hand `ccab481ee` (`swarm/hand-main`). Join all three, so that one full run proves them together.

1. **Merge `ccab481ee`.** One conflict, `floor_hoist.gd` `_hulls`: keep the neck side's full-size chassis and add the hand's fixture line: exactly the function as it stands in `5f6661114`. The rest of the file from both sides; `04d89be51` changed the descent since then (`_shifted`, the leaning line).
2. **Merge `fdf27e753`.** 12 files conflict. In `manual_control_guidance.gd`: line 249 is the same on both sides; at 293 take the neck's rule and drop the booster's use of `from_below` there; `_come_to()` sees with `entry.get("sight_depth",.065)`; the booster's `_step_round` for controls marked `from_below` stays. `BPI5-handoff.md` explains it. Generated files (layout, lettering, part images) come from the generators, never by hand. Lists keep both sides.
3. **Tests in 18 parts:** `.github/workflows/tests.yml` runs the routine in 15 parts, several now take 17 to 19 of their 20 minutes. Make it 18 (matrix, name, shard) and correct `TESTING.md`. No time limit goes up. If one of `stage_fixtures_late`, `stage_fixtures_core` or `work_turn_input_test` takes more than 120 s here, split it.
4. **Check with everything standing:** limits (62 islands, 8 narrow gaps at the start; 65/68 and 10 with inserts), shelf aim, every stand and trolley against the crane trips: neck trips, both booster axles, the engine's two trips, `crane_teleporter_test`.
5. **Run by name, one batch at a time:** `runner_contracts`, smoke, stage picker, stage contract, storage and shelf cases, manual order 1 to 6, objectives, completion, control guidance, targeting candidates, crane policy; the five formerly red ones (chest knees and ribs hoist, crane teleporter, chest turn brake, workshop paint); all hoist cases of chest and hand; `turbine_way_test`, `shoes_guard_test`, `engine_trips_test`, `joined_ride_test`; the ring nut case; one cue walk each of neck, booster covers and fingers.

No new features, no other fixes: name what you find in the handoff. Write the commit to `$SWARM_SCRATCH/NK1/ready.txt` as soon as 1 to 4 are committed and the first group of 5 is green, then finish 5. Don't push.

## Your files

`game/workshop/`, `design/`, `models/`, `.github/` (the last three only as far as the merges and point 3 need).

## At the end

Write `design/game/handoff/swarm/NK1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
