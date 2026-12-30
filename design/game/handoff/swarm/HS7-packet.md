# HS7: the head's top: lifting beams to brow arms, pages 50 to 58

You are HS7, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HS7/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

The head's stand, frame and signal box are in main (merge 66). You go on where `HS4-handoff.md` stops: "Head arms" is built up to page 49 and hidden from players. This lane finishes that chapter so that it can be shown.

**Careful:** the branch's history was rewritten (a private path in three files of `models/rigs/head-bench`); the tip is `18856e143`. Never merge or cherry-pick an older commit of this branch.

1. **Merge `origin/main`.** Differs only in documents. Then the hidden pages up to 49 once whole by real input: do they still stand after the joins with neck, hand and engine?
2. **Pages 50 to 58** from `design/head/parts/build.csv` (Two lifting beams, Arches, Crest beam, Side beams, Front ribs and roof seats, Roof ledge, Set the top down, Ring posts, Brow arms). Models are there and accepted; missing or wrong ones go into the handoff, no bundling and no leaving out. The usual rules: one thing per page; part, place and control glow and can be seen from where the player stands; a load stays on its hook until it holds itself; vary the hand's work as the table's action column does; error words from `error-words.md`; no text that a light already says.
3. **"Set the top down"** is the chapter's moment: the whole top hangs from the bench's own hoist, the player sees it come down on the posts. Sweep the load at 100 poses with full meshes; the picture for it in `look_places.json`.
4. Stock: one place for each kind, near its use, with the limits (62 islands, 8 gaps, 10 with inserts, shelf aim 24). The 12 gaps at Head entry with the backpack's inserts are old: don't add one.
5. **Only when 58 is finished:** picker, chapter, stock and the way on to Range finder together; saves, objectives, completion, manual order; checklist entries with stage, step and question. Pictures as software projections beside `design/head`.

Commit after each page with its input check; heavy cases under 90 s on this Mac. If you run out of room, stop at a finished page with the chapter still hidden and write the handoff. If you write model files or pictures with Blender: no path of this Mac in them (`use_stamp` off; `python3 game/workshop/verification/tools/swarm-check-private.py origin/main..HEAD` says "flagged 0"). Final commit to `$SWARM_SCRATCH/HS7/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are), `.github/` only through the merge.

## At the end

Write `design/game/handoff/swarm/HS7-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
