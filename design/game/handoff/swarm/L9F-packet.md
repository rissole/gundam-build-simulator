# L9F: "Crouch" only where crouching is the way

You are L9F, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/L9F/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit and no lead before you here. This is game code, Godot 4.7.2 GDScript. Read in `AGENTS.md` "Player-facing text" and "Routine verification".) The branch adds the front thigh plate; everything on it is reviewed and green except what follows. The reviewer's probes and logs are in `$SWARM_SCRATCH/RV-L8b/` (`walk.gd`, `crouch.gd`, `obey.gd`, `words.gd`, `run.sh`): read them, copy what you need, don't trust them blindly.

1. **Must-fix: `targeting.gd` `crouch_first`.** It turns "Get closer" into "Crouch" whenever crouching on this very spot would reach. So at low drawers and shelves all over the hall a player who walks up is told to crouch for a moment, and one who stops at 1.9 to 2.3 m stays with it, though one step forward, standing, gives E. (27 of 66 sampled places in `left_leg_dock`; also low rig controls.) C is a toggle, so the player ends up crouched for nothing.
   - The rule: "Crouch" only when no nearer place the player can walk to, standing, reaches and sees the point. "Get closer" stays when a step forward does it. For a blocked view the same: crouch only if stepping forward or to the side a little doesn't do it standing; keep that cheap and simple.
   - `work_stands.gd` `_walks_to` already knows whether one can walk straight to a spot and stand there on the same floor. Share it; don't write a second one. It has to stop at the edge of a deck: at the plate's holes on the gantry leaf "Crouch" must stay (STEP 24, all low holes; the reviewer walked to the leaf's edge at all eight).
   - It runs only when a refusal is about to be shown, as now, and never every frame for a target that isn't refused.
   - It must not say "Crouch" where C does something else: ropes (done), and the crane platform and work platforms, where C lowers. The reviewer never met that case but found no guard for it either: add the guard, if the player is on a ride.
2. **A test that would have caught it:** in the case that covers the crouch words now, walk by real input towards three low drawers and one low rig control: the prompt goes from "Get closer" to its action without "Crouch" in between; and the low plate holes still say "Crouch" at the leaf's edge and turn green once crouched. Then sample every sixth stocked place as the reviewer did and give the count before and after in the handoff.
3. **Small ones while you're there:**
   - The right leg's slot shows the left leg's name: a spare screw at a right-leg hole reads "Structural left leg first" (`game/workshop/assets/robot-definitions.json`, about line 6195; find the author script that writes it, if there is one, and mend it there).
   - With the magnets on at the stand and the lower gantry shut, the switch says "Put the load down" though the plate is standing (`crane_ride.gd`, about line 545). It should name what is in the way, in the words of `design/game/error-words.md`: probably "Open the lower gantry", the same as at the pickup.
   - The picture tool: `game/workshop/tests/kit/manual_walk.gd` about line 407 opens the platform's controls without boarding after `look_shots.gd` has put the player on the floor, so that a series with `front-plate-on` in it stops. Board first there.
4. Leave alone: the plate, brackets, braces and their models; the "Hands full" at a wrong bracket; steps opened before their turn.

**Tests by name:** the crouch case, `workshop_smoke_test`, `gantry_bracket_input_test`, `cue_left_leg_dock_1 cue_left_leg_dock_2 cue_left_leg_dock_3` (or how the dock's cue walks are called in `test_inventory.py`), `shelf_aim_test`, the ropes' and the crane ride's input cases, and what `run_regressions.py` names for the files you touched. The coordinator starts the full run on GitHub afterwards.

## Your files

`game/workshop/scripts/`, `game/workshop/tests/`, `game/workshop/tools/`, `game/workshop/assets/robot-definitions.json` and your handoff. Nothing under `models/`.

## At the end

Write `design/game/handoff/swarm/L9F-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
