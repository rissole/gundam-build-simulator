# REDS2: known red cases of the joined chest

Branch `swarm/chest-reds`, from faf931533. Nothing pushed or merged, nothing running. Results below are from single cases
run by hand on the Mac beside two other lanes, from copies of the staged saves. No full run.

## Settled

| Case | Cause | Fault in | Result seen |
| --- | --- | --- | --- |
| `crane_ride_arm_rig_test` | The cradles go in under the chest's floor from behind and drop into their shoes (`dock_fork`), so their ghosts hang in front on purpose. The name list is gone: the route says which loads go in from the front. | test | 19 checks, 70 s, see below |
| `axle_build_test` | With a screw in hand, its hole under the unspun nut gave no reason: `_required_control` in `targeting.gd` gave the aim to the nut wherever the player aimed. Now only when they aim nearer to the nut. | game | 71 checks; `cockpit_stud_input_test`, which the rule was made for, passes too |
| `chest_base_legs_input_last_test` | Two pages are called Tie rods. The case took the dock cage's, 87 pages on, supplied everything between and asked for CH-155 before the work it waits for. That was the missing glow and the 180 s. | test | 39 checks, 55 s |
| CH-155's glow | Real page proved by `chest_cage_rods_input_test`: place lit, ghost green, a click fits it. | none | 24 checks |
| `parts_trolley_look_test` | CH-349-E is a 2 mm strip; its box was taken in 2 mm a side and turned inside out, 216000 engine errors a run. | test | 18 checks, 16 to 37 s |
| `robot_content_test` | The number rule refused a variant's hand (CH-937-A-L). It also still used the stand-in chest, and called the cockpit's slot unlisted though its own last page rolls it in. | test | 331 checks |
| `range_foot_test` | Asked for the supports the chest and cockpit waited on before they flew to the waist. The hoist lane is clear. | test | 24 checks, see below |
| `manual_completion_test` | Stand-in chest and page numbers. The finished state now has the chest's own trials, its seated builds and the lift up. | test | 79 checks |

The hand page cases of the chest's base (`chest_base_hand_input_test` and its children) now put in the first piece of each kind
on a page and supply its fellows. Phase times of the last leg pages before that: 77 of 89 s were play, mostly looking for a
clear floor again for the same click.

## Left shoulder starts

Sound. `stage_errors` is empty at `left_chest_cup`, `left_chest_bearing` and `left_chest_halves` (and hub motor, turn, trial) when
the stages before are completed in order, as the picker does, and a save written at each restores to its boundary.

## New, not fixed: the chest on the waist stops the later stand-ins

The crane cannot land these on the built chest. It stops with "Blocked by the hip assembly", so a player is stuck at
Backpack, and every staged save after `backpack` fails.

| Stage | Stops at | In the way |
| --- | --- | --- |
| `backpack` | 1.1 m above its seat | Seat overlaps 28 chest parts at the back (CH-937-D, CH-940, CH-941, CH-942). Clear if it sat 0.4 m further back. |
| `left_arm` | 3 m short on the way in | CH-908-L, CH-909-L, CH-913-L; at the seat CH-847, CH-825 |
| `right_arm` | 0.74 m below its seat | CH-825 at the seat |
| `head` | head baseplate, 0.4 m above | 11 parts of the neck and roof at the seat (CH-929 to CH-931, CH-993, CH-994) |

`pauldrons` completes. The seats are the old block chest's: `hinge_seat` in `author_workshop_blockout.py` for the backpack.
To run `crane_ride_arm_rig_test` and `range_foot_test` I made their saves in a scratch copy with the chest's body let through on
those trips. In the runner both stay red until the seats move.

## Open

- `forgiving_aim_input_test` ran out of 180 s at 24 of 29 checks with none failed (it took 175 s before, and the Mac was at load
  40). `forgiving_aim_test`, `targeting_candidates_test` and `placement_approach_test` pass with the aim change.
- `chest_base_track_input_test` 101 s, `chest_base_ledges_input_test` 65 s, `crane_ride_arm_rig_test` 70 s: over the 60 s warning.
- The aim change is in `scripts/targeting.gd` (b7ba48723) and the ghost rule in `tests/kit/crane_ride_check.gd` (00af69a00). Both
  files also have uncommitted work in ST1: take both sides by hand.
