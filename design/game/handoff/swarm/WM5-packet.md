# WM5: models of the engine's stands: service bed with axle block, engine cart, lifting frame, seals

You are WM5, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/WM5/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

You make the machines on which the player builds a booster engine: finished models for the running game, not a study. There is no checkpoint commit. The builder of the playable steps is waiting for **part 1**; commit that first and by itself, then go on.

**Read:** `design/game/rig-redesign/engine_cart.md` (design of cart and forks, with its gauge `engine_cart.py`), `design/torso/backpack/parts/thrust.md` and `thrust.csv` (pages 1 to 15), `design/game/workshop-upper-body/WB3.md`, `design/game/rig-redesign/language.md`, `models/rig-kit/NOTES.md`. Pattern for files, checks and look: `models/rigs/chamber-frames/` (same crane, same boosters, already in the game) and `models/rigs/chest-stands/`. Where the design and the real models disagree, the real models win: measure the registered thrust and chamber models and note it.

**Decided by the coordinator:** the axle block is no separate floor item. It is the **end piece of the service bed**, one machine that comes up out of the floor for its stage and lies flush before and after, as the chest's stands do. The engine cart docks to it.

## Part 1, first: axle block and two seals
- **Axle block for four.** Every stub axle (BP-203) stands upright with its tongue down in a pocket: tongue 100 x 282 mm, 30 mm deep, the shoulder above it 300 mm across, the axle 415 mm tall. Built up there, each gets a side plate BP-202 of 505 x 500 x 169 mm on top, 300 to 370 mm above the shoulder, then thrust ring, a nut like a dinner plate, five push screws, lock plate. A finished axle weighs about 115 kg. The nut's face is about 0.95 m above the floor. Four plates side by side with room for hands and spanner between them, a way round all of it, free air straight above for the crane, and the key's side visible from where the player stands. The pocket has a rubber edge and shows which way round the tongue goes.
- **Choose the place** by measuring in `game/workshop/assets/workshop-layout.json`: service bed at about x 1.46, z 18.50, engine cart locked at (-0.65, 18.50), 1.4 m square, both docked. No layout limit goes up, no walkway under 0.9 m on the ways the player needs, no clash with the crane's route in WB3. Give the builder the origin, the four pocket positions with their directions and the sink depth in one small table.
- **OR-038** (round seal 38 mm) and **R-80** (spring ring 80 mm, with its two ends).

## Part 2
- **Service bed** with its two cantilevers and forks, **engine cart** with chassis, four padded arms, two draw pins, castors and corner feet. Everything that moves is its own node with its zero at the empty resting position and its stroke in the notes. The cart's two towers with forks are separate pieces that come only at page 12. Leave room and mounting for the control panel described there; use the kit's grips, wheels and levers.
- **One lifting frame** for the joint flange BP-201 (62 kg), a finished axle (115 kg) and the base plate BP-212 (69 kg), if one frame can grip all three honestly; otherwise say why and make the smallest set. It hangs from the same hook as the frames in `models/rigs/chamber-frames/`.
- Seals **OR-552, OR-028, OR-066, OR-080**.

**Look:** real workshop machines: dark slate steel, yellow only on what moves or is held, bright steel where it slides, black rubber where the load sits, plates that show their thickness, weld beads, bolts that hold something. No plain boxes, no lettering, no hazard stripes, no lamps without a use. The closest neighbour is `models/rigs/chamber-frames/output/chamber_frames.jpg`; match it or better it. The parts stand on what carries them: nothing hovers, nothing cuts into the load.

**Prove it:** a `check.py` in the folder with the real part models: every load seated on its pads in every state, the axle put in and taken out straight up, side plate, nut and spanner room at all four places, cart docked and undocked, every stroke from end to end, the lifting frame gripping and letting go of all three loads, two finished engines' axles standing at once. Whole-metre and direction conventions as in `chamber-frames`. Blender only through the shared slot, one at a time.

**Files:** `models/rigs/engine-stands/` (brief, build, check, output with the game's GLBs) and the seals beside their kind's existing models. Don't register anything in the game's data: the builder does that. **Pictures:** `models/rigs/engine-stands/output/axle-block.jpg` with four bare axles, and one with a finished axle beside a bare one, seen from the player's eye at 1.63 m; `engine-stands.jpg` with bed and cart docked, empty and with the engine; `lifting-frame.jpg` with all three loads.

**Hand over** in `design/game/handoff/swarm/WM5-handoff.md`: table of nodes, origins, strokes and seats, what is proven by which check, what isn't, open questions. Write its part 1 when part 1 is committed.

## Your files

`models/rigs/engine-stands/`, the six seals' own model files under `models/`, corrections in `design/game/rig-redesign/engine_cart.md` and `engine_cart.py`, and `design/game/handoff/swarm/WM5-handoff.md`.

## At the end

Write `design/game/handoff/swarm/WM5-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
