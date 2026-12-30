# AL4: the elbow's upper half and the forearm frame on its cart

You are AL4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AL4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue AL1 to AL3's lane. This worktree is now on `swarm/arm-elbow`, one step beyond `swarm/arm-ring` (`f49a2fe3c`), which GitHub tests and RVR1 reviews at the same time; don't touch that branch. `AL3-handoff.md` says what stands; `AL1-packet.md` holds the reading list and the rules, all still valid (reserve 20%). Your rows are 91 to 124 of `whole.csv`. Read `design/arms/parts/` for the elbow, the frame and the lines, and `design/game/rig-redesign/mast.md` first.

**First, one small commit for the ring's pictures** (nothing else in it): five places in `game/workshop/tools/look_places.json` for the stage `arm_ring`, in the manner of the motors' places: `ring-post` (hollow post, stop block and gear from the player's view), `ring-walk` (the bar in its socket, halfway round, player's eye), `ring-poles` (sleeve with coils and rotor on the bench), `ring-drive` (drive meshed, box open), `ring-raised` (capped, 4.50 m, from the floor). Mind the names: `ring-shelf`, `ring-bed` and others belong to the boosters. In the same commit: the motors' dark tubes and the ring's drive show flat facets at arm's length; smooth the shading of round faces, keep edges sharp, change no measures. Write the commit's hash alone into `$SWARM_SCRATCH/AL4/pictures-commit.txt`.

**Then two stages of their own**, each playable, tested, committed:
1. "Elbow" (`arm_elbow`), rows 91 to 98: split pad up, roll plate, lower bone jacked up from below until its heads vanish in the pockets, tie screws, valve branch block, coil contacts, oil changeover, the fixed gears with their teeth down.
2. "Forearm frame" (`arm_frame`), rows 99 to 124: the frame built flat on its cart, from the eye and heel over rails, valve bridge, packings and sockets to the wrist seat, the cooler arms and the cooler's lips, with lines 5 to 9 where `whole.csv` puts them. It ends with the frame finished on the cart, ready to roll under the elbow (row 125 is the next lane's).

34 rows are a lot: stage 1 first and whole; then stage 2 in slices. **Vary what the hands do**, the user's rule: jack, press, snap, thread, drive home with a mallet, slide; no row of eight identical clicks where one gesture can stand for the run. Heavy pieces come by jib or cart as the design says.

RVR1's report appears as `$SWARM_SCRATCH/reports/RVR1-handoff.md`: fix what blocks in one commit of its own that touches nothing of the elbow and write its hash into `$SWARM_SCRATCH/AL4/ring-fix-commit.txt`. If it isn't there when you are ready to finish, leave it.

Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/arms/` (only corrections found while building), `models/arms/` (only bench tools the design names), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/AL4-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AL4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
