# AI1: the arm mast works in the game, first slice

You are AI1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/AI1/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(You replace nobody: there is no checkpoint commit. This is game integration, in Godot 4.7.2 GDScript. Read these two sections of `AGENTS.md` although the rules below say to skip its skills: "Player-facing text" and "Routine verification"; and `game/workshop/tests/TESTING.md`.) The arm mast is the machine the robot's arms are built on. All 29 models are finished and accepted by eye. Nothing of it is in the game yet.

**Take the files first,** by path and in one commit, without merging that branch: `git checkout swarm/RM1 -- models/rigs/arm-mast design/game/rig-redesign`. The GLBs then go where the game keeps the other rigs' models (see how `mallet` or the chamber bed get there). Read `models/rigs/arm-mast/integration.md` (nodes, pivots, travels, order), `design/game/rig-redesign/mast.md` (the machine, working heights, controls, what it says when it won't) and `language.md` (the rigs' rules). Pictures of how it must look: `models/rigs/arm-mast/output/machine-sheet.jpg`, `motion-sheet.jpg`, `controls-sheet.jpg`.

**Where it exists.** At (23.29, 0, -4.78), turned 180 degrees, as `design/game/workshop-upper-body/hand-bench-floor.md` says. The ready-made arms and their stores stand there today, and the user hasn't agreed to that change yet. So the mast exists only in one new stage, `arm_mast` ("Arm mast", group arms, marked as not for the picker if the stage list has such a mark; otherwise leave it in), and there the ready-made arm stores that are in its way are absent. The open game and every other stage stay exactly as they are: prove that with the layout and stage cases.

**This slice, the empty machine by real input:**
1. Tower, weight, leaf chains, step, hoist, buttons, carriage, head, strips, hooks with their long tools, both elbow holds, collars, tie rack, glove stands with gloves: standing, with collision the player can't walk through or get stuck in, one surface per node like the other rigs. The step's treads are walked on over an invisible ramp, as everywhere in the hall.
2. **The chain hoist** raises and lowers the carriage by hand, with the kit's chain wheel the way the other chain hoists in the game work; the weight runs down as the carriage goes up, the chain links and sheaves move with it, the dogs catch at their notches, the brake holds when the hand lets go.
3. **The head tips** with the height as the table says, the tip pin goes home when upright.
4. **The jaws:** lock pin and hasp, then both jaws, by the handle that `mast.md` gives them. Red shows while the pin is up, the lamp lights when it is seated.
5. **The two oil buttons** (Up, Down) are there and refuse with the words from `mast.md` while there is no arm.
6. Obstruction and hold rules, prompts (name plus one action), glow and aim like the other rigs: reuse their classes, no copies. Every control must be aimable from where the player stands (`can_see(from=)`), from the floor and from the step.
7. **Save and load** at three heights, with the jaws open and shut, and half way through a pull.
8. One real-input test, `arm_mast_input_test`, that does all this as a player would from the stage's start, in under 60 seconds; classified in `test_inventory.py`. Add look places to `look_places.json` (whole machine from the picture's side, controls at eye height, jaws from the step).
No manual pages, no cart, no arm parts in this slice. Write in the handoff what the next slice needs (the cart with the first piece) and which rules of the design turned out not to work in the hand.

Run cases by name only (`run_regressions.py --only ...`), one Godot at a time, headless. The coordinator pushes and has the full run and the pictures made on GitHub.

## Your files

`game/workshop/`, `models/rigs/arm-mast/` (only what the export for the game needs), `design/game/rig-redesign/mast*.md` (only corrections found in the game) and your handoff.

## At the end

Write `design/game/handoff/swarm/AI1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
