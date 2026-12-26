# CL1 handoff: the chest's build lift in the game

Branch `swarm/CL1`. Slices A and B are built: the lift stands in the hall, parked raised, runs by hand from its pendant, is saved, and stops for what is in its way.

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

## Slice B: saving, stops, boom (26 December)
- **Layout limit:** `tests/layout_limits.json` `machines` lets the lift add its own two islands; no other machine, never more.
- **Saved:** height and the boom's turn, live also while it runs; a rider is saved where they stand on it. A stage start reloads
  the workshop, so the lift is raised and the player is on the floor.
- **Stops:** `_obstruction` (3 cm ahead). On the closed plate the parts trolley, the mobile platform, the crane or a loose part
  over the edge refuses Down from the start. While held up the lamps are red and the reason is a toast; let go, they are green.
  Pressing E on a refused button gives no toast, only the prompt (the 28 October rule).
- **Open pit:** the trolley stops at the edge by its own floor check, the mobile platform by `pit_error` ("Raise the chest lift
  first."). A load flown on the crane stops at the hall's floor, never in the pit.
- **Boom:** turns after the hand from -15 to 180 degrees and stays there; to its front when a load on the crane is within 4.5 m.
- **Tests:** `chest_lift_guard_input_test` (30 checks, about 50 s) besides the two from slice A.

## Not proven
- The boom going to its front for the crane: nothing brings a load here yet.
- "Step out from under the lift frame." by play: raised, the frame leaves 0.72 m, so nobody gets under it. Only its words are tested.
- The crane's load over the frame is a box standing in for it.

## Decided (coordinator, 26 December)
It parks raised, always, before and after its stage. No sliding leaves. It never moves by itself.

## Next steps
1. Look at the pictures `chest-lift*` (`tools/look_places.json`): taken in GitHub run 51880887335, nobody has judged them yet.
   Correct what looks wrong in the lift's own drawing code, then a fresh reviewer.
   `run_review.py` failed on `leg_armour_ride_test` (it walked through the lift) and the foot stage's reach check (it knew one floor
   piece of four). Both are fixed and pass when run alone; the whole review has not been run again.
2. The chest's own steps on the lift.

## For the user, later
- [ ] New text: "Chest lift" with Raise and Lower, "Pit ladder" with Climb out, "Clear the floor beside the pit ladder.",
  "Step out from under the lift frame.", "Step clear of the lift frame.", "Move the loose <part> off the lift.", "Roll the parts trolley off the
  lift.", "Move the mobile platform off the lift.", "Raise the chest lift first."
