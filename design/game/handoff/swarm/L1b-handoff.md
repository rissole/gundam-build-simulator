# L1b handoff: the calf's sides are built, for whoever builds L3

Branch `swarm/L1b2`. **Plays, all by hand:** side stays (A13, A14), inner shell and hatch (A17, A18, A20), outer shell and hatch (A15, A16, A19). Left-leg
construction STEP 23 to 29 of 30, before the kneecap bracket. Still appearing at docking: front stays (A21, yours), front plate (A22, A23, after A00).
Proof: `calf_armour_input_test` (aim, clicks, E, the crane ridden, a save with half of each shell's screws), `leg_rig_input_test` (hip wheel, clamp handle
and walkway lever from their stands), `leg_armour_test` (paths, noses through the shell's window), `foot_rig_refusals_test` (refusals, part-built legs too).

## How the outer side works
- Rows on "Deliver the Outer calf shell": hip clamp closed, leg clamps open, left walkway LOW, then the ride. "Outer calf hatch" ends with leg clamps closed, hip clamp open.
  Those two rows stay done once the leg is in its hip.
- `clamps` in `STANDS` (`author_leg_armour.py`) becomes `leg_clamps` on the crane task; `receiving_error` (`indexed_leg_rail.gd`) reads it: "open" for the outer shell,
  "either" for the inner, closed for everything else. Clamps count as open only while the hip and foot clamps grip.
- A leg still being built may now open its leg clamps once both ends are held; a built one still says to dock it. Lift and roll were already allowed part-built.
- `build_stages.gd` `hold_by_ends` and `back_to_clamps` do the same for stages; `_transfer` calls the first by itself.
- The clamp handle goes **up** to open on a lying leg and down at the hip; `command_label` says which.
- The shell's `cells` leave the nose window open. The hatch goes on with the leg clamps open or closed.

## For A21, front stays, rear up
- Hand fitting has no posture rule: give the slots `requires_state` (raised, roll 180), or the bolts go in through the leg (`L1b-access.md`, "Recommendation").
- `_raise_first` in `indexed_leg_rail.gd` is what HIGH walkways say on any leg not yet raised.
- Manual rows for lift and roll exist (`lift:up`, `roll:180`, `gallery_l:high`); copy how `hatch_and_clamps` appends rig rows and gives them a `completed_by`.
- The shells reach 1.56 m from the roll axis, the walkway edge is at 1.65 m.

## Storage
- Outer shell on top of `divider_1` at (-8.05, 2.9, -2.75), mirror of the inner one on `divider_2`. Outer hatch on `divider_3`'s front end, centred; pin with its twin.
- **Kept for LG-480 (two, 0.21 x 2.08 x 0.19):** the same end, 0.44 wide. Add `["LG-480", .44]` after the hatch in `END_BAYS`; the pair then centres itself.
- **Kept for LG-400 front plate:** on top of `divider_2` behind the inner shell, (-4.0, 2.4, -6.0), platform +x, 3.6 out, `clearance` 1.3, `deck_y` -1.35. Clear at the shelf only.
- Keep `up_y` at 6.88: higher, the parked platform stops the lower gantry closing. Crossing at 7.1. No layout limit was raised.
- To the outer shell fly straight from the console. Along the transfer lane first, the crane meets the stairs at (-8.2, 6.7).

## How to add a part
`PLATES`, `STANDS`, `END_BAYS`, `KIT_ROTATIONS` and the pages in `author_leg_armour.py`; then `leg_trips` in `build_stages.gd` for a crane part.
Regenerate in order: `author_leg_armour.py`, `author_workshop_blockout.py`, `author_visual_models.py` (runs Godot).
Tests that take the new part: `leg_armour_test` `PATHS`, `calf_armour_input_test` `CALF`, `hip_order_freedom_test` (trip order).

## Not proven
Look and feel (nothing rendered or played); the coordinator's `stage_sequence_test`; `crane_ride_journey_test` (expensive, edited but not run).

## Harness latches (from slice 1's fix)
- In `targeting.gd` an aimed latch that shows and is ready to work beats a connection the hand holds nothing for. One hidden or refused
  leaves the bolt holes alone.
- Open behind the bolted stays, latches 3 and 4 answer from 8 of 69 and 14 of 72 places; about 30 really see them. The inner stay's
  collision boxes are coarser than the stay as drawn.
