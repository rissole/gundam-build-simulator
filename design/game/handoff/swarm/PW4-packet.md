# PW4: what the review of the waist and the manual found

You are PW4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/PW4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(PW1 to PW3 finished; there is no checkpoint commit.) A fresh reviewer went through this branch: verdict "merge after fixes". The report is `$SWARM_SCRATCH/reports/RVP1-handoff.md`; read it whole. Main (batch 48, new booster parts) is merged in; `lettering/booster_engines.png` is main's version there and has to be drawn again.

Fix, each with a check that fails before and passes after:

1. **Bolts that vanish.** The baseplate's 12 bolts and washers (PV-H24080) sink 32 mm into the new plate PV-103, in the hall and in the drawing: the player fits them and sees nothing. Heads and washers sit on the plate's real face (or in counterbores that show them), in the hall, in the ghost and in the picture. Then the same question for every fastener of hip, waist and leg, as a rule: a fastener's seat lies on the face of the model that is really shown. List what else was sunk or floating and put it right in the recipe (`author_hip_build.py`, `author_leg_*.py`), not piece by piece in the data.
2. **Fasteners hidden in the drawings:** 44 pieces on eight pages (front calf stays, kneecap bracket, thigh stays, service block, both socket caps, rear centre skirt, baseplate). Turn each view to its fastening side or split the figure. `manual_diagram_models_test` measures visible pixels or an honest substitute (nearest triangle, as the reviewer did in `zz_depth`), for unregistered hardware too, not only boxes; and it prints its PASS line with the count.
3. **Collision that fits the new shapes:** round the bearing on its rack the player is stopped 415 mm before the ring; the yoke's fork enters the player by 129 mm. Give bearing, yoke and cradle bodies that follow the visible shape (ring, forks, frame), on the rack, on the hook and on the rig. Repeat the reviewer's walks and the crane's sweeps.
4. **A glow in the shape of the part:** `manual_placement_guidance.gd` and `targeting.gd` still draw the old block's outline as ghost and glow for registered parts (a box for the pinion). They use the same shape as the hall, as the drawings do now. Check foot, hip, leg and plates.
5. **Every registered kind gets its picture,** whatever its file ending (`tools/card_sources.gd:58-61`, `render_part_images.py`): registered models win over the separate source lists. The reviewer's invented kind is the test.
6. **GitHub's runner has no Pillow** and gets none: a drawn PNG's bytes depend on the library's version. `render_part_images.py --check` and the generators that call it compare a fingerprint of what the picture is made from (mesh data, finish, view, tool version), written beside the pictures when they are drawn; the pixels are only compared when a flag asks for it. The check runs with the plain Python of the runner. Try it with an interpreter that can't import PIL.

Magnets: they overlapped the old blocks too; correct the lifting heights of bearing, yoke and cradle only if it's one number each in the recipe, otherwise write it down.

Accepted shapes stay as they are; if a seat has to move, the bolt moves, not the plate. Regenerate with the tools, import headless. Run by name everything `run_review.py` names for your diff that is a routine case, one at a time, and the waist's, hip's and leg's input tests. The coordinator pushes and starts the full runs.

## Your files

`game/workshop/`, your handoff.

## At the end

Write `design/game/handoff/swarm/PW4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
