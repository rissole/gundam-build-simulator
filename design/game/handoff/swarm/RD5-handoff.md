# RD5 handoff: every armour part of the chest can be fetched on foot

Branch `swarm/reds-5`, with `swarm/chest-ride` (`8cdadacb6`) merged in. `tools/chest_racks.py` places the racks. Walks are from before the chest's build lift, measured on the plan of the fresh hall.

## Where the racks stand (hall metres)

| Rack | Holds | x | z | Walk |
|---|---|---|---|---|
| `armour_faces`, new | CH-902-A, 902-B, 906-H, 912, 913, 914 | -13.76 to -12.70 | 19.42 to 23.25 | 11 m |
| `armour_strips` | the same strips | -13.76 to -13.365 | 23.27 to 26.99 | 15 m |
| C1's empty north bay | CH-909, 910, 911 | -5.16 to -4.18 | 24.44 to 27.0 | 16 m |
| `armour_backs` | CH-945-B, 945-C, 942, 939, 940, 941, and 919-B, 919-D | -1.27 to 2.24 | 37.735 to 38.77 | 28 m |
| `armour_roof` | the same without 919-B | -4.99 to -3.28 | 34.20 to 37.99 | 26 m, was shut |
| `armour_belly` | also CH-933-A, 686, 687 | -13.83 to -13.05 | 4.45 to 7.47 | 9 m |
| `armour_webs` | only the crane's CH-901, 903, 905, unmoved | -12.82 to -11.67 | 27.58 to 28.72 | crane |

- The west wall is nearest the front's rolling stand and under no crane rider.
- The roof's rack ends 860 mm before the south wall. That is the only way in to the engines' hand rack (42 m, was shut).
- In the roof's rack the rubber (CH-929, with 902-C) changed places with CH-930 and 931. Its eyes are 380 mm off its middle, and the hoist met the engines' cart there. No crane trip changed: `chest-build.json` is as merged.
- `armour_webs` is tied to the wall column behind it. The gap there was 330 mm.
- Both distribution boards on the west wall moved (`BOARDS` in `hangar_dressing.gd`): the racks need that wall. The covers' rack stood through one of them.
- The strips' rack stood inside the south wall's column. It no longer does.
- CH-938 goes on the parts trolley by hand, not on the hoist. It stays where it was, and a player can stand before it.

## Limits and rules

- 60 islands and 8 narrow gaps, as before. That is the limit (58, and 2 for the chest lift), so no island is free.
- `workshop_zones.py`: the entrance's west strip ends at z 23.26, not 23.6. Of the orientation wreck only its largest piece counts, as in the game (`orientation_room.gd`): a flat panel that isn't solid had counted as an obstacle.

## Checks

- `chest_racks_test`: `SHUT_IN` is gone, and the hoist's ground is asked before every hoist number. 9 pass.
- `chest_rack_ways_test`, new: in the whole hall, a walk to all 135 pieces that hands or the hoist take, a walk to the hand rack, and the hoist's own solids with its hook over all 37 pieces it lifts. 4 pass.
- Pass: `chest_storage_test`, `workshop_smoke_test`, `parts_hall_test`, `test_workshop_layout`, `shelf_aim_test`, `placement_approach_test`, `gantry_dressing_test`, `runner_contracts`, `test_geometry_review`.
- Pass: `cue_front_plates_2`, `_4`, `cue_front_left_5`, `cue_top_roof_3`, `cue_front_tunnel_1`, `cue_back_right_7`, `front_join_input_test`, `chest_neck_hand_input_test`.
- Pass: the three guards of the turn out of C1 (`chest_turn_drum_route`, `_plate_route`, `_plate_corner`), `crane_ride_crown_test`, `crane_ride_head_test`, `empty_stands_test`.
- **Fail, on `8cdadacb6` too with the same lines:** `chest_lift_ground_test` (the trip `chest` starts at the lift itself) and `hangar_shell_clear_test` (`pilot_door` hangs its deck in a wall). The second had three more findings there, all the strips' rack in the column.

## Not proven

- Nobody has driven the hoist to the roof's rack or the back's by keys, nor drawn a plate out. Loads in the roof's rack stand 100 mm apart.
- The way for the hoist is as wide as the machine and doesn't judge its turns. In the fresh hall the leg members' stands part its home from the lift and the roof; that they have sunk by the armour stages comes from a note in `workshop_zones.py`, not from a check.
- Cue walks take stock without standing at the rack.
- No picture of the running game was made. The `trips_*` cases weren't run.

## Left

- An input case that takes one roof plate and CH-919-B off with the floor hoist.
- The two failures above.
