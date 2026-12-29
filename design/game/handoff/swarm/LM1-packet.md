# LM1: the left leg's front thigh plate as the user accepted it, and its stand

You are LM1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/LM1/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(You replace nobody: there is no checkpoint commit.) The front thigh plate LG-200 is about to become a playable part. In the running game it no longer looks like what the user accepted.

**Pictures**
- Approved sheets: `design/legs/images/lg01-assembled-v3.jpg`, `lg01-armor-v3.jpg`: one calm, plain, faceted face with two dark strips and a red label.
- **Accepted by the user on 20 December, round 7:** `models/leg-3d02/output/detail/round-7/front.jpg`, `hero.jpg`. This is the target.
- In the game now: `$SWARM_SCRATCH/LM1/round-7-and-game.jpg` (bottom right), `front-plate-on.png`, `front-plate-stand.png`.

**What is wrong:** three heavy black grooves across the face, a framed panel under them, lumpy facets at the shoulders, black specks. The orange corner is not missing: it belongs to the side plate LG-210.

1. **Find out where grooves and frame come from** before you change anything: the `.blend`, a later round (the hip cylinder reliefs of 21 December, rounds 12 and 13, the triangle pass), the export, a decal or the game's own finish. Render `game/workshop/assets/robot-look/thigh-armour-left.glb` alone to know. Then say whether other leg plates in the game have them too; change those only if they come from the same single cause, and name each.
2. **Give the plate round 7's face back.** Keep outline, thickness, inside, holes, wells, seats and the room for the hip's cylinders (`thigh_relief_fix.py`, `fit.py`): the bolts and the ride past the hip are proven in the game. The reliefs at the shoulders stay, as crisp flat facets instead of lumps. Colour and wear like the plates beside it.
3. Export the way the notes say (`models/leg-3d02/NOTES.md`: search, don't read it whole), run the fit checks, then `python3 game/workshop/tools/run_regressions.py --only leg_armour_test test_visual_model_rules visual_models_test` and what `design/game/handoff/swarm/L8-handoff.md` names under "To regenerate".
4. **The stand** in the Foot Bay at (24.0, 7.3): the 3 m plate is perched on two 20 cm grey blocks and turns its bare inside to the player. Make a low steel cradle that grips the plate's lower edge and leans it safely, in the make of `models/workshop/output/ring_stand.jpg`, bolted to the floor rail that is there. Same footprint and height, nothing new to bump into, the crane's lift straight up stays free. Turning the plate so that its face looks into the hall is right only if the crane's proven way (`L8-handoff.md`) stays exactly as it is; otherwise leave it and say so.
5. One sheet: approved sheet, round 7, your plate from the same angle, the plate on its stand as the player sees it.

## Your files

`models/leg-3d02/`, `models/workshop/`, `game/workshop/assets/`, `game/workshop/tools/`, `game/workshop/scripts/` (only to draw the stand) and your handoff.

## At the end

Write `design/game/handoff/swarm/LM1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
