# AL5: the elbow closed, its first bend, and the two rams

You are AL5, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/AL5/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You continue AL1 to AL4's lane. This worktree is now on `swarm/arm-elbow2`, one step beyond `swarm/arm-elbow` (`d55488a89`), which RVE1 reviews at the same time; don't touch that branch. `AL4-handoff.md` says what stands; `AL1-packet.md` holds the reading list and the rules, all still valid (reserve 20%). Your rows are 125 to 173 of `whole.csv`. Read `design/arms/parts/` for the elbow and the rams, and `design/game/rig-redesign/mast.md` first.

**First, one small commit for pictures** (nothing else in it): places in `look_places.json` for `arm_elbow` and `arm_frame`, in the manner of the ring's: `elbow-plate`, `elbow-gears`, `frame-rails`, `frame-bridge`, `frame-done`, all from the player's eye. Hash alone into `$SWARM_SCRATCH/AL5/pictures-commit.txt`.

**Then two stages of their own**, each playable, tested, committed in slices:
1. "Elbow joint" (`arm_joint`), rows 125 to 137: rolling gears, link bushes, side links, line guides, the axle press, thrust faces, drums, nuts; the locked deck takes the drums; then **the first bend**: the player turns the crank and the forearm swings up, links at half speed, gears rolling on gears. This is the set piece of the whole elbow: slow, heavy, seen from the crank from start to end. Then caps, supports away, arm lowered.
2. "Elbow rams" (`arm_rams`), rows 138 to 173: the first ram from single pieces on the bench (piston and rod, wear bands, barrel, the glide of the piston in its bore, heads, packings, tie rods, nuts, rod eye, ports), slung and hung; the second one can be taken finished, as with the motors, or built. Then the four pins, and both rams move with the elbow.

**Vary what the hands do**, the user's rule; no row of eight identical clicks where one gesture can stand for the run. **Weight**: the user found an earlier ram "not weighty, unintuitive": make the glide of the piston and the first bend feel their mass by pace and by what they need, not by text.

RVE1's report appears as `$SWARM_SCRATCH/reports/RVE1-handoff.md`: fix what blocks in one commit of its own that touches nothing of your new stages and write its hash into `$SWARM_SCRATCH/AL5/elbow-fix-commit.txt`. If it isn't there when you are ready to finish, leave it.

Stop at a clean slice when time or context runs out. In the handoff: which slice is done, what the player sees at its end, the exact next page.

## Your files

files under `game/workshop/`, `design/arms/` (only corrections found while building), `models/arms/` (only bench tools the design names), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/AL5-handoff.md`.

## At the end

Write `design/game/handoff/swarm/AL5-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
