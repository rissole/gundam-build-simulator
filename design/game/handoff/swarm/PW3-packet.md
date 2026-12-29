# PW3: the manual's pictures show the real parts

You are PW3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/PW3/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(PW2 finished; its handoff `PW2-handoff.md` is your start. There is no checkpoint commit.) PW2's part images are accepted by eye. Since then I merged `swarm/BPI5-s1` (the booster injectors) under you, because it changes `manual_diagram.gd` and `render_part_images.py` too. Both branches had written a depth test for the part pictures: `draw_part` now has the boosters' version, `visible_faces` is yours for the registered models. Three things are left before this branch goes to main.

0. **Your first run was stopped** after four minutes because it put its comparison files in `PW3/` in the worktree. They are in `$SWARM_SCRATCH/PW3/` now, and its work is committed (`c416bcdc`): the single drawing, 584 redrawn pictures (accepted by eye, the holes in plates are gone) and the start of `manual_diagram_models_test.gd`. Check `--check` once, then go on with 1.

   What it did: **one picture tool.** Keep a single depth-tested drawing in `render_part_images.py` (the simpler of the two, used by `bake` and `model_picture`), run the tool, commit the images that really change and see that `--check` passes. Read what the boosters changed in `manual_diagram.gd` before you touch it: it stays working.

1. **Shipped lettering sheets.** Run `author_lettering.py`, import headless, check again, commit only the sheets that changed (PW2 names seven). Pixels outside the affected cells stay byte for byte.
2. **The manual's page pictures and the step panel** (`game/workshop/scripts/manual_diagram.gd`, `show_parts`) draw `game.source[...]`'s mesh, the old blockout, for every part whose model comes from `visual-models.json`: hip, legs, waist, plates. The player sees blocks on the page and a real part on the shelf. Fix it as one rule: a drawing uses the look the game itself gives that part (`visual_models.gd`, `apply_part` and what it calls), with cuts, mirrors, grouped nodes and part poses; for the step's own parts and for the faint context parts. A part without a registered look draws as before.
   - Frame the camera on the model's bounds, so nothing is cut off and small parts don't get lost. Views written by hand (`direction`, `clip_range`, `offsets`, `context_padding`) were set for the blockouts: check every one that now cuts through its part or shows it from a useless side, and correct the view's data with the tool that writes it, not with special cases in the drawing.
   - "Lean yoke" and "Lean cradle" have empty highlight lists (PV-310, PV-320 missing): fill them.
   - The faint context stays readable: real models have more edges and inner faces than blocks. If the context turns to a tangle, keep only what touches the step's parts.
   - Drawings are cached and drawn once; keep that. Load nothing twice, reuse the game's registry and meshes. No measurements of speed.
   - Never leave materials changed on meshes the hall uses too: a drawing must not alter the real part.
3. A check that fails before and passes after: for each manual page in the game, every highlighted part whose kind has a registered look is drawn with it, lies inside the frame, and fills a sensible share of it. Under 60 seconds; `manual_diagram_cache_test` has the harness.
4. For my check by eye: `look_places.json` entries for six pages that changed most (hip bearing, yoke, cradle, a thigh plate, a calf armour page, a knee page), with the manual open, so that `look.yml` can draw them. Headless Godot can't draw pictures here; say so and don't open a window.

Run by name: the lettering check, `manual_diagram_cache_test`, your new check, `test_visual_model_rules`, `visual_models_test`, `workshop_smoke_test`, the manual tests that read the changed views.

## Your files

`game/workshop/scripts/manual_diagram.gd`, `game/workshop/scripts/visual_models.gd` (only to share what the hall already does), `game/workshop/assets/` (lettering sheets, manual views written by tools), `game/workshop/tools/`, `game/workshop/tests/`, your handoff.

## At the end

Write `design/game/handoff/swarm/PW3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
