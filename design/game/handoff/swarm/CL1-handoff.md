# CL1 handoff: the chest's build lift in the game

Branch `swarm/CL1`. Slice A is built: the lift stands in the hall, parked raised, and runs by hand from its pendant.

## What is there
- **Machine:** `game/workshop/scripts/chest_lift.gd`, id `chest_lift`. Numbers, solids and poses come from
  `models/rigs/chest-lift/spec.json` through `author_workshop_blockout.py` `chest_lift()` into `workshop-layout.json`
  `workshop.chest_lift`. World (-7.4, 0, 10.4), not turned.
- **Floor:** four `floor*` boxes round the hole; `hangar_dressing.gd` `_round_hole` cuts the drawn slabs and joint base.
- **Motion:** frame +1.00 to -1.10 at 0.12 m/s; plate `min(0, frame - 0.44)`. Eased 0.25 s up, 0.3 s down, and into the stops.
- **Pendant:** hold E on Up or Down. While held it comes along in the hand and the player can walk onto the plate;
  5 m from the post it lets go. Let go, it swings back under the boom.
- **Way out:** flat ladder in the pit's front wall (the plate passes 15 mm off the wall). "Climb out" shows only in the pit
  and is refused with "Clear the floor beside the pit ladder."
- **Test:** `chest_lift_input_test` (real input, about 50 s). `tests/kit/lift_ground.gd` leaves the lift's own bodies out.

## Failing, needs a decision
`workshop_smoke_test`, layout limits: 76 islands, limit 74. The raised frame and the post with its pack are two new things on the
floor. `tests/layout_limits.json` is "lower only", so it was left alone. Either two islands go elsewhere (Workshop), or the
coordinator allows 76 for this machine. Every other check there passes, narrow gaps included (20).
Passing here: `chest_lift_input_test`, `chest_lift_ground_test`, `gantry_layout_test`.

## Decided (coordinator, 26 December)
It parks raised, always, before and after its stage. No sliding leaves. It never moves by itself.

## Next steps, in this order
1. **Saving.** Nothing is saved: a loaded game has the lift raised. A save made in the pit puts the player under the closed
   plate, where the ladder can't be aimed at. Capture height, or set the player on the floor on load. Starting a stage in a
   running game must raise it too. `saves_in_motion()` true.
2. **Obstruction stops.** The frame and plate stop for nothing yet: loose parts, the parts trolley, the mobile platform and the
   crane's load. Check that the trolley (`parts_trolley.gd` `_floored`) and `mobile_work_platform.gd` `drive` stop at the
   open pit. Red lamp while held. Refusals: "Step out from under the lift frame.", "Move the loose <part> off the lift.",
   "Roll the parts trolley off the lift.", "Move the mobile platform off the lift.", "Move the crane clear."
3. **Boom turning by hand:** it points at the hand while the pendant is held and stays where it was left; to the front when the
   crane comes with a load. Today the boom stands still and only the cable follows.
4. Picture places in `tools/look_places.json` (raised, lowered, pit, pendant), then a look at the shots. No picture has been
   taken of it in the game.
5. `run_review.py`, then a fresh reviewer.

## For the user, later
- [ ] New text: "Chest lift" with Raise and Lower, "Pit ladder" with Climb out, "Clear the floor beside the pit ladder."
