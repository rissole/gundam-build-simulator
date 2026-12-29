# HP5: eye and range finder: the cue walks green, then main

You are HP5, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HP5/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) HP4's work is accepted by eye in the running game (`$SWARM_SCRATCH/HP4look/sheet.jpg`). The long build test is green on `02b1c92b1`; the full run is red in the cue walks only: `cue_head_eye_1`, `_2`, `cue_head_range_2`, `_3`, `_5` (`$SWARM_SCRATCH/HP4ci/`; parts 4 and 5 were cut off at 20 minutes, so run `cue_head_eye_3`, `cue_head_range_1` and `_4` as well). HP4 named its touched cases but not these.

Two messages: "the arrow is not on a lit control" (the control is listed as lit while the arrow points at the work), and "the lit control … draws nothing" (eye: lift, focus). Find out for each what a player really sees from where the walk stands:
1. **Hidden or out of reach:** the control must be dark, the arrow must lead to the turn or the step, and after that turn or step the control must glow with the arrow on it. If the walk calls a dark control lit, the walk asks the wrong list. Teach it the real rule: a lead is right only when following it makes the control glow; the walk follows it and checks that. It must still fail if a control never glows or a lead goes nowhere. This rule is general, for all stages, without naming the head.
2. **Reachable but without a visible glow:** a fault in the game. A small control keeps its edge, visible at 900p.
Check that the rule holds for the other cue walks with benches: the engine benches, ribs, mast, one foot and one core stage.

Also: take the split of GitHub's routine into eight parts and the fresh `case_seconds.json` from commit `7aaa1f7e4` (branch `swarm/SE1`), and add the times of the new cases, so that no part is cut off at 20 minutes. Every case under 180 s, no limit up.

`swarm/SE1` (packet SE4) works at the same time on "where the work turns, the turn is offered in the control's place" in `manual_control_guidance.gd` and `work_stands.gd`. Keep your changes there as small as they can be.

## Your files

`game/workshop/`, `.github/workflows/tests.yml` (only the eight parts), `design/game/robot-workshop-playtest-checklist.md` and `design/game/handoff/swarm/HP5-handoff.md`.

## At the end

Write `design/game/handoff/swarm/HP5-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
