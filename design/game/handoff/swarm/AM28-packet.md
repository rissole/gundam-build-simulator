# AM28: the hand as solid as in its picture

You are AM28, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/AM28/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(You follow AM27, which finished cleanly: read `design/game/handoff/swarm/AM27-handoff.md` first. There is no checkpoint commit.) Approved picture: `design/arms/images/arm-mix.jpg`, all four views. Ours beside it: `models/arms/output/hand-poses.jpg`.

**The coordinator's verdict:** mechanism, finger covers, gaps, screws and orange bar are accepted. The hand as a whole isn't: the picture shows a heavy closed fist, ours shows a skeleton. Three things make the difference:

1. **The palm is open.** In BACK and HERO one looks through the palm frame into daylight. The picture has a solid dark body of large flat faces between wrist and knuckles, on the heel, both sides and the palm.
2. **The thumb is an open frame** with a post beside the hand. The picture's thumb grows out of a broad, faceted dark root and is as thick as the fingers, with a blunt, faceted tip.
3. **The back plate is a thin sheet.** The picture's is a thick block with a wide 45 degree bevel all round, deeper corners, and the bar under it as thick as the plate; in BACK one sees its full depth.

Also smaller: fingertips and the knuckles' dark sides are faceted and full in the picture, slim and square in ours; in HERO the fist closes tighter, with the thumb across it.

**First the form, then the parts.** This is how the head and the forearm came right:

1. `design/arms/parts/hand_form.py`: plain closed solids in the picture's proportions, over the real joints of the model, drawn from the four painting cameras beside the picture (`hand_compare.py`). At most three rounds; judge by eye which face is too big, thin or flat, and write the sizes down. Commit `design/arms/parts/hand-form.jpg`. Don't start on parts before this looks like the picture.
2. **Real covers, not filler.** Turn the form into dark forged or folded casings that a builder puts on: palm halves or heel, side and palm covers, the thumb's root and its two segments, thicker fingertips, a deep-bevelled back plate and bar. Each has seats on the present frame, real screws with driver access, and an order in which it goes on after wiring and testing, so that the mechanism stays the thing one builds and the covers close it at the end. Free numbers: AR-643 to AR-669. Use as few parts as the form allows, and existing hardware numbers.
3. **What has to stay free,** checked by the hand's own sweeps with the covers on: every finger and the thumb through their whole travel; the fist round the 80 mm tie bar; the glove (`git show swarm/RM1:design/game/rig-redesign/mast_glove.md`), the hand bench's posts and clamp (`git show swarm/A11:models/rigs/hand-bench/integration.md` if it's there, else `hand_cart.md` in that branch's `design/game/rig-redesign/`), and the wrist's boot. Where a clamp needs a flat that a cover hides, give the cover the flat; don't move the clamp.
4. Weights: say what the covers add and whether wrist drive and bench still carry it by their own figures. No limit changes; hollow the covers instead.
5. Update the pages of `palm`, `thumb` and `finger` and write briefs for the new models. Then model and export in the order palm, back plate and bar, thumb, tips, as far as you get; commit after each. The left hand only.

**The picture that decides:** `hand-poses.jpg` again, the four pairs, same cameras, same scale, the open hand and the closed fist.

## Your files

`models/arms/`, `design/arms/parts/` files whose names begin with `finger`, `thumb`, `palm` or `hand`, `design/arms/model-briefs/13` to `19` files and `hand.md`, and your handoff.

## At the end

Write `design/game/handoff/swarm/AM28-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
