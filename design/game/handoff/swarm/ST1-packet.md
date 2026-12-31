# ST1: the cockpit rides into the chest

You are ST1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/ST1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- **Build, don't test for hours** (user, 31 December: "absolutely bogged down by tests"). On this Mac run only the input and cue case of the page you just built, the one check of its stock and the smoke test. No test command longer than five minutes; no lists of neighbours, saves, picker, manual order, shelf aims or whole chapters: write those names into `$SWARM_SCRATCH/<your run's name>/ask.txt`, one line, and go on building; the lead runs them on GitHub. No new test where an existing one already proves the same movement.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head,** and "be more aggressive". Six lanes run at the same time on the chest; the week's quota can end any of them at any minute: **commit after every cause or page,** always in a state that loads. The assets must be imported again after the change of branch (once, headless). The staged saves are quick to make now: `run_regressions.py --make-saves --only CASE ...`.
 This is the first piece of **putting the chest together**, the step the player has been building towards: `design/torso/chest/direction.md` (steps 4 to 6, "How the cockpit gets in", "Pilot's sticks", the table of what waits for what) and `parts/whole.py` (`ORDER`, `CROSS`). The user's words for such moments: they must build something, and be felt. This branch is the joined chest; sticks, screens and door arrive from another lane: when `$SWARM_SCRATCH/JN4/join.txt` exists, merge the commit named there. Until then build what doesn't need them.

1. **The ride** (new movement, its own code and its own input case): sit down backwards in the seat; pull both sticks back and the cockpit rolls in on its own wheels along the track, push both forward and it rolls out; let go and it stops; free look. The frame closes round you for the last half; at the very end the wheels drop into their dips and the cockpit sits down 5 cm onto the four rubber mounts, which latch: seen and felt through the view, no sound. Something in the way: it stops and says what. Save and load anywhere on the way. Getting out where there is floor.
2. What must be so before it: skeleton down, floor plate flush, track clear, door hung and latched, sticks live, as `CROSS` says; one short reason each.
3. **Then, in the design's order, a commit each:** sticks onto their rails and live, door hung and shut (`CO1-handoff.md`, "Next in order"), the ride's page, the cockpit's two cables, two panels in each side window, the main screen on the door, door shut.
4. No stock of your own beyond what those pages need; leave the shelves to the joining lane.
5. The usual rules: part, place and control glow and are seen from where the player stands; one thing per page; movements from the shared ones wherever one fits, with travel to be seen; a load stays on its hook until it holds itself; errors from `error-words.md`; no text a light already says; saves are never refused and never migrated; no player undo; accepted shapes and equipment stay. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). A stage opens in the picker only when its last page is finished. Wires and cables: the simplest existing means.
6. Checklist entries with stage, step and question; one montage beside the design's pictures at the end. **The approved picture decides:** say where the model shows raised panels, ribs or grooves the picture doesn't have; don't change accepted models. `swarm-check-private.py origin/main..HEAD` says "flagged 0". `.github/` isn't yours; don't merge main.

If you run out of room, stop at a finished stage and write the handoff. Final commit to `$SWARM_SCRATCH/ST1/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/ST1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
