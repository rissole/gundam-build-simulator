# RVC1: review: the shoulder cup

You are RVC1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/RVC1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

You review "Shoulder cup" (`chest_cup`, twelve pages) on `swarm/chest-sockets`. You didn't build it. Change nothing in the game; write only your report. Play first; read `CS4-handoff.md` and `sockets.md` only afterwards.

1. **Play the chapter from its stage start to its end as a first-time player** by real input at 1280x720, walking between the stations, nothing supplied within it: what is asked, what glows, where the arrow leads, whether part, place and control can be seen and reached from where the player really stands. Above all: the two box screws from below the plate; the arm cable and the junction from the open side; the saddle on the crane until its four screws hold; the wheel's 1 3/4 turns; the cup's sideways landing; the four screws up inside the bowl.
2. **Safety of the loads:** at each page with a hook, can the player let go, turn, lift or walk away with something not yet fastened? Save, quit and load with a load in the air and halfway through the wheel's turn. A save may never be refused.
3. **Shared code changed since `ccf1c3470`:** the lower crouch beside the bowl (`player_controller.gd`, written for this one part), targeting, hoist and wheel. Judge the crouch: does the view jump when walking in and out, does it clip into the rig, does another build beside the stand change? Is there other work in the game under a low edge that would need the same (look for places at 0.5 to 0.9 m, seen from below)? Name them.
4. **Where things stand:** the rim on the trestles beside the chest lift, the box plates' new shelves, the fork stand turned with the cup on it: is there a way round for the player and for the floor hoist?
5. **Texts:** short, with a name, words from `error-words.md`, nothing a light already says.

One Godot at a time; no full routine. The neck stages below it are being repaired elsewhere: a save refused in the middle of a crane turn and a missing way back to the crane's deck on the legs are known.

Report: at most one page: findings split into "blocks the merge" and "can follow", with step, what the player sees, how to reproduce, remedy; then: merge, merge after fixes, or don't merge.

## Your files

only `design/game/handoff/swarm/RVC1-handoff.md`.

## At the end

Write `design/game/handoff/swarm/RVC1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
