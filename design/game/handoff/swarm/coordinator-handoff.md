# Handoff to the swarm coordinator

From the session that led the foot, leg and waist work, 2026-12-24, at main `cbb1b36c`.
Only what the [plan](../../christmas-swarm-plan.md), [workshop state](../../workshop-state.md)
and [checklist](../../robot-workshop-playtest-checklist.md) don't say. Delete it once absorbed.

## State

- Nothing is running or unmerged from that session. No question to the user is open.
- Before the thigh merge: full suite 142 of 143, `stage_sequence_test` and `run_review.py` passed.
  The one failure was a save file shared between knee ram tests, fixed in `d21c5741`. After the
  merge the full routine suite and `stage_sequence_test` passed on GitHub at `c0138da1`.
- **Seen by the user:** the knee ram. **Not known to be seen or played:** the detailed fork and
  beam, shin wiring, knee armour and neck collar. All passed tests only.

## Known faults, not fixed

- The beam's front service arm goes up to 2 cm into the hip ring PV-130 at docking. It needs a
  model change; add PV-130 to `spar_fit_test` with it.
- The beam braces' plungers cross the docked thigh armour's front brackets.
- The knee ram's bar passes through the parked outer beam brace's rods as it lifts away.
- The knee axle cap's two screws don't line up with the cap model's holes.
- The leg rig refuses with "Finish the leg first." and doesn't name the missing part. Small fix:
  `indexed_leg_rail.gd:252` and `leg_rig_interlocks.gd:66`, using `fit_first(next_connection(...))`.
- Aiming at a lower shelf part from close up can pick the part above it.
- H-24070 is still called "M24 × 70 clevis bolt" although it now holds the neck collar too.
- The kneecap shield LG-300 still appears by itself: no real place was found that sees its screws.

## Traps

- `run_review.py` picks cases that read the diff, so it can miss a broken test elsewhere. It
  missed two on 2026-12-24 (`robot_content_test`, `visual_models_test`; it now runs those when
  their data changes). Always run the full suite once per merge batch.
- A test that fails only in parallel may share a `user://` file. Name them with the process id.
- `workshop-layout.json`: the generator doesn't restore the hand-kept `restraints`. A bad merge
  there once made a brace block both knee stops.
- The right leg's look is derived from what the left still shows. `visual_models_test` guards it.
- Sight tests must use floors a player stands on, and reach in close: the shin socket's front
  bolt wasn't seen from any sampled place 1.2 m or more away.
- Astra gave two runs the same script names; name the scripts in the brief. Don't write
  "stopping point" in one: the run stops there.
- `cradle_views.py`, `knee_views.py` and `thruster_views.py` still write PNG where the repo
  now keeps JPG.
- Agents ran past their token limit while waiting on tests. Ask for a commit before long runs.
