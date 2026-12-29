# HB1: the hand bench in the game, empty

You are HB1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/HB1/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(You replace nobody: there is no checkpoint commit. This is game integration, in Godot 4.7.2 GDScript. Read these two sections of `AGENTS.md` although the rules below say to skip its skills: "Player-facing text" and "Routine verification"; and `game/workshop/tests/TESTING.md`.) The robot's hand is built on the hanging arm. For that a bench on two floor rails is pushed in under the wrist: the hand bench. All its models are finished and accepted by eye. Nothing of it is in the game yet. Your branch starts from the arm mast's (`swarm/AI1`), where the mast, its cart and the first bone work by real input in the stage `arm_mast`.

**Take the files first,** by path and in one commit, without merging that branch: `git checkout 1a834008 -- models/rigs/hand-bench design/game/rig-redesign`; where this branch has corrections of its own in `design/game/rig-redesign/mast*.md`, keep them. The GLBs then go beside the mast's, as `game/workshop/assets/rig-kit/arm-mast/` shows. Read `models/rigs/hand-bench/integration.md` (nodes, pivots, travels, order), `design/game/rig-redesign/hand_cart.md` (the bench), `finger_post.md`, `lifting_head.md`, `hand_holders.md` for the controls you build, `language.md` (the rigs' rules), and the two handoffs `design/game/handoff/swarm/AI1-handoff.md` and `AI2-handoff.md` (what worked in the hand and what didn't). How it must look: `models/rigs/hand-bench/output/together.jpg`.

**Where it exists.** Only in the stage `arm_mast`, in the mast's own frame, opposite the mast. The open game and every other stage stay exactly as they are: prove it with the layout and stage cases. Another lead goes on in `arm_mast.gd`, `arm_mast_cart.gd` and `arm_mast_guidance.gd` at the same time on another branch: **change nothing in those three but a call where it can't be helped**, and put the bench in script files of its own. If the cart's guided route or its turning space meets the bench's rails, say so with numbers and leave the route alone.

**This slice, the empty bench by real input:**
1. Rails, mat, bench, covers with slots, under frame, side arms, front post, finger post, lifting head: standing as in the picture, collision the player can't walk through or get stuck in, one surface per node like the other rigs. Spare chain that the machine hides is hidden here too.
2. **The push bar:** hold E and walk; the bench rolls on its rails between its two places, wheels turning, brakes off while held, latch dropping into its socket at both ends. Use `walk_cart.gd`, which the parts trolley and the arm cart share: no second copy. It stops at an obstruction and at the player.
3. **The thumb post's lift, the side arms, the front post aside, the finger post's row and beam, the bridge along its track, the lifting head up and down:** each by the control its page gives it, with its real travel, its stops and its lock, empty. Reuse the rig kit's classes. Where two controls would be the same gesture side by side, keep the page's.
4. **Order and refusals:** the bench doesn't leave while a holder is up or the bridge is over the hand: refuse on the control's prompt in two to four words ("Lower the thumb post"). Nothing refuses in silence.
5. Every control must be aimable from where the player stands or kneels (`can_see(from=)`), lit when it is the next thing to do only once there is work for it (not in this slice), and its prompt is a name plus one action.
6. **Save and load:** bench half way, holders half way, bridge over the middle.
7. One real-input test, `hand_bench_input_test`, from the stage's start, under 60 seconds, classified in `test_inventory.py`. Look places in `look_places.json`: `hand-bench` (whole, from the picture's side), `hand-bench-in` (bench under the wrist's place at the mast), `hand-bench-posts` (finger post and lifting head at eye height). Check their cameras headless.
No manual pages, no hand parts, no lamps in this slice. Write in the handoff what the next slice needs (palm, page by page) and which rules of the design turned out not to work in the hand.

Run cases by name only (`run_regressions.py --only ...`), one Godot at a time, headless. The coordinator pushes and has the full run and the pictures made on GitHub.

## Your files

`game/workshop/` (not `arm_mast.gd`, `arm_mast_cart.gd`, `arm_mast_guidance.gd` beyond a call), `models/rigs/hand-bench/` (only what the export for the game needs), `design/game/rig-redesign/` (step 1, and corrections found in the game) and your handoff.

## At the end

Write `design/game/handoff/swarm/HB1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
