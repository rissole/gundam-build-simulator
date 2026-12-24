# L3 handoff: the engine cradle's trip is built, for whoever builds slice 2

Branch `swarm/L3`. **Plays:** Left-leg construction STEP 21 and 22 of 32, after "Knee guards": the player turns the leg rear up, sets both walkways HIGH, rides LG-440
in from the shelf top, bolts it and turns the leg back. Proof: `rear_up_ride_test` (each page row, the ride on held keys, saves on the hook and half bolted, the bolts
aimed and clicked from walkway places that really see them, undo, the way back). The turns themselves are supplied there; `foot_rig_refusals_test` follows every refusal.
**Don't merge before the user has chosen the bolts** ([plan](L3-plan.md), decision 1).

## The bolts, by answer (`author_leg_armour.py`)
`CRADLE_BOLTS` lists the model bolts the player fits: 002, 004, 006, 008. The others and their washers are drawn with the cradle, on the shelf too (`drawn_with`).

| Answer | To finish |
| --- | --- |
| A. Four | Modelling drops four bolts and their holes; copy the GLB in and regenerate. `drawn_with` empties itself. No code |
| B. Roll 120 | A slice of its own: ring stop, walkways HIGH at 120 (not swept), `validate`, `_rear_up_receiving`, `REAR_UP`, page rows, two bolts in before the turn. Then list all eight |
| C. Eight | List all eight and regenerate; loop to 8 in `rear_up_ride_test`. Its sight check then fails on the two nobody can see |

## How it works
- `leg_pose: "rear_up"` on a crane task (`STANDS`): `_rear_up_receiving` in `indexed_leg_rail.gd` wants both ends held, leg clamps open, raised, roll 180 **and both walkways HIGH**.
  The walkways are not in the plan's rule: once the cradle is down the rig is held until it is bolted, so with a walkway LOW the bolts could never be reached.
- `fitting_only` beside a slot's `requires_state` (`equipment_registry.gd`): refuses like any gate, never holds the machine. `rear_up=True` in `PLATES` gives a
  plate's bolts the gate. `gate_refusal` in the leg rig turns "Roll the leg rear up first." into the next control that goes.
- The leg stays on its hip and foot clamps after the trip; the outer hatch page still gives it back. Harness latches now work there too (they refused).
- Stages: `turn_rear_up` and `turn_front_up` in `build_stages.gd`, called by `_transfer` and `_leg_build`.
- `service_crane.gd` is untouched. A ridden load can't be taken back, so undo says "Leave the engine cradle in place." at any roll, as for every ride.
- Fly straight from the console to the shelf. Along the transfer lane first, the crane meets the stairs, as it does for the outer shell.

## Slice 2
1. **Heat shield** LG-442, four H-12040, `rear_up`, after the cradle; both shells also wait for its bolts. Shelf: the other empty top shelf (`F5-now.md`).
   Its GLB nodes are in `cradle-left.glb`, now drawn at docking; `PLATES` takes them out of that set by itself.
2. **Front stays** LG-480, two H-24090 each, from under the leg. The stays themselves need the gate too: give the slot what `rear_up` gives the bolts. Store: `["LG-480", .44]` in `END_BAYS`.
   Nodes in `shin-left.glb`.
3. **Pages** go between "Fasten the Engine cradle" and "Calf stays": move `turn_back` from the cradle's page to the last of them, and shorten the cradle's fasten goal.
4. **Real-input test of the whole trip:** extend `rear_up_ride_test`: hip wheel, clamp handle, chain, ring and walkway levers by hand (`leg_rig_input_test` has each), then climb to the walkways.
5. Tests that take each new part: `leg_armour_test` `PATHS`, `rear_up_ride_test`, `calf_armour_input_test` (`supplied`).

## Found, not fixed
- With the leg raised, the tower's button says "Drive the leg cart to the bay first." while the cart itself waits for the leg to come down. The cart's own line is fixed.
- The cradle's bolts are the foot's M36 × 140, so they come from the foot aisle; their washers from the Legs cabinet.

## Not proven
Look and feel (nothing rendered or played); the climb to the walkways and the turns by hand in this trip; the coordinator's `stage_sequence_test`; minutes. The engine rings, shield and
hanger rails now appear at docking on the left leg, the whole cradle on the right: new to the hall, nobody has looked at them.
