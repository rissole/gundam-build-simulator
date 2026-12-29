# WM6: the engine's plate rack, beam rack and cart pit

You are WM6, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/WM6/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) Workshop modelling. The builder BPI5 makes the booster engine's steps t4 to t8 playable (`design/torso/backpack/`, thrust frame and beams) and needs three pieces of equipment. They are models with facts about their place; the builder writes the scripts. Your branch holds main (batch 50), the builder's turnover lane and WM5's engine stands (`models/rigs/engine-stands/`, its `brief.md`, `check.py`, `design/game/handoff/swarm/WM5-handoff.md`: read these first, they are the method and the standard).

1. **Crane rack for flat plates:** BP-201 ×2 (1.38 × 0.94 × 0.025 m, 60 kg) and BP-212 ×2 (1.28 × 0.905 × 0.045 m, 61 kg). The `plate_head` grips the Ø0.540 bore from above, so they lie flat, bore free, and only the top one goes. Taken in the order flange 1, base 1, flange 2, base 2. One stack with rests that swing or lift out of the way (about 0.15 m apart, footprint about 1.5 × 1.05), or something simpler that a player understands at once: decide by the crane's path, the hook's lowest and highest height and by what looks like a real workshop.
2. **Hand rack:** BP-208 ×2 (1.27 × 0.505 × 0.17), BP-209 ×2 (1.27 × 0.505 × 0.29), BP-231 ×4 (0.88 × 0.57 × 0.45), 31 to 40 kg, two-handed, taken from the front between knee and chest height, each to be aimed at on its own.
3. **Pit with lids for the engine cart**, 1.4 × 1.4 at (-0.65, 0, 18.50), of the kind of your predecessor's `bed_pit.glb` (lids that drive aside, platen that rises). Empty, the cart waits below under closed lids, flush, walkable; the rising cart drives nobody into anything.

**Place:** `design/game/workshop-upper-body/homes.csv` says "floor, BP picks" (x -11.5 to 4.0, z 28.9 to 30.6) for the plates and "floor, P0" for the others. That is a wish from the design; the layout as built (`game/workshop/assets/workshop-layout.json`, its author tool and checks) wins. Both racks stand from the first boot. So each must touch existing storage or a machine: **no new island (65 at most without inserts), no new narrow gap (10 at most)**, no accepted equipment moved, walkways of 1.2 m kept, clear of the crane's other loads and of the chest racks. Parts of one kind belong with their neighbours: near the boosters' aisle or the existing chest racks, not as an area of its own. If a place only works by moving something, give up that place, not the rule. Show with the layout's own checks that the counts hold.

**Look:** as the hall's other racks (`models/` of the chest racks, the finishes in the shared kit): slate steel, rubber pads where parts lie, yellow only on what moves or is gripped. No text, no box drawers. The part lies visibly in its rest, nothing floats. Budgets as WM5's equipment; import headless and check that every copy keeps the kit's finishes.

**What the builder needs back,** in `design/game/handoff/swarm/WM6-handoff.md` as a table: GLB and node names, hall positions and turns, each part's seat (position, turn) in its rack, strokes of what moves, solids as boxes, from where the player stands or the crane comes, and the numbers of islands and gaps before and after. Plus a sheet with pictures at eye height, each rack full and half taken, and the pit shut, opening and with the cart up: `models/rigs/engine-racks/output/racks.jpg`. No scripts, no layout file changes: write the layout rows into the handoff.

Keep it lean: read only what is named here and what it names, one Blender or Godot at a time.

## Your files

`models/rigs/engine-racks/`, `game/workshop/assets/` (only new GLBs of this equipment with their import files) and `design/game/handoff/swarm/WM6-handoff.md`.

## At the end

Write `design/game/handoff/swarm/WM6-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
