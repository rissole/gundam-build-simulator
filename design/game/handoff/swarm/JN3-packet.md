# JN3: the chest's branches joined for main

You are JN3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/JN3/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- **Build, don't test for hours** (user, 31 December: "absolutely bogged down by tests"). On this Mac run only the input and cue case of the page you just built, the one check of its stock and the smoke test. No test command longer than five minutes; no lists of neighbours, saves, picker, manual order, shelf aims or whole chapters: write those names into `$SWARM_SCRATCH/<your run's name>/ask.txt`, one line, and go on building; the lead runs them on GitHub. No new test where an existing one already proves the same movement.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head.** Four branches hold built chest pages; you join them here into one that can go into main. **No new pages.** Building goes on elsewhere on the same branches: take exactly the commits below.

1. **Merge, one after the other, a commit each,** onto this branch (cockpit: wheels, floor, cage, interior; `8cd06c5ae`):
   - `c150fdac5` first shoulder socket to page 37;
   - `a4ef983e9` core dock with power and the core frame's sides;
   - `3ceb2a372` intakes and hatch;
   - `7aa8f59f4` page kit (shared hand movements, `chest_pages_test`);
   - when `$SWARM_SCRATCH/DK7/fixes.txt` exists by then, the commit named there.
   Sources by hand, so that nothing of any side is lost; generated files (stock, layout, lettering, part images, models' json) from one side and then made again by their generators, never by hand, `author_booster_parts.py` last. `.github/` stays exactly as in main.
2. **Places:** all of them put stock into the same aisles. Main's places stay; then the order above decides who keeps a place, the later one moves. No new area; limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). If the stock truly doesn't fit, say by how many metres of shelf, with a drawing, and don't raise anything. Equipment and stands of the four must all have room at the same time.
3. **Stages:** one order in the picker, chapters and staged saves (`parts/whole.py` has the design's order); each chapter's recipe builds on the ones before it.
4. **Locally only:** `chest_parts`, storage, racks, layout, `runner_contracts`, `chest_pages_test`, smoke, stage contract, and one staged load of the last new stage. No long lists: the lead orders one full run on GitHub for everything as soon as you write the commit to `$SWARM_SCRATCH/JN3/join.txt`. `runner_contracts` may be red for the number of jobs alone; true `case_seconds.json` numbers for cases that have none.
5. Then wait for nothing: write the handoff (what moved where, what is unproven) and end. `swarm-check-private.py origin/main..HEAD` says "flagged 0". Don't push.

## Your files

`game/workshop/`, `design/`, `models/`, `.agents/skills/gundam-assembly-review/` (only as `7aa8f59f4` has it).

## At the end

Write `design/game/handoff/swarm/JN3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
