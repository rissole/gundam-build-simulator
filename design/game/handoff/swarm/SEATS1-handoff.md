# SEATS1: the later loads reach their seats on the built chest

Branch `swarm/later-seats`, from cc625d7c2. Nothing pushed or merged. Results are single cases run by hand from staged saves, not the runner.

## What was wrong and what moved

| Load | Cause | Change |
| --- | --- | --- |
| Both arms, on the way in | **A game bug, not the route.** After loading any save, the chest's whole front hung 1.02 m to the robot's left: a load mounts the front before `armour_drive` knows its halves are together. | `apply()` in `scripts/armour_drive.gd` seats its mounted builds again. The arms keep their old route and seats. |
| Both arms, at the seat | The stand-in's ball ran into the dust cap (CH-825) in the real socket's mouth. The seat itself is right: the socket's liner fits a ball 0.68 across. | `author_arms.py`: the ball keeps only the part that shows below the cap. |
| Backpack | Old hinge line, 0.30 m inside the built back. | 27.20 to 27.54 in Z, height kept. The design's plane is 27.50; 4 cm more clears the backpack frame's pads. |
| Head, all pieces | The stand-in's feet are wider than the collar's opening. | 16.80 to 17.03, 1 cm over the collar. |
| Pauldrons | Nothing. | Seat unchanged. |

The seats are one set of numbers, `HINGE_Y`, `HINGE_Z` and `HEAD_Y` in `tools/robot_datums.py`. The crane's seats, the slots, the pins and the
struts all read them. After a merge run `author_workshop_blockout.py`, then `author_leg_prototype.py`.

Four fasteners could not be seen from any rope, so the player was stuck on their pages (three because the built chest's front fills the ropes at
X10.8 and 15.2; `drive_2_b_keeper` was already so on the old chest). Now the lower pin of drive 2 goes in from beside the beam, the second brace pin
sits 2 cm further in, and those keepers, the keeper of drive 2's upper pin and the front pair of pauldron bolts are aimed at the edge that shows.

## Seen

- Backpack, left arm, right arm, pauldrons and head finish in order on the final code, and each save is written. The run on to `complete` passed
  one commit earlier, before the shoulder pins turned; the last one was cut by my own time limit at `head_arms`, with nothing failed.
- Cue walks pass: `cue_backpack`, `cue_left_arm`, `cue_right_arm`, `cue_pauldrons`, `cue_head_1`, `cue_head_2`. They look at the glow for every
  objective, load saves on the way and find a stand for every part.
- The game's own rope check finds a rope for every part fitted by hand in these stages.
- Pass counts: `crane_ride_arm_rig_test` 19, `range_foot_test` 24, `manual_completion_test` 79, `robot_content_test` 331, `arm_preflight_test` 65,
  `crane_ride_head_test` 98, `crane_ride_pauldrons_test` 58, `crane_ride_arm_store_test` 31, `gantry_fronts_test` 138, `crane_gantry_test` 231,
  `placement_approach_test` 38, `backpack_struts_input_test` 29. `test_pages`, `test_geometry_review` and `test_leg_engine_parts` pass.
- Tests changed for the built chest: `arm_preflight_test` (new check that the front is centred after a load, red without the fix; the old chest's motor clevises and its
  0.65 m approach are gone), `crane_gantry_test` (chest height and outline from the built chest), `crane_ride_head_test` and `crane_ride_crown_test`
  (owner name).

## Open

- `test_workshop_layout` fails one of ten: CH-282 has a shelf place that the plan does not list. This branch does not touch the chest's shelves.
- `crane_ride_crown_test` fails one check: the low, straight crown ride meets the left lift, no longer the parts shelf first. The crown's store and
  route did not change here. The test is in no inventory list.
- **`cue_chest_intakes_on_1` fails, with and without this branch:** on Right intake stand, held C stops with "Blocked by the roof ...". The next pages
  are never reached. `intake_push_input_test` passes.
- The stand-in backpack's service runs and latches meet nothing on the built chest. Its real sockets are lower, at the core's door.
- The stand-in shoulder drives pin into clevises that still hold the chest's own motors. The real arm takes the dust cap and those pins out first.
- Over the 60 s warning: `crane_ride_arm_rig_test` 67 s, `crane_ride_head_test` 86 s, `crane_ride_pauldrons_test` 66 s, `backpack_struts_input_test` 99 s, each cue walk 130 to 180 s.
- No player text changed.
