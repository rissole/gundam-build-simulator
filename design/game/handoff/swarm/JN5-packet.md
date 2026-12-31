# JN5: what is still red in the joined chest

You are JN5, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/JN5/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- **Build, don't test for hours** (user, 31 December: "absolutely bogged down by tests"). On this Mac run only the input and cue case of the page you just built, the one check of its stock and the smoke test. No test command longer than five minutes; no lists of neighbours, saves, picker, manual order, shelf aims or whole chapters: write those names into `$SWARM_SCRATCH/<your run's name>/ask.txt`, one line, and go on building; the lead runs them on GitHub. No new test where an existing one already proves the same movement.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head,** and "be more aggressive". Four lanes run at the same time on the chest; the week's quota can end any of them at any minute: **commit after every page or cause,** always in a state that loads. Import the assets once after the change of branch (headless). Staged saves: `run_regressions.py --make-saves --only CASE ...`.

This branch holds every finished piece of the chest: skeleton with core frame, both shoulders on their stands, back plates, front, intakes, hatch, top, belly, and the cockpit that rides in. **What is left is putting it together on the lift and on the robot.** The design is `design/torso/chest/direction.md` ("How it goes together", "Onto the robot", "What stops a mistake") and `parts/whole.py` (`ORDER`, `CROSS`); seats and numbers from the part pages next to it.

**No new pages.** You mend what the joining left in the data and shelves of the armour, the core frame's benches and the cockpit's benches. A commit after each cause:

1. `manual_objectives_test`: slot gates without a refusal (frame_lower, frame_upper: W-16), unknown commands of `armour_drive` and any other machine. Tell a gap in the test's list of machines from a fault of the page.
2. `manual_completion_test`: chest_frame_on, back_right and whatever follows it: pages that can't be told finished from the kept state. By one rule where one is missing, not page by page.
3. `parts_hall_test`: drawer and shelf contract (ch-778-c, 628, 629, 641, 676, 688), lean rails (ch-688, 904, 906-e: measure them against the real surface like the others in `author_workshop_blockout.py`), the counts of h-06016 and h-08025 in the shared drawer. `test_leg_engine_parts`: kinds the calf engine now shares with the chest (`SHARED` and `CHEST` in `author_leg_engine.py`).
4. Then the staged saves: `run_regressions.py --make-saves` once over all stages in the background with a long yield; it must reach `complete`. The cockpit now leaves with the supplied chest after `cockpit_windows` (`_cockpit_in` in `build_stages.gd`): check that the head's hoist lane is clear (`range_foot_test`) and that the ride's stage still gets chest and cockpit.
5. Then, one at a time and each at most once after its fix: `chest_content_test`, `robot_content_test`, `core_parts_test`, `core_storage_test`, `pickup_surfaces_test`, `shelf_aim_test`, `shelf_aim_deep_test`, `stage_picker_test`, `workshop_paint_test`, `test_review_rules`, `save_roundtrip_test`. `runner_contracts` may stay red for the forecast alone.
6. Limits stay. Generators at the end, `author_booster_parts.py` last. `swarm-check-private.py origin/main..HEAD` says "flagged 0". `.github/` isn't yours; don't merge anything.

After each finished cause write the commit to `$SWARM_SCRATCH/JN5/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/JN5-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
