# AM25: the hand's closing round

You are AM25, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/AM25/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

Picture: HAND and LEFT ARM in `design/arms/images/arm-mix.jpg`, chosen by the user. State and traps: `design/game/handoff/swarm/AM24-handoff.md`; how a run is judged: `AM19-handoff.md`. Its job `trial2.sh` was stopped half way: nothing of it counts, and the worktree is clean.

1. **Plates:** `swarm/AR-28a` (`88332764`), the coordinator finds them right by eye. Merge, run the round and `accept.py arms_hand_armour 400`. **Covers:** `swarm/AR-28b`, "Modelled by Astra". Merge, judge beside the picture (calm, no dashed dark line; look first where 563's side bevel turns onto its upper slope), round, `accept.py arms_finger_armour 300`.
2. Ask run 18's acceptance again. The wrist plate's round with the two moved screws rewrites `arms_palm_plate`: look at 621 and 623, `accept.py arms_palm_plate 900`, commit.
3. **The knuckles go dark.** The bronze quadrants show as orange strips between the covers at every joint; in the picture the joints are dark. Give them the finger frames' dark metal, here and in the design's tables. Teeth and shape stay.
4. **Closing round:** `$SWARM_SCRATCH/AM24/view.py` puts all finished models together in any pose (never run; the picture's angles are in `AM22/w2.json`). Take it into `models/arms/src/`. The open hand and the fist, each beside the picture. Fist: fingers 66, 84, 84, thumb 49, 2, 70.
5. `models/arms/src/hand_sweeps.py` with all nine .blend files: every joint through its travel, and all five digits closing at once with the plates on. Never run. Cure real clashes in the models; the design's numbers stay.
6. A full round each of 14a and 14b on this base; triangles and file sizes of the whole hand.
7. One sheet for the user: picture, open hand, fist. No text on it but names of the views.

## Your files

`models/arms/`, `design/arms/parts/finger*`, `thumb*`, `palm*`, `hand*`, `design/arms/model-briefs/1[3-8]*` and your handoff.

## At the end

Write `design/game/handoff/swarm/AM25-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
