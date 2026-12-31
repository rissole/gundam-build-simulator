# AS2: front, intakes, hatch and top go onto the chest

You are AS2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AS2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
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

Your module: `game/workshop/tools/chest_on_front.py`. In this order, a commit each (`FR1-handoff.md`, "Next in order", 2 to 6 has the seats and hooks, `HT2-handoff.md` the hatch):

1. **Chest front on** (`front` m1, m2): one big piece on four threaded eyes, four hooks drop over the front rail, copper pins mate over the last 20 mm; the crane stays until the shoes bear; then through the open mouths four W-24 and H-24100 pairs.
2. **Both intakes:** by crane onto an empty outer stand, roll to the rim, **push** in until four noses catch and the plug mates. Weight to be seen in the push.
3. **Hatch:** hang it level through both hinge pins, rings, plug, link pins; prove it with slack before the hook goes; then **pull it shut** by its ochre handle through both teeth.
4. **Top and collar** (`top` m1, m2): lower over the neck, four lifting posts through the rings, buffers on the rail, four W-16 and H-16120 pairs, sling off.
5. **Belly on the raised chest** (`belly` hang to htop): two side covers by crane and a push, under-chest panel, three belly plates tucked up; the last pull of the belly happens on the robot and comes later. "Try the intakes and the hatch": push the round gauge in, both intakes breathe, the hatch's lamp turns green.
6. The stands these pieces were built on are free afterwards and away in later starts.

The usual rules: part, place and control glow and are seen from where the player stands; one thing per page; movements from the shared ones wherever one fits, with travel to be seen; a load stays on its hook until it holds itself; errors from `error-words.md`; no text a light already says; saves are never refused and never migrated; no player undo; accepted shapes and equipment stay. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24). A stage opens in the picker only when its last page is finished. Wires and cables: the simplest existing means.
7. Checklist entries with stage, step and question; one montage beside the design's pictures at the end. **The approved picture decides:** say where the model shows raised panels, ribs or grooves the picture doesn't have; don't change accepted models. `swarm-check-private.py origin/main..HEAD` says "flagged 0". `.github/` isn't yours; don't merge main.

If you run out of room, stop at a finished stage and write the handoff. Final commit to `$SWARM_SCRATCH/AS2/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/AS2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
