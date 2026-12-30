# CS5: the shoulder cup's findings, and its place on the newest neck

You are CS5, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/CS5/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

RVC1 says merge, with four points (`RVC1-handoff.md`). All four now, one commit each, each with a check that fails without it:

1. **Rim screws:** the eighth screw takes no more turning once it is home; a leftover travel is cleared at loading. Look whether the other round trips by hand (ring nut, booster covers' "Last spin", wheels) count on past their end in the same way: same rule, same place in the code.
2. **Petals:** "Step back" that points into a shelf: the refusal names what stands in the way, and the place's cue shows the clear east approach, not the west one where lowering hits the trestles.
3. **Release after three of four screws** says "One more screw" (shared words) for saddle and cup.
4. **The low crouch:** no part's name in `player_controller.gd`. Make it a property of a place in the data: "look under here" with its point, the eye's height and its reach, on the page or station that needs it. It works only while a page of that place still has open work under the edge: after the fourth screw, and on other work, the player crouches as everywhere. Coming and going stays smooth.
5. Then **the neck's newest state:** if `$SWARM_SCRATCH/NW4/ready.txt` exists, merge that commit, else `$SWARM_SCRATCH/NW3/ready.txt`, and look again before you finish. That lane changes saving during crane turns (no save is ever refused, a wrong value is put right at loading) and the way back to the crane's deck: your saddle and cup trips take the same rules. **The history of that branch was rewritten: take only the commits those files name, nothing older.** Regenerated files are regenerated.
6. The cup's own cases, both shelf aims, `chest_neck_*`, picker, objectives, completion, manual order, guidance, saves and teleport by name, `runner_contracts`, smoke; `swarm-check-private.py origin/main..HEAD` says "flagged 0".

No new pages. Final commit to `$SWARM_SCRATCH/CS5/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` and `.github/` only through the merge.

## At the end

Write `design/game/handoff/swarm/CS5-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
