# PC4: the power core's last two blockers before main

You are PC4, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/PC4/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(There is no checkpoint commit.) You finish the power core on `swarm/core-build` (this worktree). It is complete, green on GitHub and waits only for you: be short and exact. Read `$SWARM_SCRATCH/reports/RVC4-handoff.md` with the decisions at its end; `PC3-handoff.md` says what stands.

**Commit 1, blocker 1: the crane pushes a hanging load down through its own rig.** `service_crane.gd` leaves the source's hardware out of the sweep for the whole flight. It may do so only while the load is lifted off its supports and until it is clear above them; from then on the source is an obstacle like any other. Over its own supports the load comes down to them, sits, and can be let go there: that is the pickup taken back, by the same rule for every load whose source can take it. Where a source can't take it back, the load stops above with one short reason. A save made in between keeps its state; a load saved inside the rig by the old fault may be lost. Test with the core, and with two other loads that hang on the same rule (one from the heavy module rig, one from a floor stand): lift, come back, let go, lift again, fly on.

**Commit 2, blocker 2: the door lever can't be reached from the rear ropes** once the core is in the robot. Make the grip answer from where a player on a rope sees it, by measuring sight against what is drawn or by a better body for the mounted shell, not by seeing through the robot. Prove from both rear ropes: unlock, open, shut, lock; then the backpack takes over.

**Commit 3, small things:**
- The partial conversion of old saves in `workshop_save.gd` (old `core` in `core_store`) goes: old saves may break, no migrations (the user's rule). An old save must be refused or start fresh by the existing way, without a crash.
- Pickup's readiness: door open first ("Shut the door" by `error-words.md`), then the lever.
- "Part · Hold E Tighten": the screws' own name. "Core · E Use" twice: the noun and the verb of each. Heart 18 row 2: the verb changes with the hand.
- Returning a finished latch to the waiting rack from 1 m: aim at its exposed front.
- Starter socket (heart step 13): it answers from where the player stands after rolling the work; if the design allows no such place, the arrow leads to one that works.

**Not now:** the list of placements that are clicks though the design gives them a hand movement. Leave it in the report.

Accepted looks and texts stay. Keep limits. After each commit run the cases it touches; other lanes run Godot at the same time: don't wait for them. GitHub runs the full routine after your push-ready handoff.

## Your files

files under `game/workshop/`, `design/game/robot-workshop-playtest-checklist.md`, `design/game/error-words.md` (only additions) and `design/game/handoff/swarm/PC4-handoff.md`.

## At the end

Write `design/game/handoff/swarm/PC4-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
