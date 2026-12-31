# PK1: pages from data, each movement tested once

You are PK1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/PK1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- **Build, don't test for hours** (user, 31 December: "absolutely bogged down by tests"). On this Mac run only the input and cue case of the page you just built, the one check of its stock and the smoke test. No test command longer than five minutes; no lists of neighbours, saves, picker, manual order, shelf aims or whole chapters: write those names into `$SWARM_SCRATCH/<your run's name>/ask.txt`, one line, and go on building; the lead runs them on GitHub. No new test where an existing one already proves the same movement.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December, on why pages take so long: "should it just be pretty automated/json driven?" and "i was hoping this stuff would be more systemic and not require so much time testing". You make that true for the chest that is still to come. This branch starts on main. **Judge by one number: what a new page with known movements costs. The aim: a row of data, no new GDScript, no new test file, under a minute of testing.**

Today: 953 cases, 15.8 hours of machine time; cue walks 5.3 h, input tests 4.8 h, most of both page by page. Lanes spend 55 to 70 % of their time testing. `tests/kit/manual_walk.gd` already walks any stage from its data; input tests are still written by hand per stage.

1. **Take stock first, half a page** (`design/game/handoff/swarm/PK1-pages.md`): the movements that exist (press, slide, push, wind, squeeze, snap, mallet, pull, pump, turn over, crane, hoist …), where each is implemented, which are shared and which are copies under another name in a stage's own script; what a stage author still writes by hand and why.
2. **One table of movements.** Every hand movement has one shared implementation with its travel, direction, resistance, hold and save state as data; a page names it. Bring the copies onto it where the behaviour is the same; where it really differs it stays, named in the table. What the player does and sees in accepted pages doesn't change.
3. **Each movement is tested once,** thoroughly, by real input: pixels against travel, letting go half way, reversing, walking off, save and load, refusal. One small bench scene, not a stage.
4. **Each page is checked from its data, many in one boot,** without playing it: the movement exists and its data are complete; the part has a shelf place; part, seat and control can be aimed at from a place where the player can stand, crouching included; the way in is clear with the tool; what holds the part is named; the cue has something to light; the text obeys the rules. One case takes a whole chapter in seconds. It says page, part and cause.
5. **Then what is played:** each stage once from start to end by the generic walk, by real input from its data where the movements allow, instead of a cue walk and a hand-written input test beside it.
6. **Prove it before anything goes:** plant ten real faults of the last weeks (part in the floor, control behind a fork, a screw that takes one click, a pose lost on loading, a wrong shelf, a gated socket before a lit stud, an ear that turns with the wheel, a missing cue, a hold that lets go, a load through a rack: the `RVK*` and `RVH*` reports in `$SWARM_SCRATCH/reports/`) and show which check finds each. A hand-written case may go only when the new checks find what it was written for; list every one that goes with its replacement. No limit is raised and no fault hidden.
7. **Do it on the chest first:** neck box, seat and pedals as the trial. Report machine time and author's work before and after. Leave the stages other lanes are building now (dock, cockpit, intakes, hatch, sockets) alone; write in `PK1-pages.md` how they come over.
8. Update `TESTING.md` and the assembly review skill in a few lines, so that the next author uses it.

By name: your new checks, the trial stages' old cases beside them, smoke, `runner_contracts`, saves, picker, contract, objectives, completion. The rest runs on GitHub: the lead orders it. `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Points 1 to 4 with the trial are a good end. Commit after each point. Final commit to `$SWARM_SCRATCH/PK1/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `.agents/skills/gundam-assembly-review/`.

## At the end

Write `design/game/handoff/swarm/PK1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
