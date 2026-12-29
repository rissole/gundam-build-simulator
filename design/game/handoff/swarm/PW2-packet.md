# PW2: the waist's small pictures

You are PW2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/PW2/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(PW1 finished; there is no checkpoint commit.) The waist's 27 parts have real models in the game now (`game/workshop/assets/robot-look/hip-waist.glb`, registered in `visual-models.json`), accepted by eye. Their small pictures on drawers, shelf cards, hotbar and in the panel (`game/workshop/assets/part-images/pv-3*.svg`, `pv-40*`, `pv-p40120*`) still show the old grey blocks.

1. Find out how the hip's part images are made today (`game/workshop/tools/render_part_images.py` and whatever else writes `part-images/pv-*`), and which numbers of the whole game still show a blockout although the game draws a model for them: list them, by comparing each kind's image source with `visual-models.json`, the foot, leg, core, chest and booster models. Fix it as a rule, not for this list: a kind that has a model gets its picture from that model, seen from an angle where the part can be told from its neighbours.
2. The kit colour `K.Machined` in that tool (`dcdad3`) and any other that differs from `game/workshop/scripts/robot_kit_finish.gd`: read them from there, or test that both agree.
3. Redraw with the tools, import headless, commit the images and their `.import` files. Images that don't belong to the change must come out byte for byte as before; say which changed and why.
4. The page pictures in the manual (`manual_diagram.gd` draws them live) for the waist's pages: check headless that they use the models and that the framed part is the one the page is about (`tools/` has checks for it).
5. Montage for the check by eye, 1600 px: every changed image, old beside new, in `$SWARM_SCRATCH/PW2/changed.jpg`.

Run `test_visual_model_rules`, `visual_models_test`, the part image and lettering checks and `workshop_smoke_test` by name.

## Your files

`game/workshop/assets/part-images/`, `game/workshop/tools/render_part_images.py` and the tools and tests that go with part images, cards and lettering, your handoff.

## At the end

Write `design/game/handoff/swarm/PW2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
