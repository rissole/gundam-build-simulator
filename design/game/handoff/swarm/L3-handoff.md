# L3 handoff: the engine cradle's trip and the front stays are playable

Branch `swarm/L3`. **Plays:** Left-leg construction STEP 23 to 25 of 33, after "Knee guards": the player turns the leg rear up, sets both walkways HIGH, rides LG-440 in from
the shelf top, bolts it from the walkways, bolts both front stays on from the floor under the leg, and turns the leg back.
Slice 2's points 1 to 3 in [L3.md](L3.md) are done. **Left: point 4's turns by hand, and the review.**

## How it works (`author_leg_armour.py`)
- **Four bolts,** one a foot: model bolts 002, 004, 006, 008 (`cradle.py`, then `raise_ring_bolts.py`; rerunning both gives every other part as before). The shin keeps its eight
  holes; the cradle's feet cover the four empty ones.
- **Heat shield:** `aboard` draws LG-442 and its hardware with the cradle (`drawn_with`): on the shelf, on the hook and on the leg. The right leg shows the same cradle whole, at docking.
- **Front stays:** one part number, the outer one leaning 5.5° (`turned`). Two stand in an end bay of `divider_3`, beside the outer calf hatch, which moved 0.22 m for them.
- `leg_pose: "rear_up"` on a crane task (`STANDS`): `_rear_up_receiving` in `indexed_leg_rail.gd` wants both ends held, leg clamps open, raised, roll 180 **and both walkways HIGH**: once
  the cradle is down the rig is held until it is bolted, so with a walkway LOW its bolts could never be reached.
- `rear_up=True` in `PLATES` gives bolts, and a part carried by hand, `fitting_only`: refused like any gate, never holding the machine (`equipment_registry.gd`). `gate_refusal`
  names the next control that goes. Undo waits for the same state: a stay comes off only rear up. For the cradle, undo says "Leave the engine cradle in place." at any roll, as for every ride.
- The leg stays on its hip and foot clamps after the trip; the outer hatch page gives it back.
- Stages: `turn_rear_up` and `turn_front_up` in `build_stages.gd`. Supplied stays go on while the leg is rear up for the cradle.
- Fly straight from the console to the shelf. Along the transfer lane first, the crane meets the stairs, as it does for the outer shell.

## Next
1. **The turns by hand** in `rear_up_ride_test`: replace the supplied rows (`stages.head_stroke`, `command`, `jog`, `gallery_to`) with the hip wheel, clamp handle, chain, ring and walkway levers.
   `kit/rig_input_section.gd` has `turn`, `clamps`, `chain`, `pull`, `lever`; `leg_rig_input_test` uses each. Then climb to a HIGH walkway instead of `stage_pose`. Stand clear before lowering:
   the lift stops for a player under the leg.
2. **Review:** a fresh `swarm-reviewer`; none has read slice 2. `run_review.py` and the GitHub run pass on 2f683334.

## For other departments
- Build Sequence: `build-steps.csv` and `leg-components-detailed.csv` (from `gen_leg_steps.py`) still say eight H-36140 and W-36 for C02, a separate C03, and A21 at roll 0.

## Found, not fixed
- With the leg raised, the tower's button says "Drive the leg cart to the bay first." while the cart itself waits for the leg to come down. The cart's own line is fixed.
- The cradle's bolts are the foot's M36 × 140, so they come from the foot aisle; their washers from the Legs cabinet.

## Not proven
Look and feel (nothing rendered or played); the climb and the turns by hand in this trip; the coordinator's `stage_sequence_test`; minutes. The engine rings and hanger rails now appear at docking
on the left leg, the whole cradle on the right: new to the hall, nobody has looked at them.
