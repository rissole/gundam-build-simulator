# DK2: the core dock's cage: pages 9 to 17

You are DK2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/DK2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

"Core dock cables" (pages 1 to 8) is finished and in review elsewhere. Now the cage: pages 9 to 17 of `design/torso/chest/parts/dock.md`. `DK1-handoff.md` is your start: its drafts for pages 9 to 13 are in `tools/chest_cage.py`, dormant, and its "Next steps" name what is unproven. `CP6-handoff.md` explains the builders.

1. **First, in a commit of its own (it belongs to the cables):** `test_chest_parts.py` must be green for the right reason. The lead's answer to your question: yes, the empty way of the neck cable is checked with everything standing that stands before page 1, and the laid cable's fit is checked separately. A flexible length gets a check that fits it (its laid path against the full meshes), not the rigid six directions. Write this commit to `$SWARM_SCRATCH/DK2/cables.txt`.
2. **Pages 9 to 13:** shoes, cradles, bows, tie rods, spacers. Test the cradles' pickup, the rear fork's way in, the pin's hold and the crane's way home by real input before you polish anything.
3. **Pages 14 to 16, the rear ring on the bench:** the stands' gap is 1.374 m, the ring 1.1 m wide. Use what the workshop already has before you add a bridge; an added bearer belongs to the existing stands and needs no new area. If the look of accepted equipment would change, take the other way.
4. **Page 17, "Hang the ring":** the chapter's payoff: ring in from behind over four rods, held until the nuts hold it, then the cage goes tight, seen and felt. Check the coplanar contacts the handoff names (CH-158 on CH-134, bows on CH-129).
5. A different movement of the hand per page, as the table says; what repeats goes quicker the second time. One thing per page; part, place and control glow and are seen from where the player stands; loads stay on the hook until they hold themselves; high fasteners lead back to the crane's deck by the shared rule; errors from `error-words.md`; saves are never refused and never migrated; no player undo.
6. "Core dock cage" opens in the picker only when page 17 is finished. Limits stay (62 islands, 8 gaps, 10 with inserts, shelf aim 24); trestles at x -5.5, z 19.685 and fork stand S stay free on every way.
7. Input and cue cases under 100 s of GitHub's time (twice yours) in the chest's list. Checklist entries with stage, step and question; places for pictures of pages 10, 12 and 17; projections beside `dock-together.jpg`. By name: the new cases, one input and one cue case of cables and neck, saves, picker, contract, objectives, completion, manual order, core parts, both shelf aims, storage, racks, `model_location_writes_test`, smoke. `swarm-check-private.py origin/main..HEAD` says "flagged 0".

Commit after each page. If you run out of room, stop at a finished page (13 is a good end) and write the handoff. Final commit to `$SWARM_SCRATCH/DK2/ready.txt`; don't push.

## Your files

`game/workshop/`, `design/`, `models/` (accepted models stay as they are).

## At the end

Write `design/game/handoff/swarm/DK2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
