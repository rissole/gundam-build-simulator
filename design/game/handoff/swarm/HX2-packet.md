# HX2: the hatch and the core frame's sides: parts nobody can fit

You are HX2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HX2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- **Build, don't test for hours** (user, 31 December: "absolutely bogged down by tests"). On this Mac run only the input and cue case of the page you just built, the one check of its stock and the smoke test. No test command longer than five minutes; no lists of neighbours, saves, picker, manual order, shelf aims or whole chapters: write those names into `$SWARM_SCRATCH/<your run's name>/ask.txt`, one line, and go on building; the lead runs them on GitHub. No new test where an existing one already proves the same movement.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head,** and "be more aggressive". Six lanes run at the same time on the chest; the week's quota can end any of them at any minute: **commit after every cause or page,** always in a state that loads. The assets must be imported again after the change of branch (once, headless). The staged saves are quick to make now: `run_regressions.py --make-saves --only CASE ...`.
 This branch is the joined chest. Its full runs found pages a player can't finish: `$SWARM_SCRATCH/reports/HATCH-reds.md` and `JOIN-reds.md` (2 and 13), logs in `$SWARM_SCRATCH/REDS/hatch`, `join` and `join2`. `HT2-handoff.md` and `DK6-handoff.md` explain the builds. **No new pages.**

1. **One cause first:** on the hatch's frame (posts, ribs, hinge arms, armour plates, rubber sheet, bars) and on both side plates of the core frame (skin, ribs, plate screws, hanger) the game refuses parts with "Wrong side", "Step along the bench" or "Can't see from here" from every one of about 140 standing places. Find what the two have in common (the face a slot asks for against the way the piece lies on its stand, the stand's turn, the bench's side rule) and mend that once, not part by part; the side a part is fitted from follows from the design. Say in the handoff in five lines how a builder avoids it from the start: front, top, back plates, belly and the cockpit's benches were built the same way.
2. "Bolts from behind": the magnets never let go, six bolts are never reached.
3. The hatch as a crane load: blocked by the beam brace on the way, its hanger in the floor at the seat (foot world), nothing to look at. The trip group for `hatch_frame` (fails every `trips_*` case).
4. The hatch's manual: unknown commands `hatch_hooks` on `hatch_drive`, unknown completion machine, completion from kept state.
5. The intakes' and the hatch's own data and text findings of the list (CH-879-L without -R, the drawer of ch-879-d, lean rails of ch-895, ch-892). Another lane has everything else in `JOIN-reds.md`.
6. Tests: each red case once after its fix, one at a time. Generators at the end, `author_booster_parts.py` last. Limits stay. `swarm-check-private.py origin/main..HEAD` says "flagged 0". `.github/` isn't yours; don't merge anything.

Final commit to `$SWARM_SCRATCH/HX2/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/HX2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
