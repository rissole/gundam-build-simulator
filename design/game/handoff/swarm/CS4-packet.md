# CS4: the shoulder cup, up to its finished pages

You are CS4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/CS4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

You go on with the shoulder cup: `CS3-handoff.md` has the state (pages 1 to 4 of 12). Both arms hang from this cup, so it is the chest's next step.

**Decided:** the cup comes after "Neck on" in the build: by then the finished neck stands on the chest and the one pair of chest trestles is free for the rim. No second pair, no other place. The right joint stays on the socket stand. The chapter starts from the end of "Neck on"; until this chapter is complete it stays out of the picker (as "Head arms" does), so that main stays closed at every merge.

1. **Merge `6d071be04`** (`swarm/CP6-s8`: main 65 plus Neck walls and Neck on, reviewed). Generated files are regenerated; `git show swarm/JT1:game/workshop/tools/join_branch.py` and its two companions, copied to scratch, help. Shoulder motor and joint are in main in their newer state: main's side wins there. Check that the trestles are really free and empty at the chapter's start, and what else now stands around them.
2. Your handoff's point 1: the open evidence for the rim and the petals (full meshes, a real walk between the stations, saves on the way).
3. **Pages 5 to 12** as `sockets.md` has them: box round the motor, junction, leads, brake, saddle by crane, the cup by its crown eye with the four M20s from inside before the hook lets go. The usual rules: every page asks for one thing; part, place and control glow and can be seen from where the player stands; a load stays on its hook until it holds itself; error words from `error-words.md`; no text that a light already says. Accepted equipment stays as it is.
4. Stock: every kind has one place, near its use; limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24).
5. Pictures as software projections beside the approved cup, places for real ones in `look_places.json`, checklist entries with stage, step and question.

Commit after each page with its input check; heavy cases under 90 s on this Mac. If you run out of room, stop at a finished page and write the handoff. Final commit to `$SWARM_SCRATCH/CS4/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are), `.github/` only through the merge.

## At the end

Write `design/game/handoff/swarm/CS4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
