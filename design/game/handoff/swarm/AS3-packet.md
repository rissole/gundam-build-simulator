# AS3: the chest flies to the waist and replaces the grey block

You are AS3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AS3/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- **Build, don't test for hours** (user, 31 December: "absolutely bogged down by tests"). On this Mac run only the input and cue case of the page you just built, the one check of its stock and the smoke test. No test command longer than five minutes; no lists of neighbours, saves, picker, manual order, shelf aims or whole chapters: write those names into `$SWARM_SCRATCH/<your run's name>/ask.txt`, one line, and go on building; the lead runs them on GitHub. No new test where an existing one already proves the same movement.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

User, 31 December: **chest and power core go on the robot before the head,** and "be more aggressive". Four lanes run at the same time on the chest; the week's quota can end any of them at any minute: **commit after every page or cause,** always in a state that loads. Import the assets once after the change of branch (headless). Staged saves: `run_regressions.py --make-saves --only CASE ...`.

This branch holds every finished piece of the chest: skeleton with core frame, both shoulders on their stands, back plates, front, intakes, hatch, top, belly, and the cockpit that rides in. **What is left is putting it together on the lift and on the robot.** The design is `design/torso/chest/direction.md` ("How it goes together", "Onto the robot", "What stops a mistake") and `parts/whole.py` (`ORDER`, `CROSS`); seats and numbers from the part pages next to it.

**Side by side with the other lanes:** your pages go into a generator module of your own (named below), hooked in with one line; your slots into `chest_base` and your stages at their place in the design's order. Steps of the design that another lane is building now are missing on your branch: don't wait for them and don't build them, but let your gates name them by milestone or slot in one place, so that the join only has to add them. A stage starts from the supplied chest with everything on it that exists so far. Shared movements and the crane's rules stay as they are; a real new need there is one small commit of its own.

Your module: `game/workshop/tools/chest_on_waist.py`. **The most important lane: at its end the robot has its real chest.** In this order, a commit each:

1. **Fly the chest to the waist** (whole.py: "Fly the chest to the waist"): `chest_base` with all that is on it, from the raised lift to the waist, key blocks over the tapered keys, upper gantry leaves open, the rider's view and the crane's hold as today's chest delivery has them. The load is what is really mounted, one group; never a box standing in for it. The chest stays on the hook until the four bolts hold it.
2. **Four waist bolts** from the ropes, then the **two service plugs** by the simplest existing means. The design wants a second line of front ropes 1.7 m further out for the front bolts: build it as the design draws it, like the ropes there now, and check their hall and gantry clearances.
3. **What it replaces** (direction.md, same heading): the chest that arrives finished, its stand, its trip and the heavy rig's chest insert go. The stage "Chest delivery" becomes this one, behind the last chest stage. Everything later (power core with its bench and insertion, backpack, arms, head, pauldrons, the finish) must find its places on the real chest: same names or one table that maps them, not a special case per part. The core's own dock is in the chest now (`design/torso/core/direction.md`): it goes in from behind, over its door sweep, as the design says; say exactly what is missing if a piece of it can't be done here.
4. **Later starts** get the real chest on the robot, and the lift and the track stand empty for them. `run_regressions.py --make-saves` reaches the last stage.
5. Then "Bring the chest up" before the flight, if it isn't there, and the core frame's two corner covers (`coreframe` k1 to k4 on the bench, m1 from the rear rope: `DK8-handoff.md`, "Next in order", 3 and 4) over the rear waist bolts.
6. At the end two pictures beside the design's (`chest-waist.jpg`, `parts/finished-back.jpg`): the robot with its real chest from the front and from behind.

The usual rules: part, place and control glow and are seen from where the player stands; one thing per page; movements from the shared ones wherever one fits, with travel to be seen; a load stays on its hook until it holds itself; errors from `error-words.md`; no text a light already says; saves are never refused and never migrated; no player undo; accepted shapes and equipment stay. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). A stage opens in the picker only when its last page is finished. Wires and cables: the simplest existing means.
7. Checklist entries with stage, step and question; one montage beside the design's pictures at the end. **The approved picture decides:** say where the model shows raised panels, ribs or grooves the picture doesn't have; don't change accepted models. `swarm-check-private.py origin/main..HEAD` says "flagged 0". `.github/` isn't yours; don't merge main.

If you run out of room, stop at a finished stage and write the handoff. Final commit to `$SWARM_SCRATCH/AS3/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/AS3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
