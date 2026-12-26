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
  and sets the player at the ladder's top, else on the nearest free floor round the pit (`_ways_out`). Refused only with every
  place taken; it then names what stands at the ladder's top.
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

## Review's points (fourth lead)
1. Buttons and lamps drawn at their own places; `stands_proud` in `chest_lift_input_test` measures them against the case.
2. Frame and boom ochre, bright steel a new dull role `worn`, the kerb the bays' floor paint; what lies in the floor is on its light layer.
3. Way out past the trolley and the mobile platform, by real input.
4. The boom clears for any load on the hook and for the ridden platform (`_crane_near`); `crane_ride_pauldrons_test` flies the real
   left pauldron past it with W held.
5. Raise is not offered at the top, nor Lower at the bottom.

## Not proven
- Point 4's test has not been seen to fail on the old code: that run was cut off by its time limit.
- The new colours: judge the pictures of the run started with this commit. `run_review.py` has not been run on these changes.
- "Step out from under the lift frame." by play: raised, the frame leaves 0.72 m, so nobody gets under it. Only its words are tested.
- The crane's load over the rising frame is a box standing in for it.

## Decided (coordinator, 26 December)
It parks raised, always, before and after its stage. No sliding leaves. It never moves by itself.

## Next steps
1. Judge the pictures `chest-lift*`: arrows, lamps, yellow, dull edges. Run `run_review.py`, then a fresh reviewer.
2. The chest's own steps on the lift.

## For the user, later
- [ ] New text: "Chest lift" with Raise and Lower, "Pit ladder" with Climb out, "Clear the floor beside the pit ladder.",
  "Roll the parts trolley away from the pit ladder.", "Move the mobile platform away from the pit ladder.", "Move the loose <part> away from the pit ladder.",
  "Step out from under the lift frame.", "Step clear of the lift frame.", "Move the loose <part> off the lift.", "Roll the parts trolley off the
  lift.", "Move the mobile platform off the lift.", "Raise the chest lift first."
