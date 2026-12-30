# SE2: seat and pedals joined, ready for the game

You are SE2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Trial files, logs and montages go to `$SWARM_SCRATCH/SE2/`, the one place outside the worktree you may write to; never into the worktree, where any file outside your list stops the run. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

There is no checkpoint commit. SE1 (this branch, `SE1-handoff.md`) made the pilot's seat playable, PD1 (`swarm/PD1` `7c2f30a6`, `PD1-handoff.md`) the pedals. Both work and look good in the running game (`$SWARM_SCRATCH/SE1look/sheet.jpg`, `$SWARM_SCRATCH/SE1/zoom.jpg`, `$SWARM_SCRATCH/PD1look/sheet.jpg`: look at them first). Now they become one branch that can go into the game.

A commit for each point, in this order:

1. **Join.** Merge `main` (`1b9c56ef`: cockpit mounts, booster casings), then `swarm/PD1`. Resolve scripts and hand-written tests by meaning, let the tools write everything generated again (chest data, part images, lettering, cards, `case_seconds` stays main's). In `build_stages.gd` the seat's own completion and the pedals' go together. Then `test_band_parts`, `test_leg_engine_parts` and `author_booster_parts.py --check` must be current again (they were red over H-08025).
2. **The finished seat blocks the hall.** It stays on Workbench 1 for ever, so later stages find no free bench ("Clear a workbench for the clamp band", "Stand is taken": the booster stages, cue walks and swap tests on GitHub are red over it). The design has the answer (`design/torso/chest/parts/seat.md`, page 34): the finished seat stands on its rails **on the hangar floor**, and there the player sits down for the first time. Find that place: against an existing island, so that islands (65 at most, see `design/game/workshop-upper-body/floor-budget.md` on `swarm/WS6`, which isn't in main) and narrow gaps don't rise; not in a walkway, not in a machine's sweep; the pilot's view down the hall stays as good as in `seat-hall.png`. One page row carries the seat there, the first sit happens there, later stages supply it there. If no such place exists: the lowest bay of the cockpit aisle's rack takes the finished seat after the sit on the bench. The finished pedal tray leaves its bench the same way (rack bay). No later stage finds a bench or stand occupied by finished cockpit work.
3. **The Z key goes** (`desktop_input.gd`, `undo_stroke`). The user decided: no player undo. What was a stroke back happens with the hand or not at all.
4. **The other red cases.** GitHub's logs are in `$SWARM_SCRATCH/SE1/ci` and `$SWARM_SCRATCH/PD1/ci`: `pickup_surfaces_test` (a bare `equipment.get_equipment` in `targeting.gd`; ask as the neighbouring lines do), `deep_aisles_input_test` and `_longest` (the new cockpit aisle isn't walked), `workshop_smoke_test` ("twelve gates" are thirteen: is a gate of its own right, or does the cockpit belong in the chest's aisle? Take the one that keeps signs and walking simple), `core_storage_test` (open rack backs or sides), `shelf_draw_input_test` (booster band, jacket, liner, pump no longer taken from 1.2 m: the light or the bench of the seat gets in between?), `test_workshop_layout`, `parts_hall_test`, `manual_order_test`, `manual_completion_test`, `runner_contracts` (every stage needs its page walk), `coil_outer_input_test`, `chamber_jacket_test`, and the reach check "Webbing: CH-721__003" (nearest eye 0.66 m). A test that counts things may learn the new count; no limit goes up, no check gets looser.
5. **What the pictures show**
   a. Sitting (`seat-buckle.png`): the shoulder belts stand as two wide red boards in a sharp roof in front of the eyes. They should come over the shoulders, lie on an imagined chest in a soft curve and end at the buckle; nothing of them covers the buckle or a third of the view.
   b. The release button offers "Hold R · Turn" while the player sits in the seat. Nothing turns the seat then.
   c. Belt reel (`seat-tug.png`): the arrow points down, the belt goes up. The direction of every pull, push and winding must be visible on the thing itself before the hand moves: the teal chevrons of the cockpit mount's pull ring (`arrows` in `mount_latch.gd`). Go through all hand movements of seat and pedals with that.
   d. Webbing's panel lists sixteen rows, one strap at a time. Group them like other pages do: "Fit 8 × CH-721", "Stretch the straps 0/8"; the four tongues and the pairs of caps and pins too. The order stays free where the parts allow it.
6. **One way for one thing.** Winding: `nut_wind.gd`. Mallet: the swing in `chamber_build.gd` (now in main) and its model. Take the seat's copies out. In `manual_placement_guidance.gd` PD1 lights stock and place together for `pedal_plate`, `pedal_dampers`, `pedal_pair` by name: make it a rule about the situation, or show that the general rule already does it.
7. **Play it once more** from both stage starts by real input and note for each row what glows, where it goes, what turns green, whether the direction shows. Reviews keep finding four things, so look for them yourself: a light on a control that refuses, full hands that aren't refused, a movement without a direction, a tool or part that passes through the player.

Run the cases by name, one at a time (all red ones above, all seat and pedal cases, `manual_walk_test`, `test_review_rules`, `save_roundtrip_test`, `stage_contract_test`). The coordinator pushes, runs GitHub, has the pictures drawn again; then one review for both.

## Your files

`game/workshop/`, `design/game/`, and through the merges only what they bring (`models/rigs/chest-stands`, `models/workshop`, `play.command`).

## At the end

Write `design/game/handoff/swarm/SE2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
