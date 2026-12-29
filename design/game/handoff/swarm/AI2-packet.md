# AI2: the arm cart brings the first bone to the mast

You are AI2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/AI2/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(You follow AI1, which finished cleanly: read `design/game/handoff/swarm/AI1-handoff.md` first. There is no checkpoint commit. This is game integration, in Godot 4.7.2 GDScript. Read these two sections of `AGENTS.md` although the rules below say to skip its skills: "Player-facing text" and "Routine verification"; and `game/workshop/tests/TESTING.md`.)

**Answers to AI1's questions.** The step is for work at the back and for its storage; the machine is worked from the floor, so nothing about its reach changes. The mast stays in its own stage: no store is replaced and no normal progression is connected until the user has agreed to the arm floor.

**This slice is steps 2 to 5 of `design/game/rig-redesign/mast.md`,** by real input, in the stage `arm_mast`:

1. **The bone.** Take the upper arm's bone as one finished build, by path from `swarm/arm-base` (`models/arms/output/arms_bone_box.glb` and the forged ball and elbow that belong to it; another lead is working in that branch, so take committed files only and leave its sources alone). It lies on the cart's two trestles in the cart's bay. Building the bone from its parts is a later slice: keep its pieces separate nodes so that it can follow.
2. **The cart** (`mast_cart.md`, "The cart"; rows `arm_cart`, `cart_trestles`, `dock_strips` in `models/rigs/arm-mast/integration.md`): hold E on the push bar and walk, its four wheels turning together, brakes on when the hand lets go; over the ramp on to the strips, both hooks drop and it stands. The game already has carts that are walked by a bar (leg cart, core cart, hip carts): use their shared code and feel, and don't write another one. It can't be pushed through the player, the mast or a wall, and never traps the player.
3. **Jaws on a real ball.** They close only when the ball sits in the bell; a cart that isn't home gets a short refusal ("Dock the cart", or the words that `design/game/error-words.md` has for it). The empty closing that the first slice allowed stays only as long as no bone is on the cart.
4. **Lift.** The chain hauls the bone off both pads; only then does the head swing upright and the pin lock, as the table says. The bone hangs naturally and follows the head without passing through cart, tower or step. The cart can't leave while it carries, and the jaws can't open while the mast does.
5. **Cart away, trestles out,** V post, heel post and catcher in, each with its place lit and turning green.
6. **What the player sees next is always lit:** part, place and control of each step, proved by running it. No new signs and no sentences; prompts are a name and one action.
7. Save and load in the middle of each of these: cart half way, docked, jaws half shut, bone at half height, trestles out and only one insert in. Also from a cold start of the program, which AI1 left untested.

**Tests:** extend `arm_mast_input_test` or add one case beside it, walked and worked by real input, under 60 seconds each; classify it in `game/workshop/tools/test_inventory.py`. Then the cases AI1 ran, and the shared carts' own cases if you touched their code. Everything outside the stage stays as it is.

**Pictures:** add look places for the cart with the bone in the bay, docked with the ball in the open jaws, and the bone hanging upright. The coordinator has them drawn. Pictures of AI1's three places will be in `$SWARM_SCRATCH/AI1look/` in a while: look at them beside `machine-sheet.jpg` when they are there, and mend what is wrong with the machine first.

## Your files

`game/workshop/`, `models/rigs/arm-mast/`, `design/game/rig-redesign/` and your handoff.

## At the end

Write `design/game/handoff/swarm/AI2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
