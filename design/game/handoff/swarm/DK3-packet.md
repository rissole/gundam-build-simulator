# DK3: the cables' review, then the dock's rails

You are DK3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/DK3/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

RVK1 played "Core dock cables" from start to end: **merge after three fixes** (`$SWARM_SCRATCH/reports/RVK1-handoff.md`, pictures in `$SWARM_SCRATCH/RVK1/dock/`). `DK2-handoff.md` says where the cage stands.

1. **The hands, first:** on 33e1b15d1 one pixel of mouse travel finished a whole press, squeeze or slide ("The first plug", "Branches", both sleeves, both front plugs). DK2 may already have cured the division in `thread_wind.gd`. Prove it by real input for every linear command (pull, press, drive, slide, squeeze, across): a stroke takes a stroke; half a stroke stands half in; back, let go, save and load. The test measures travel against pixels, so that it can't come back; the cage's pages get the same check.
2. **"Front sockets":** the player learns here that the platform is moved: cue its control when the magnet can only be seen from the deck; finish one side through tightening before the other; test the way there from where the platform is parked, past the back of the heavy module rig and clear of the pit.
3. **"Neck cable":** the visible end of the cable is what the player holds, from the first moment; length is fed from below, nothing stretches; the cue stays on the tip; the last collar turn is checked again as the slack goes.
4. The two "can follow" points: the drawer's arrow leads through the cross-aisle; "Screw the collar up"; the later plugs come as a group of three from the pocket.
5. The cage (pages 9 to 17) is finished. Its rods, bows, hang and cue cases 2, 4, 8 and 9 run over 100 s of GitHub's time: split them, no check lost. Commit everything up to here; write it to `$SWARM_SCRATCH/DK3/cables.txt`: this is what goes into main first, while you go on.
6. **Stage "Core dock rails", pages 18 to 28** of `design/torso/chest/parts/dock.md`: rail chairs, rails and lips on the bench, rails in, contacts, shutter, nose arms, nose socket, the round gauge and tightening by it, wear strips. "Shutter" and "The round gauge" are the two to get right: push with the thumb, the eye opens; the gauge drags, the rails shift, it runs free. The same rules and tests as in `DK2-packet.md`; places first for kinds without one; open in the picker only when page 28 is finished. The user wants the chest on the robot next: no polish beyond the rules.

`swarm-check-private.py origin/main..HEAD` says "flagged 0". Commit after each page; stop at a finished page if you run out of room (21, 25 or 28). Final commit to `$SWARM_SCRATCH/DK3/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/DK3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
