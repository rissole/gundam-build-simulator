# JT2 handoff

## Done

- The packet followed JT1's handoff directly. Reviewed d94c67b65. No unfinished JT2 checkpoint was present.
- 465bd92e5 groups 40 cases into 12 disjoint picker ranges. Four runner contracts passed. The section split stays intact.
- c4cfda43a checks the hoist pivot and 1.5 m roll at each whole degree from −10 to +10 in both directions.
  All 34 placements had a route both ways. The four old stair hits clear at +3° through +10° for CH-107__002,
  +2° through +10° for CH-201__004, +3° through +10° for CH-204-R__002 and +1° through +10° for CH-204-L__001.
- 9b0021fb3 checks the loaded pickup to lift-off or waypoint one and keeps pad headroom throughout.
  The trip, station and mounted prerequisites identify contacts. The ride's mating allowance is unchanged.
- Left calf steps 17 and 20 seat on the leg carrying the locked ankle braces. They are captive on the shin,
  separate physics bodies on the receiving leg. Step 24 fits the shroud directly to that leg.
  Right-leg construction step 4 requires the mounted foot under the shin. Those seating contacts no longer fail.
- Headless scratch run with contact logging and staged saves on this branch, based on main 62.
  All 88 crane and 34 hoist trips reached once. No script errors. Four groups passed, eight failed.
  **61 obstacle reports on 27 crane trips.** The added pickup checks account for 27 reports. No gameplay edits.

## Pictures

All under `$SWARM_SCRATCH/JT2/`. These are overhead projections of physics bounds. Red dots mark sampled contacts.
Depth is the largest sampled distance in that view. Overlap in plan alone does not establish a clash.

- `rig.png` shows 30 hits on approach. Chest delivery and Backpack delivery step 1 both have the correct inserts
  and release 1.0. The open jaws move up into the load path. Head fitting steps 1, 5, 8 and 11 and Head sensor
  fitting (Face step 5) also meet open jaws before seating. The ride test's WAY_OPEN already records the jaw issue.
- `legs.png` shows the hanger meeting the balcony and rail and the rider envelope meeting the deck during
  Left-leg docking pickups 19 and 21. Left-leg construction 2 and 8 and Right-leg construction 4 and 9 still
  graze cart noses on approach before the seat stroke. Sweep only. The earlier ride review found drawn clearance.
- `hanger.png` shows pickup hanger posts at the floor in Chest base 1, 2, 4 and 5, Chest base floor 11,
  Shoulder beam 5 and Top frame 1–6 and 11. Top frame 11 is sweep only. Shoulder beam 1 meets the chest rack.
- `history.png` shows both requested failures. Used the neck build from fea7065e2 in scratch with the respective
  trestle and crane layout data, supplied preceding work and called the same trip probe.
  4376a231f Neck box step 7, neck_spoke waiting against teleporter pad. The pickup also hits Shelf_ch-356.
  fea7065e2 Booster thrust frame step 5, axle_2 seat platform against Neck box on the trestles.
  The bare trestles clear. The finished box obstructs the platform. Both final trials ran without script errors.

## Limits and next steps

1. Check the rig jaw stroke first, then the balcony and hanger clearances against drawn geometry and real input.
   Flight after lift-off, hoist driving and player access remain unproven. Five sweep-only reports stay red.
2. Check the 90 s budget per group on GitHub. No speed measurements were taken.
3. Main 64 (4d6fd2c83) still lacks chest_neck. Once both builds land, use
   `python3 game/workshop/tools/join_branch.py main` on this branch. Keep the inventory split.
   Register new trips, observe the neck's supplied pages and direct nest transfer, and rerun the affected groups.
   Verify the spoke's source shelf ownership and rerun the axle with the finished box in place.

## Questions

Do the low hanger posts actually clip the drawn floor, and is there space for the rider under the balcony?
The probes retain these hits until checked. No limits or gameplay geometry changed.
