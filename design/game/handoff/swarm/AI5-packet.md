# AI5: what the arm mast's review found

You are AI5, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AI5/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

There is no checkpoint commit. The stage "Arm mast" plays from start to end and is green on GitHub (`fa64c1a4`). A fresh reviewer played it and says: merge after four fixes. The report lies beside this page, `RVA1-handoff.md`; its runs are in `$SWARM_SCRATCH/RVA1/`. Your start is `AI4-handoff.md`.

**First** merge `main` (`1b9c56ef`: the cockpit mounts came in) and regenerate the shared files with their tools. Then, in this order, a commit each:

1. **The two tools cross the player** (report, 1). Catcher and draw screw rise through the place where the player stands and looks up. Give them a way that stays clear of the player's body from every place the control can be held from; if a stance is the problem, move the stance the grip leads to, not the player by force. The sweep that proves it becomes part of the stage's own checks, for every tool and frame that moves under the player's hand, not only for these two.
2. **Full hands still haul** (report, 2). One rule for the whole mast: what needs both hands is refused with "Hands full" while a part or tool is held, asked in one place (`action_error` or the kit's own question) instead of control by control. Look how the hip rig and the core's machines ask it, and test chain, jaws, wheels, pump, shoes and pins each with a part in the hands.
3. **The light points at the wrong thing** (report, 3). When the hand bench stands in the cart's way, the bench has to glow with its way back, until it is parked, also after loading. In general: whenever a control the light points at would refuse, the light belongs on what clears the refusal. Check that for all 36 rows with every refusal `action_error` can give.
4. **The direction isn't shown before the hand moves** (report, 4), rows 3, 7, 9, 10, 14, 16. The game has its own sign for that: the row of teal chevrons on the cockpit mount's pull ring (`arrows` in `mount_latch.gd`), and curved ones where something is wound (`nut_wind.gd`, the ratchets). Use the same means for chain, pump, press wheel, elbow wheel: chevrons on the thing itself in the direction it has to go next, turning round when the direction turns round, gone while it is done right. No new text for it, except that the held chain's prompt names its key like the cart's does. The chain keeps its verb "Haul", the user knows it.
5. **Two faults in the picture** (`$SWARM_SCRATCH/AI5look/zoom.jpg` and `sheet.jpg`):
   a. two black hose ends stick out into the air at the right jaw's arm, beside the ring. Every hose ends in a union or a hole, at rest and in every pose, or it isn't there.
   b. bores, rings, small covers and the round flange of elbow and forearm look black and purple. In the files these are `K.Steel` and `K.Chrome` with raw values (`arms_elbow_forged.glb`, `arms_elbow_simple.glb`, `arms_frame.glb`); the mast's scripts load them without the finish all other robot parts get (`robot_kit_finish.gd`, see how `visual_models.gd` and `core_parts.gd` use it). Load them the same way, so that steel is bright and bronze is bronze. Look at the result yourself in a Blender render of the same files if the headless game can't show it, and say so.
6. **Small ones:** the cart's way back says "Pull", the catcher "Lift". One reload in place stuck at 5.147 (report, last page but one): find out why, or prove that it can't happen to a player.

Not now: a second grip on the cart (one bar stays), gear alignment and the axle's flush light, the real upper bone, hands and oil. The floor's moves wait for the user; don't touch them.

Run by name all `arm_*` input tests, the forearm tests, `hand_bench_input_test`, the trolley's cases, `stage_contract_test`, `save_roundtrip_test`, `workshop_smoke_test`, `test_review_rules`, `manual_walk_test`, `manual_order_test` and your new ones. List new or changed player text in the playtest checklist. The coordinator pushes, runs GitHub and has the pictures drawn again; add a look place for the direction chevrons at the chain and at the press wheel.

## Your files

`game/workshop/`, `design/game/rig-redesign/mast_cart.md`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions), `design/game/handoff/swarm/`, and through merging main whatever it brings.

## At the end

Write `design/game/handoff/swarm/AI5-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
