# AM27: the left hand beside its picture

You are AM27, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/AM27/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(You follow AM25, which finished cleanly: read `design/game/handoff/swarm/AM25-handoff.md` first. There is no checkpoint commit.) Picture: `design/arms/images/arm-mix.jpg`, the HAND detail and the hands in HERO, SIDE and BACK. The coordinator looked at `models/arms/output/hand-poses.jpg` beside it. **Right:** wrist plate, orange bar, dark fingertips, dark knuckles, the calm plates. **Not yet:**

1. **The fingers look glued together.** In the picture a dark gap about a fifth as wide as a plate runs between neighbours, and each ivory plate is narrower than the dark finger it sits on, so a dark edge shows on both sides. Our gaps are about half of that. Make the finger plates and covers narrower on both sides, with the picture's larger bevels at their corners. The joints, screws, pads and the spacing of the fingers stay. The plates' screws keep their seats and at least the wall the checks ask for; if a screw stands in the way, say which and by how much.
2. **The screws of the picture.** The wrist plate has four big round recessed screws with a dark ring in its corners, the orange bar one at each end, each finger plate four small dark dots. On our plate they are pin pricks. Make them read from three metres. If the player's own screws belong there, show the sheet with them in.
3. **Open mechanics between the plates:** in the picture the knuckles are dark, closed and smooth. Look from the back of the hand, where the picture looks from: what shows through at the knuckle row and at the wrist plate's edge? Close it only with what the design already has there (dark covers, boots). No new parts; list what stays open and why.
4. **The thumb's lower drive plate AR-541@1b** has no support while it is fitted. Find the smallest cure that a player would understand: another order on the page, or a rest that the bench already has (`git show swarm/A11:design/game/rig-redesign/` for the hand bench). Then the full sweep again.
5. **The comparison:** the comparison tool of `swarm/AR-form` (see `design/arms/parts/form-notes.md` there, read by `git show`) has the picture's own cameras. Make one sheet: HAND with the fingers spread and bent as painted, HERO, SIDE and BACK with the fist, picture and ours side by side at the same size, light ground. The fist from below isn't wanted.

## Your files

`models/arms/` (hand runs only), `design/arms/parts/finger*`, `thumb*`, `palm*`, `hand*`, `design/arms/model-briefs/13*` to `18*` and your handoff. Leave `whole.csv`, `whole-stock.csv` and `groups.csv` alone: another lead has them; list what must change there.

## At the end

Write `design/game/handoff/swarm/AM27-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
