# HP2: the robot's eye: what its review found

You are HP2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/HP2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(HP1 finished the stage "Robot's eye"; there is no checkpoint commit.) A fresh reviewer played it: verdict "don't merge", eight points. Read the report whole: `$SWARM_SCRATCH/reports/RVH1-handoff.md`. GitHub's red cases: `$SWARM_SCRATCH/HP2/red.md`, logs in `$SWARM_SCRATCH/HG1/ci/full`. Pictures of the running game: `$SWARM_SCRATCH/HP2/look/`.

**First merge** `swarm/waist` (`fd6500ca4`: main as of batch 49, the waist's models, six test parts, `manual_order_test` in four cases). It conflicts in `manual_placement_guidance.gd`, `targeting.gd` and `render_part_images.py`. The waist's `components.preview_mesh(pose_source)` is the general rule for glow and preview and **replaces** the eye's own seat lookup; that settles point 5 (four seals of the pumps got the stock's size) and the missing `source_uid`. Take the camera's id parsing out of `workshop.gd` and `core_parts.gd`; what a seat needs comes from its data.

**The coordinator's decisions:**
1. **The start is blocked.** A finished clamp band hangs on Workbench 2. Don't touch the band's rules or its place. The eye asks for one stand by name; instead it goes on **any free stand of the four workbenches**, the nearest free one glows, and "Bench is taken" only appears where the player aims at a taken one. If no stand is free, the light leads to what can be taken off. Work out from the stage order which are free at the start and check with the real predecessor stages, not with a prepared bench.
2. **"Store" goes away.** After the test the player takes the eye off its stand (E Carry, as with other finished sub-assemblies; the pitch actuator is the pattern) and carries it to its shelf in aisle six, where its place glows. No special case for one owner in `component_interaction.gd:894`: the shelf place has honest room. Afterwards it can be taken from there again from a normal stance, also after loading.
3. **After "Test" the eye stays on** and keeps looking at the player within its 30 degrees stop, sideways and up and down as its drives allow, until it is taken off the stand. No jump after loading. Solids follow the drawn parts, or stay clear of them for the whole sweep.
4. **The light:** the pale blue square behind the lit eye is the selection outline drawing the glow's plane too. A plane that is only light never belongs to an outline, for any part. And the **iris must be seen working**: the flat yellow disc hides the eight leaves. Let the light come through the opening and catch the leaves' edges, so that the opening visibly narrows and widens. Reference: `design/head/parts/camera-together.jpg`, `camera-apart.jpg`, `design/head/images/approved-head.jpg`.
5. **Controls** (points 3 and 4 of the report): the arrows follow the same projected axis as the drag; no light on a control that refuses; "Test" can be aimed at from where the player stands after the last page.
6. **Refusals:** "Finish the eye" becomes the thing to do now, short, by the shared words in `design/game/error-words.md`.
7. **The ten smallest pieces** measure 5 to 7 pixels on the screen: lead the player closer. If the game has a way to do that for small work (bench turned, closer stance, the camera at the bench), use it; otherwise only report what would help, no new camera.

**Red cases** in `red.md`: solve causes, no limits up, no thresholds changed. Two are the model's: HD-645, HD-734, HD-693. The head's modeller (worktree HD1, branch `swarm/HD1`, still working) owns those files: look there whether they are corrected, take the corrected files by path; if not, compare model and design and say in the handoff which is wrong.

**Then the whole stage again by real input, in one go, from the real predecessor's end to the eye on its shelf,** nothing supplied, with save and load at every page, and the cue walk to the last page (`9999`). Run the red cases, the eye's own, and those the shared scripts touch, one Godot at a time; leave the full run to GitHub.

**Look places** for the coordinator: `eye-start`, `eye-lift` (foot turned), `eye-running` with the crosshair on the eye and beside it, iris wide and narrow, `eye-shelf`. Picture sheet from Blender isn't needed.

**Hand over** in `design/game/handoff/swarm/HP2-handoff.md`; correct the playtest checklist's lines for the eye.

## Your files

files under `game/workshop/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md`, `design/head/`, `models/head/` (only taken by path from `swarm/HD1`), what the merge of `swarm/waist` brings, and `design/game/handoff/swarm/HP2-handoff.md`.

## At the end

Write `design/game/handoff/swarm/HP2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
