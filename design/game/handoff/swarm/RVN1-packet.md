# RVN1: review: the neck's walls, and the neck onto the chest

You are RVN1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/RVN1/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

You review two stages on `swarm/CP6-s8`: "Neck walls" (`chest_neck_walls`) and "Neck on" (`chest_neck_on`). You didn't build them. Change nothing in the game; write only your report. The neck box below them is reviewed and on its way into main. Play first, read `NW1-handoff.md` and `CP6-handoff.md` only afterwards.

1. **Play both stages from their start to their end as a first-time player**, by real input, at 1280x720 and a standing player: what is asked, what glows, where the arrow leads, whether part, place and control can be seen and reached from where the player really stands, and whether the walk between stations works without being placed there. Nothing supplied within a stage. NW1 staged the walks between stations: that is the gap to close.
2. **The three old faults:** hands full of washers or screws on the floor at "Foot on"; the chest lift while the crane still holds the unfastened foot or neck, and the crane while they are fastened; save, quit and load halfway through turning the foot. Gone, or still there?
3. **Shared rules NW1 changed:** the way back to the crane's deck for high fasteners, the chest lift waiting for every seated load, saved lift progress. Play one page each of three older crane-and-lift jobs in the chest (a rib, the shoulder beam, the top frame) and look whether the arrow or the lift now does something wrong there. Low fasteners must not send anybody to the teleporter.
4. **Texts** new in these stages: error words from `error-words.md`, short, with a name; no text that a light already says.
5. **Trolley on the trestles' south side** blocks the pickup: does "Move the parts trolley" tell the player enough, and does the way out work?

No more than this; GitHub runs the full routine. One Godot at a time.

Report: at most one page: findings split into "blocks the merge" and "can follow", with stage, row, what the player sees, how to reproduce, remedy; then one line for each stage: merge, merge after fixes, or don't merge.

## Your files

only `design/game/handoff/swarm/RVN1-handoff.md`.

## At the end

Write `design/game/handoff/swarm/RVN1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
