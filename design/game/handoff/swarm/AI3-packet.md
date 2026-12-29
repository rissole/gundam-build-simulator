# AI3: the arm mast's floor, its loose ends, and the forearm's trip

You are AI3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/AI3/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit: the leads before you, AI1, AI2 and HB1, all finished.) This is game integration, in Godot 4.7.2 GDScript. Read these two sections of `AGENTS.md` although the rules below say to skip its skills: "Player-facing text" and "Routine verification"; and `game/workshop/tests/TESTING.md`. Then the handoffs `design/game/handoff/swarm/AI1-handoff.md`, `AI2-handoff.md`, `HB1-handoff.md`, and `design/game/rig-redesign/mast.md`, `mast_cart.md`, `hand_cart.md`, `language.md`.

The stage `arm_mast` (`./play.command -- --stage=arm_mast`) holds the arm mast, its cart, the first bone and the empty hand bench, all by real input. **Merge first:** `main` (`067ee428`) and `swarm/WS6` (`f8c2e8f2`), one commit each, then the stage's three input cases.

**1. Nothing may vanish.** While the cart is away the parked hand bench is taken off the floor today, because the cart's guided route crosses the bench's rails and its parking place (route 14.49: overlap 1.045 m; the turn reaches z 0.72, mast f 5.50, where the floor study reckoned with 4.25). A player would see a two-metre machine disappear. Find the route or the parking place that cures it, in this order of preference: (a) another way for the cart with the bench where it is: turning earlier, coming in from the other side, the sideways travel elsewhere; (b) the bench waits at its inner socket or somewhere else along its rails while the cart passes, moved by the player as a step that makes sense; (c) rails a little longer or the parking place further out; (d) the cart's bay elsewhere. Keep the rules: the player's ways between machines at least 0.75, no island and no narrow gap more than `tests/layout_limits.json` allows, accepted equipment (the pallet's rest, the left foot's stores, workbenches 1 and 2) stays where it is. Draw what you compared from above in one picture with numbers (`design/game/workshop-upper-body/arm-cart-way.jpg`), build the best one, and prove both trips by real input with the bench standing there all the time.

**2. Loose ends the coordinator saw in the game's own pictures** (`$SWARM_SCRATCH/AI1look/pictures/`; newer ones may lie in `$SWARM_SCRATCH/AI2look/` and `HB1look/`: look at them all, and mend what is plainly wrong beside `models/rigs/arm-mast/output/machine-sheet.jpg` and `models/rigs/hand-bench/output/together.jpg`):
   - the two black oil hoses along the left jaw's arm end in points in the air near the arm's root. They have to run into a fitting, at every height and tilt;
   - from the working place the hand chain hangs in front of the two oil buttons. Both must be free to see and to aim at: choose the button post's place or the chain's within the machine's own design;
   - the parked bench's and the cart's controls: anything hidden behind something else from the place where the player stands.

**3. The forearm's trip, the machine's part of it:** rows a to j of the table "What the player does, step by step" in `mast_cart.md`, with the pieces that exist: cart in to the stop with the forearm's load, six strokes at the bar, elbow hold drawn out, shoes closed, cart lets go, first bend, cart out, lowered straight, hold home. The mast goes to its second height (B 4.50) with the bone on it first. Axles, caps, washers and nuts belong to manual pages and come later: the stage supplies them where a row needs them. Every row: one thing lit, its place or ghost, green when done, two to four words when refused. Where the design's gesture turns out bad in the hand, say so and take the kit's nearest one.
   Forearm: use committed models (`git show swarm/arm-base:models/arms/output/...` as they stand); what isn't finished there stays out, named in your handoff. Don't model new arm parts.

**4. Save and load** at each row, and half way through the long ones. Input cases under 60 seconds each, classified in `test_inventory.py`; look places for: the forearm hanging at the mast, the elbow hold closed on it, the hall from above with bench and cart.

Commit after each of the four, in this order. If your context runs out after 2, that's a good place to stop. Run cases by name only (`run_regressions.py --only ...`), one Godot at a time, headless. The coordinator pushes and has the full run and the pictures made on GitHub.

## Your files

`game/workshop/`, `models/rigs/arm-mast/` and `models/rigs/hand-bench/` (only what the export for the game needs), `design/game/rig-redesign/` and `design/game/workshop-upper-body/` (corrections found in the game, the picture of the cart's way) and your handoff.

## At the end

Write `design/game/handoff/swarm/AI3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
