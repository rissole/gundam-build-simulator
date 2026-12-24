# L3 handoff: the engine cradle's trip and the front stays are playable

Branch `swarm/L3`. **Plays:** Left-leg construction STEP 23 to 25 of 33, after "Knee guards": the player turns the leg rear up, rides LG-440 in from the shelf top, rides each
walkway up to HIGH and bolts down its side of the cradle, bolts both front stays on from the floor under the leg, and turns the leg back. **All of L3.md is done.** The review of
58e6f301 said merge; the changes after it need a short second one.

## The trip worked by hand (after 58e6f301)
`rear_up_ride_test` (way out, one save on the hook, one up on a walkway half bolted) and `rear_up_return_test` (stays, way back) use every control by real input. The crane, bolts and walks near the
leg are real too; walks between far places are placed, and the way back starts from a supplied bolted cradle. The strokes moved from `leg_turnover_input_test` to `kit/rig_input_section.gd`. Defects found and fixed:
1. **Dead end:** the crane wanted both walkways HIGH first, but a walkway's lever rides on it and its stair closes above LOW. The player could only jump off, and then had no way back up to the
   bolts but a leap from the crane's platform (not tried), because the unbolted cradle held the walkways too. Now the crane comes with them LOW, and they still move while the cradle waits for its bolts (`_rear_load_waits` in `indexed_leg_rail.gd`).
2. **A walkway left HIGH** could be lowered only from one 0.15 m spot on its stair: the end bar was a solid 1.1 m sheet to the aim. It is now one bar, as drawn (`leg_cradle.gd`).
3. **The roll ring** lost the aim to a bolt hole on the leg behind it when a matching bolt was in hand. An aimed pin now wins (`on_work`, as the harness latches).
4. **Front calf stays page** asks for the leg rear up again if it was turned back too soon, and back down for late stays. Undo on a docked leg says "Leave the <last fitted part> on."

## How it works (`author_leg_armour.py`)
- **Four bolts,** one a foot: model bolts 002, 004, 006, 008 (`cradle.py`, then `raise_ring_bolts.py`; rerunning both gives every other part as before). The shin keeps its eight
  holes; the cradle's feet cover the four empty ones.
- **Heat shield:** `aboard` draws LG-442 and its hardware with the cradle (`drawn_with`): on the shelf, on the hook and on the leg. The right leg shows the same cradle whole, at docking.
- **Front stays:** one part number, the outer one leaning 5.5° (`turned`). Two stand in an end bay of `divider_3`, beside the outer calf hatch, which moved 0.22 m for them.
- `leg_pose: "rear_up"` on a crane task (`STANDS`): `_rear_up_receiving` in `indexed_leg_rail.gd` wants both ends held, leg clamps open, raised, roll 180. Once the cradle is down it holds the leg
  still until it is bolted. `cradle_rides` in the generator writes the Fasten page: up, two bolts, down, for each walkway.
- `rear_up=True` in `PLATES` gives bolts, and a part carried by hand, `fitting_only`: refused like any gate, never holding the machine (`equipment_registry.gd`). `gate_refusal`
  names the next control that goes. Undo waits for the same state: a stay comes off only rear up. For the cradle, undo says "Leave the engine cradle in place." at any roll, as for every ride.
- The leg stays on its hip and foot clamps after the trip; the outer hatch page gives it back.
- Stages: `turn_rear_up` and `turn_front_up` in `build_stages.gd`. Supplied stays go on while the leg is rear up for the cradle.
- Fly straight from the console to the shelf. Along the transfer lane first, the crane meets the stairs, as it does for the outer shell.

## For other departments
- C1 (`service_crane.gd`, not touched here): "Secure the Engine cradle before moving the rig." should end "before moving the leg.": the walkways still go.
- Build Sequence: `build-steps.csv` and `leg-components-detailed.csv` (from `gen_leg_steps.py`) still say eight H-36140 and W-36 for C02, a separate C03, and A21 at roll 0.

## Found, not fixed
- With the leg raised, the tower's button says "Drive the leg cart to the bay first." while the cart itself waits for the leg to come down. The cart's own line is fixed.
- The cradle's bolts are the foot's M36 × 140, so they come from the foot aisle; their washers from the Legs cabinet.
- **Cradle bolts 1 and 3** (foot end) show from only 4 or 5 of 37 standing places in reach, 0.1 m apart; bolts 2 and 4 from 27 of 57. The cradle's own body hides them. The aim forgives the leg's own body, so
  any place in reach takes the click. The other pages ask for 10; the test holds these two to 3.
- `leg_turnover_input_test` (65 s) and `calf_armour_input_test` (67 s) are over the 60 s budget on the Mac, as the first was before.

## Not proven
Look and feel (nothing rendered or played); the long walks between the ring, the console and the stairs; `stage_sequence_test` since 58e6f301; minutes. The engine rings and hanger rails now appear at
docking on the left leg, the whole cradle on the right: new to the hall, nobody has looked at them.
