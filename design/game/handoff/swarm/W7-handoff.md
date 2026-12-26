# W7 handoff: the chest lift's ground is free

Branch `swarm/W7`. x -11.6 to -3.2, z 5.3 to 13 is empty in every stage; Integration can place the lift at (-7.4, 10.4).

## In the game
| Was in the lift's ground | Now, (x, z) |
| --- | --- |
| Right, left pauldron | (-1.3, 29.35), (-0.9, 31.45) |
| Head baseplate, sides, top, crown | (0.43, 31.45), (-0.7, 33.5), (2.0, 33.6), (1.3, 36.3) |
| Left leg's thigh plates | inner cheek (-9.65, 3.15), the three hanging plates beside it at x -8.98; the way out of the outer calf stay's end bay (x -8.05) stays free |

- Set by the anchors `head_stores` and `pauldrons` in `workshop_zones.py`, `PIECES` in `author_head.py`, `STORES` in `author_pauldrons.py`, `STANDS` in `author_leg_armour.py`. Regenerate in this order: blockout, leg armour, blockout, head, leg prototype.
- Trips go round the left lift's west side (`WEST_OF_LIFT`). Ride sides, offsets and landings are as before.
- The gantry's back door keeps x 8.5 to 17.5 free.

## Tests
- `chest_lift_ground_test`: foot stage, when everything is on its stand, and both ends of every crane trip. `stage_sequence_test` looks again at every stage.
- `workshop_zones.py` `KEEP_CLEAR["chest_lift"]`: the generator refuses anything there. The lift itself may stand there as a unit named `chest_lift`. `tests/kit/lift_ground.gd` must then leave out the lift's own bodies.
- `crane_ride_pauldrons_test`, `crane_ride_head_test`: all seven trips ridden, every free leg swept. `ride_route` has a new argument `by`, the points a load goes round.

- `crane_gantry_test`: no robot delivery, nor a trip from behind the gantry, takes its load, rig or rider over the 20.6 m walks or through the left lift. It replaces a limit on how far back a trip may go, written when trips crossed the rear walk (b3709efc). Broken on purpose, it names the walk or the lift.
- `leg_armour_ride_test` walks round the thigh plate stand at its new place.

## Left
- Rows BP, B0 and B1 want the stands' ground from slice 5, and P0 and P1 cross the robot's way out (`plan.md`, slice 5).
- The right leg's thigh plate stand needs a place: (-10.05, 3.15) overlaps the left one's, (-8.0, 3.15) shuts in the outer calf stay's end bay.
- Not seen: no picture of the stands at their new place was taken. The places are in `look_places.json`: `stands-hall`, `stands-hall-back`, `stands-pauldron`, `stands-head`, `stands-and-door`, `stands-thigh`.
- The seven rides from a real stage picker launch (pauldrons, head, head_sensors, complete) were not run; the tests start them from the staged saves of `pauldrons` and `head`.
