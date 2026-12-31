# RVST: review the standing chest before it goes into main (batch 70)

Branch `swarm/chest-ride`, worktree `ST1`, against `main`. The bench builds of the chest had their own lanes. Review what puts
the pieces together and onto the robot, in this order. Stop at your token limit and name what you did not reach.

1. **Chest delivery** (`chest`): fly the chest, four waist bolts, pull the belly down, two service plugs.
2. **Core delivery** (`core`), then **Backpack delivery** to **Head** (`backpack`, `left_arm`, `right_arm`, `pauldrons`, `head`):
   do these later blocks still have a lit, reachable target now that they sit on the built chest?
3. The standing chest: `chest_front_on`, `chest_intakes_on`, `chest_hatch_on`, `chest_top_on`, `chest_belly_on`.
4. Shared code: `armour_drive.gd` `apply()` and `controls()`, `crane_route.gd` `upper_crossing`, `manual_objectives.gd`
   `_check_proof`, `tests/kit/manual_gantry_audit.gd`, `tests/kit/crane_ride_check.gd`. Was any test loosened so that it passes?

Known, not to report again: `cue_chest_intakes_on_1` stops with "Blocked by the roof" (the lead looks at it now); two keepers a
shoulder show only in mid-swing; the questions in the playtest checklist.

Pictures of the running game are not asked for: write "look not reviewed". Fresh saves are in the newest folder under
`game/workshop/verification/stage-fixtures/`. Follow the test rules in AGENTS.md: named cases only, no full suite, one Godot at a time.
Put probes in the scratch folder. Write nothing into the repository.
