# SE4: seat and pedals: up to date, and the four side effects gone

You are SE4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/SE4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) SE3's seat and pedals are accepted by eye in the running game (`$SWARM_SCRATCH/SE3look/sheet.jpg`). Two jobs keep them from main.

1. **Merge `fcebd7d2d`** (branch `swarm/L8`: main with ribs and spine, arm mast, moved floor, front thigh plate). There are 13 conflicts, among them `author_chest_build.py`, which both sides rebuilt: ribs now come through `chest_frame.py`, and seat and pedals must fit beside that. Both stages stand in the real build order: decide whether the seat comes before or after the ribs by the chest's design order (`design/torso/chest/parts/whole.csv`), and let the stages, the picker's numbers and the supplied starts say the same. Resolve by meaning, keeping both sides' work; for conflicted JSON use `python3 $SWARM_SCRATCH/bin/json3.py FILE`, then run the generators. A generated file is regenerated, never picked by side. Afterwards, with `GODOT_BIN` set and nothing else running Godot: import, `render_part_images.py`, `author_lettering.py`, `--check`, import, then `run_review.py --no-regressions --no-geometry main...HEAD`. Search the whole tree for left conflict markers: the review doesn't find them in every file.
2. **GitHub's runs on f3a4312fe are red for reasons this branch brought in** (logs: `$SWARM_SCRATCH/SE3ci/`):
   - `orientation_test` and the diagnostic `orientation_playthrough_test`: Esc doesn't close the manual, crouch and zoom don't tick, the zoom wheel does nothing. This is the game's very first room. Probably the shared modal hooks or the handling of Esc and input for sitting; find the cause and mend it there.
   - `cue_booster_rings`: stack overflow, endless recursion in a script.
   - `band_guide_test`: the next stop isn't shown before the drag; opening the other band out of order changes the first stroke.
   - `leg_engine_chamber_test`: the hand knob on the side facing away no longer offers R with an arc and doesn't glow. Your rule "stroke cues only where reachable and seen" is right for bench work, but where the work turns, the turn has to be offered in its place, everywhere. One rule for all, no exception by part.
   Each red case has to pass, then run every case that touches the changed shared scripts (guidance, targeting, stands, input, modal) by name, one Godot at a time. No expectation is weakened; a test changes only where the game's new behaviour is right, with the reason in the handoff.

No limit goes up (68 islands with inserts, 10 narrow gaps, 180 s a case).

## Your files

everything the merge of `fcebd7d2d` brings; your own changes only in `game/workshop/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` and `design/game/handoff/swarm/SE4-handoff.md`.

## At the end

Write `design/game/handoff/swarm/SE4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
