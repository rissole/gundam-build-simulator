# CL1 handoff: the chest's build lift in the game

Branch `swarm/CL1`. **Nothing is playable yet.** The first lead spent its context reading. Done: the seven models and
`chest_machines.py` copied from `2d5fe3d3`, their GLBs in `game/workshop/assets/rig-kit/` (**not imported yet**: run one headless
`--import` and commit the seven `.glb.import` files). No script, layout, test or picture place is written; no test was run.

## Settled, build this
Lift frame = world (-7.4, 0, 10.4), not turned. Boxes, nodes and poses: `models/rigs/chest-lift/spec.json` (`space` = x0,x1,y0,y1,z0,z1).
- **New `scripts/chest_lift.gd`** (extends `equipment.gd`, pattern `work_access_lift.gd`: AnimatableBody3D, `carries`, `cargo_decks`, `_ahead`,
  `capture/validate/apply`), id `chest_lift`; a row in `equipment_factory.gd`; its name in `player_names.gd` EQUIPMENT. Draw with
  `RigKit.add/lens(model, node)`, solids from the spec's boxes, so drawn = solid.
- **Motion:** head y +1.00..-1.10 at 0.12 m/s; plate y = min(0, head - 0.44); ease with the kit's rate (0.25 s up, 0.3 s down) and near the stops.
- **Parked state (mine, for the user to judge):** the frame always stands above the plate, so raised it is an obstacle and lowered it is an open
  1.54 m pit. Neither lets the floor be walked and driven over. So two deck-steel leaves slide out from under the pit's yellow lip and close it
  once the head is at -1.10: 1.645 x 2.74 x 0.04 each, top at -0.005, drawn with `rig_kit_shape.gd` finish `deck`. Same buttons: Down past
  the bottom closes them, Up opens them first. Default and every stage: closed. With a chest on the lift they stay open (later packet).
- **Pendant:** a new kit type in `rig_controls.gd` OWN, modelled on `rig_palm_button.gd` (hold E, `kit_rate`): `Up`, `Down`, and the cable sleeve
  to move it without running the lift. While held, the pendant follows the hand, the boom points at it and the cable is drawn from `Cable_Out`;
  past 5 m from the post it lets go. Let go, it hangs 1.25 m high under the boom where that was left. Crane loaded: boom to the front.
- **Way out:** REACH is 2.35; from the lowered plate the pendant is at least 2.5 away, so it can't be the way out. If the player stands
  on plate or frame more than 0.25 below the floor and nobody holds the pendant for 3 s, the lift rises until the plate is flush.
- **Lamp** (post and pendant): green ready, dark moving, red held.
- **Refusals:** "Step off the pit cover.", "Step out from under the lift frame.", "Move the loose <part> off the lift.", "Roll the parts trolley off
  the lift.", "Move the mobile platform off the lift.", "Move the crane clear." Prompts: "Chest lift", verbs Raise, Lower, Move.
- **Save:** cover, head, boom; `saves_in_motion()` true, so a save halts it where it is. Saves may break.

## Where it touches the rest
- `author_workshop_blockout.py:910` `box("floor",[6,-.15,15],[40,.3,48])`: split round the hole x -9.15..-5.65, z 9.00..11.95. Keep ids starting
  `floor` (`hangar_dressing.gd:72` and `workshop_zones.py` units() match on it). Add `workshop.chest_lift` data there.
- `hangar_dressing.gd:393` `_floor`: the joint base and four of the 4 m slabs cross the hole; cut them. The shader is in world space.
- `workshop_zones.py`: `units()` near line 362, add unit `chest_lift` (zone `stores`): post and pack only, 2.95 high (corridor ceiling 3.0).
  KEEP_CLEAR already lets the unit named `chest_lift` stand there.
- `tests/kit/lift_ground.gd`: exclude the lift's bodies. Used by `chest_lift_ground_test` and `stage_sequence_test:21`.
- `parts_trolley.gd` has `_floored(at, level)` (685): check that it stops at the open pit. `mobile_work_platform.gd` `drive` (195) only sweeps:
  it must refuse the open pit. A fixed floor under the pit at -1.80 keeps small loose parts in.
- New test in `tools/test_inventory.py`; places in `tools/look_places.json`: raised, lowered, pit, pendant, closed.

## Read, and no more
This page; `spec.json`; `work_access_lift.gd` 300-427; `rig_palm_button.gd`; `rig_controls.gd` 185-222, 566-680; `equipment_motion.gd`
`describe`; the lines above. Skip the briefs, the plan's long sections and the contact sheet (the models look right).

## For the user, later
- [ ] Do the sliding leaves over the pit fit, or should the lift stand raised from the start? (No stage or step yet: it isn't in the game.)
