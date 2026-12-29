# AI4: the arm mast reads clearly

You are AI4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AI4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(AI3 finished; its handoff `AI3-handoff.md` is your start. There is no checkpoint commit.) The cart's way and the forearm's trip work and are accepted. The coordinator has looked at the pictures of the running game: they lie in `$SWARM_SCRATCH/AI4/` (`sheet.jpg` and eight single pictures). Look at them yourself first. What's wrong, in this order:

1. **Green stays on.** `arm-forearm-hanging.png`: the finished upper bone, the ball and the forearm frame are bright green from top to bottom while nothing is asked of them. `arm-elbow-held.png`: all four elbow drums glow green while the arrow points at the cart's bar. `arm-bone-upright.png`: jaws and ball green, arrow at the bar. The player can't see what they built and has two lights at once. The game's language: one thing glows, the one the hand goes to next; green means "this works now" while aiming or in place, and goes out when the step is done. Find out how the hip rig, the core's machine and the leg engine end a step and do the same: after a load is held, everything has its own colours. The load itself never glows while a control is what's needed; an outline at most. Go through every state of `arm_mast_guidance.gd` and `arm_forearm.gd` (`_colour`, `Target.GLOW`) and write the table state, what glows, why. A test reads the materials in every state: nothing glows but the cue's own target.
2. **White castings on the upper bone** (`arm-bone-upright.png`): the small provisional pieces (ring, lugs, side plates, ears) are blown-out white. Give them the kit's finishes: machined steel on seats and bores, the bone's dark coat elsewhere.
3. **Loose hose ends** (`arm-mast-jaws.png`): right of the dome a black hose ends in two points in the air over a ring; on the left jaw's arm three hoses end in points behind their block. Every hose ends in a union or runs into a hole, at rest and in every pose of the jaws, or it isn't there.
4. **`arm-mast.png` shows a wall and a column.** The hand bench stands in front of it now. Find a free line of sight at eye height in the hall: the whole mast with its base fills two thirds of the picture's height and nothing covers more than an edge of it. Prove it with rays to top, head, base and both controls, not by feeling. `arm-cart-overhead.png` is turned 45 degrees; turn it so that the cart's way runs along the picture.
5. **The steps' text and panel.** The stage shows no panel yet in these pictures. Write down what the player reads at each of the rows a to j: a goal with a verb and the part's name, refusals of two to four words (`design/game/error-words.md`), nothing the light already says. Put the texts where the stage's other steps have them, so that Tab and M work; list them in `design/game/robot-workshop-playtest-checklist.md`.
6. **One go from start to end.** AI3 proved the pieces with later states supplied. One real-input test plays the approach, the docking, the lift, the elbow hold and the return without a jump, split over as many cases as it needs to stay under 60 seconds each, each starting from the state the one before really ended in (saved, not invented).
7. Check that the west glove at its new place (z -2.70) still lets the player see the fist from where they stand for the later fist trial (`models/rigs/hand-bench/integration.md`). If not, say where it should go; don't move it.

Keep the guided press return as it is. Don't build new arm parts: the finished models come with another branch.

Run by name the four `arm_*_input_test`, the forearm tests, `hand_bench_input_test`, `stage_contract_test`, `save_roundtrip_test`, `workshop_smoke_test` and your new ones. The coordinator pushes and has the pictures drawn again.

## Your files

`game/workshop/`, `design/game/rig-redesign/mast_cart.md`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions), your handoff.

## At the end

Write `design/game/handoff/swarm/AI4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
