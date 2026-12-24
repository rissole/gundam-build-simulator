# Left leg armour: handoff

Branch `worktree-agent-ab95657c42832031e`, rebased on `main` 1a067e6 (knee ram). Not merged.

**Next:** the front thigh plate LG-200, the last thigh pair LG-260-A/B (waits for the user's answer below), then the knee and calf plates.

**Plate stands:** the four share one low floor frame (0.12 m high), so they count as one obstacle with the right pauldron's stand. Layout: 89 islands and 30 narrow gaps, exactly the limits; any new free-standing stand goes over. `author_workshop_blockout.py` `_plate_stand_frame` makes the frame from the posts (`rack_ties` on `outer_cheek`). The stands themselves didn't move: at x −7.93 instead of −7.83 the inner plate's spreader can't come down.

## Fitted by the player
| Plate | Where | How |
|---|---|---|
| LG-265-L, LG-266-L stays | leg rig | hand, 2 bolts each |
| LG-215-L inner | leg rig | ridden crane, 4 screws |
| LG-270-L, LG-271-L rear stays | gantry rear deck | hand, 2 bolts each; lower bolts easiest crouched |
| LG-210-L outer | gantry | ridden crane, 8 screws (4 M36, 4 M24) |
| LG-225-L, LG-220-L rear | gantry | ridden crane, M36 screws |

## Still pops on at docking
- LG-200: needs a lower front standing place at the gantry, or a split plate.
- LG-260-A/B: need the beam-brace decision below.
- Knee and calf (LG-3xx, LG-4xx): not measured. LG-310 crosses the knee brace. Calf stays A13/A14/A21 and the shroud's cradle and hangers have no model; skip what hangs on LG-480/482/483.
- Whole right leg: waits until the left is settled.

## Measured
- LG-210: not at the rig. With the leg clamps released only the foot clamp holds the leg; the hip clamp in note H4 is parked with no player control. Clear at the gantry.
- LG-270/271 and LG-220/225: reach, path and crane clear at the gantry.
- LG-260: the player can stow the beam brace once the flange is bolted, and it then clears. But the rig won't travel or rise unless every brace is locked, and the locked brace hits LG-260. At the gantry the lower bolts are out of reach.
- LG-200: 0.99 m deep against a slot of about 0.5 m at the gantry; its path hits PV-505, PV-502 and the cylinders, and six lower screws can't be reached. At the rig it covers hip and lower cylinder pins needed for docking.

## Decisions
- Needs the user's yes: waive only the beam brace in the travel interlock once an outrigger is fitted (changes an accepted rule). Not built.
- Hip pins can't be undone while a gantry plate is on. Landed crane plates can't be undone, like every crane load.
- Outer plate's platform rides on the rear side, the rear plates' on the outer side: other sides hit the orientation stair or the gantry.
- Saves work within this version only. Loading older saves was dropped on the lead's instruction.
- `build-design.md` puts LG-210/220/225/270/271 at the gantry. `build-steps.csv` still has them at the rig: it is generated on another branch.

## Dead ends
Stands west of the plate stand (platform hits the wall). A diagonal loaded crossing (hits the work lift): follow the lane at z 13. Path sweeps by collision box against a plate's own mates (false hits): `leg_armour_test` uses triangles.

## Tests
- `run_review.py` passes: data rules, 23 cases, geometry of every stage it selected, `right_leg_dock` included.
- Also pass: `workshop_smoke`, `leg_rig_controls`, `save_roundtrip`, `manual_progress`, `leg_ride_dock`, `gantry_layout`, `assembly_model`, `knee_ram_input`, `knee_ram_stops`, `leg_station_look`.
- **`manual_completion_test` fails, and fails the same way on plain `main` 1a067e6:** "Insert the knee axle" stays unfinished on both legs, so the final crown page does too. The knee ram step is new there. Not touched here.
- `leg_armour_ride_test` walks on held keys from the leg rig's floor round the stands, then hooks and rides LG-210. The hook's flight between zones is swept moves, not keys, and the player is placed at the crane console.
- Unproven: `stage_sequence_test`, `crane_ride_journey_test`, renders, frame rate, pickup and walk from the real shelf, a real-input ride of LG-220/225 (swept only).
- The review's suggested input checks pass: `manual_pickup_cue`, `crane_ride_routes`, `leg_rig_input`.

## Read
- `game/workshop/tools/author_leg_armour.py` 1-115 (`PLATES`, `STANDS`), 227-415
- `game/workshop/tools/author_workshop_blockout.py` `armour_tasks` and `_plate_stand_frame`; `workshop_zones.py`, the `thigh_plate_stand` lines
- `game/workshop/scripts/build_stages.gd` 557-640; `indexed_leg_rail.gd` 435-450, 1299-1365; `leg_rig_interlocks.gd` 30-45; `passive_joint_restraints.gd` 250-265
- `game/workshop/tests/kit/gantry_plates.gd`, `kit/stage_recipes.gd` 1-50, `leg_armour_gantry_test.gd`, `leg_armour_ride_test.gd`
- `design/game/robot-workshop-playtest-checklist.md` from line 95 (open items, new text)
- Regenerate: `author_leg_armour`, `author_workshop_blockout`, `author_orientation`, `author_visual_models`, then import and every author's `--check`.
