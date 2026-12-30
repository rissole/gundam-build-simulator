# SE3: seat and pedals: what the review found

You are SE3, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/SE3/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) SE2 joined the stages "Pilot's seat" and "Pilot's pedals"; a fresh reviewer played both: **merge after fixes**. Read the report whole: `$SWARM_SCRATCH/reports/RVS1-handoff.md`. GitHub's four red cases with their causes: `$SWARM_SCRATCH/SE3/red.md`. Pictures of the running game are being made and arrive in `$SWARM_SCRATCH/SE2look/` (sheet.jpg); look at them before you finish and answer the reviewer's look questions with them (do the shoulder straps lie on the seat or float; is the pull's direction seen; can the tiny screw be found).

**The coordinator's decisions:**
1. **The finished seat is a solid thing** like any other: the player can't walk through it, sits down by E from its front, and gets out where they got in, only if that spot is free, else at the nearest free one. Esc closes the pause menu and never leaves it open.
2. **Its place:** so close to an existing island that it belongs to it and makes no new narrow gap: 68 islands with the inserts is the ceiling. Try Workbench 2's end first; if that bench gets hard to use, another existing island near the cockpit's aisle, with a view down the hall. Say which and why.
3. **A stroke cue only shines when the hand can do it from here.** If the player has to step aside, the game's step cue shows it (S12 pistons, S13 caps). One rule for all winding and dragging, in the shared place, not for these two pages.
4. **Verbs:** the pedals are pushed: "Push" with the arrows down, no "Drag Left / Right"; the slow stroke is "Push" too, slowness is what the page's goal says. "Wrong side" comes before "Hands full" when the part in hand belongs to the other side.
5. **Shared guidance:** a place that is hidden stays drawn as hidden, also when it is already listed (`knee_cylinder_bench_test`, 16 views). Render masks through their helper. The seat's own name goes out of `targeting.gd` and `workshop_save.gd`: a hook any machine can answer that holds the player.
6. **Webbing** (S6, `web_7`): the hidden strap must be reachable by the turn cue.
7. **Small pieces** (S8 pawl, S14 screws, P2 seals, P3 air screws, P5 nuts, all under 8 pixels): the stage "Robot's eye" (branch `swarm/eye`, `9e76a687e`) has the zoom guidance for tiny work; look there, but don't merge that branch: say in the handoff what it would take to have it here once both are in main.
8. `cue_chest_mounts_3` takes 169 of its 180 seconds: split its pages in two in `test_inventory.py`.
No limit goes up, no exception for a part. No player undo, no Z key.

**Then** both stages again by real input, each in one go from its real predecessor's end, nothing supplied, with save and load half way in every hand movement, sitting included. Run the red cases, the stages' own and those the shared scripts touch, one Godot at a time; leave the full run to GitHub. Correct the checklist's entries where texts or places changed.

## Your files

files under `game/workshop/`, `.github/workflows/tests.yml` (only if a part has to change), `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/SE3-handoff.md`.

## At the end

Write `design/game/handoff/swarm/SE3-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
