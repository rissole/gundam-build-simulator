# JN4: the rest of the finished chest joined

You are JN4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/JN4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- **Build, don't test for hours** (user, 31 December: "absolutely bogged down by tests"). On this Mac run only the input and cue case of the page you just built, the one check of its stock and the smoke test. No test command longer than five minutes; no lists of neighbours, saves, picker, manual order, shelf aims or whole chapters: write those names into `$SWARM_SCRATCH/<your run's name>/ask.txt`, one line, and go on building; the lead runs them on GitHub. No new test where an existing one already proves the same movement.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head,** and "be more aggressive". Six lanes run at the same time on the chest; the week's quota can end any of them at any minute: **commit after every cause or page,** always in a state that loads. The assets must be imported again after the change of branch (once, headless). The staged saves are quick to make now: `run_regressions.py --make-saves --only CASE ...`.
 This branch is the joined chest of `JN3-handoff.md`: cockpit, first shoulder, core dock, intakes, hatch. You join what was finished after it. **No new pages.**

1. **Merge, a commit each:** `e8a43505e` (sticks, screens, cockpit door), then `76f18c156` (front, top, back plates, belly; `FR1-handoff.md`; its last lead wrote no handoff). Then, if they exist by then, the commits named in `$SWARM_SCRATCH/DK8/ready.txt` (core frame) and `SK4/ready.txt` (second shoulder); if not, `a9e3162a8` and `3eb2db9a7`, the last clean commits of those branches. For the crane's ball rule the shoulder branch's version wins (`_waiting` in `service_crane.gd`). Sources by hand, so that nothing of any side is lost; generated files from one side and made again by their generators, `author_booster_parts.py` last. `.github/` stays as on this branch.
2. **Places:** what is on this branch keeps its place, the later ones move. No new area; limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). If the stock truly doesn't fit: how many metres are missing, with a drawing, and don't raise anything. Write the first merge that works to `$SWARM_SCRATCH/JN4/join.txt` at once, another lane waits for it; update the file after each further merge.
3. **Stages:** one order in the picker, chapters and staged saves as in `design/torso/chest/parts/whole.py`; no crane trip of a chest part may hold up a later stage.
4. **Locally only:** `chest_parts`, storage, racks, layout, `chest_pages_test`, smoke, stage contract, and once `run_regressions.py --make-saves` over all stages (about ten minutes, in the background with a long yield): it must reach the last stage. `runner_contracts` may be red for the forecast alone.
5. `swarm-check-private.py origin/main..HEAD` says "flagged 0". Handoff: what moved where, what is unproven. Don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/JN4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
