# The floor for the arm mast and the hand bench

The two north workbenches moved on the WS7 trial. The mast and rolling bench still need the ready-made arm stores to leave. The diagram predates move 4 and the two turned glove stands. Hall metres, x east, z towards the gantry. [Bench](../rig-redesign/hand_cart.md), [mast](../rig-redesign/mast_cart.md).

![The hall's east end](hand-bench-floor.jpg)

## Settled

| What | Now | Settled |
| --- | --- | --- |
| Arm mast, middle | – | **x 23.29, z −4.78** |
| Workbench 3 | x 18.0–20.6 | **x 17.09–19.69** |
| Workbench 4 | x 20.6–23.2 | **x 19.69–22.405** |
| Stands E, F, G, H | x 18.65, 19.95, 21.25, 22.55 | x 17.74, 19.04, 20.34, 21.64 |
| Hand bench, waiting | – | Frame x 22.435–24.145, z 0.48–2.82 |
| Hand bench, pushed in | – | Same x, z −1.82–0.52; travel 2.30 |
| Its two handles | – | Out to x 22.32 and 24.26, only above 1.45 m |
| Workbench 4 extension | – | Worktop and east leg out 0.115 m, no guard |
| Its lane, kept clear | – | x 22.405–24.175, z −1.82–3.5 |
| East glove stand | – | x 24.9975, z −0.53. Player at (25.47, 0.12) |
| West glove stand | – | x 21.5825, z −0.53. Player at (21.11, 0.12) |
| Mast's button post | – | Middle x 22.04, z −5.70, joined to the mast's right foot |

Workbenches 3 and 4 go **0.91 m** west, z unchanged. Workbenches 1 and 2 stay.

## No rule changes

A gap is under 0.05 m or at least 0.75.

- **Bench to the crane column's foot:** 0.755, so no guard there.
- **Workbench 4** ends 0.030 m from the waiting frame. Its long hold and stand H stay centred as before the extension. The west handle projects 0.085 m beyond the worktop edge in x. Check its moving clearance with actual work on H.
- **The mast's 11th narrow gap was its button post.** Free-standing, it was too near either the mast's right foot (0.67) or the right foot's pallet (0.25 and 0.52, in the game). It now stands at mast (1.25, −0.92), joined to the mast's foot by a low beam: one solid, x 21.92–22.31, z −6.10 to −5.58. The gap is gone. The requested player position (2.45, −2.00) puts the centre at hall x 20.84. The empty stand brace ends at x 20.633. The 0.26 m player needs at least x 20.893. The chest-base walk stopped at 20.894 with the bench in either position. Stop at x 21.05, z −6.78 (mast 2.24, −2.00), with 0.157 m spare at the brace. Approach east of the west glove at x 22.05, then head north at x 21.46. Keep the button post fixed.
- [Standing view at x 21.05 (left) and 20.90 (right)](mast-control-walk.jpg). From y 1.63 at z −6.78, rays hit both button caps at their hand points (Up/Down 1.620/1.470 m and 1.719/1.564 m respectively) and both hand-chain strands near y 1.705 (within 0.82 m). All inside the workshop's 2.35 m reach. At 21.05 the far strand crosses the left rims but leaves both arrows visible. At 20.90 the buttons are clearer but only 7 mm remain at the brace. Blender used the RM1 mast, hooks, stowed bar and kit controls in isolation. Check interaction targeting in the hall once integrated.
- **Both gloves** face the mast per `swarm/RM1`. Use hall x = 23.29 − mast x, z = −4.78 + f. Feet are 0.185 × 0.24 m at (±1.7075, 4.25). The player's opposite signs for the two hands place them outside the stands at (∓2.18, 4.90). The east stand has 0.760 m to the wall and the pushed-in bench. At the west glove the nearest pallet corner (20.80, −0.34) lies 0.55 m from the player's centre.

## Player positions

With the bench in, keep x 21.91 and 24.67 clear from z −1.60 to −0.90. Approach the handles at x 21.99 and 24.59 from z −0.33 to 0.52. Behind the bar, keep x 22.69–23.89 at z 0.87 clear, shifting to z 3.17 when waiting. The player radius is 0.26 m. Carry a finger end first through the east passage. A 1.39 m broadside load cannot turn through the gap.

## The fingers' stock

Reserve the west face of aisle 7 against the back of the foot shelves, x 12.20–12.80, z −5.05 to −1.05. Face east. Keep the trolley path south of it. Five 0.8 m columns run from the mouth northwards. Pick from x 13.40 and leave via z 0.55 for E or F. This adds no freestanding rack.

The brief says 43 numbers. The current [stock list](../../arms/parts/whole-stock.csv) has 44 with finger or thumb allocations. Allow for all 44 until reconciled. First column for the thumb yoke and lead with upright slots for the 1.268 m finger leads, second for the long cheeks, two for the smaller parts, last for small hardware and overflow. Ten numbers a column is a planning allowance. Check actual bin sizes and quantities for both hands before releasing stock.

## The engine stand is no trap

An empty engine stand holds a player who only walks. One jump gets him out: ten of ten tries in the game, standing and running, four sides and one corner. Its rim is 0.75 high, a jump 1.00. The earlier test only walked. Nothing to close.

## Openings in the floor

`hangar_dressing.gd` `_floor` draws the floor: 4 m slabs 80 mm thick, over one dark base from 20 to 180 mm down. The hall layout's own slab, `floor`, is hidden and only holds feet up. **It stays whole:** nobody trips in a groove, and the bench's ribs and latch need no collision below the floor.

| Opening | x | z |
| --- | --- | --- |
| West rail | 22.455–22.515 | −1.78–2.57 |
| East rail | 24.065–24.125 | −1.78–2.57 |
| Latch socket, pushed in | 23.23–23.35 | 0.01–0.13 |
| Latch socket, waiting | 23.23–23.35 | 2.31–2.43 |

- They go in the layout as `floor_openings`. `_round_holes` cuts each slab and the base round all of them, as `_round_hole` does for the chest lift's pit. All four lie in the two slabs between x 22 and 26, z −5 and 3.
- The openings go right through both layers, so the bench's model brings the rails and the lined sockets.
- The Foot Bay's painted border (`BayLines`) crosses both rails at z 1.2. Stop it at the lane's edges.

## Integration order

1. The north row shift, routes and extension are already in this trial. The existing A views look at the unchanged south row. The east wall view still stands between the rows. The jig panel stays in the audit.
2. Retire the ready-made arm stores with the detailed arms. Only then use [the lane patch](hand-bench-lane.patch), with the rails and lined sockets installed. Applying it now puts the right arm store outside staging and on the lane. Regenerate the layout and run the zone and smoke checks. Keep all limits.
3. Fit and count the actual mast, stands, cart and shelves. Prove the two arm trips, moving handle clearance and finger carries again.

## Walk results

The WS3 kit with updated boxes, the hand bench outline and the real player measured 64 islands waiting and 65 pushed in, with eight gaps. Adding the pallet at its rest brought both to ten gaps. In the actual chest-base stage with the stand empty and the arm floor mocked up, the counts were 62 and 63 with ten gaps. Both gloves, both sides of the bench, the handles, the bar and all five shelf positions were reachable empty handed. These are waypoint checks. The player can coast past the point on release.

See [WS7](../handoff/swarm/WS7-handoff.md) for the scratch walks. The model, controls and stock are still future work.

## Arm mast stage correction

[Two cart routes in plan](arm-cart-way.jpg). The WS6 layout already places benches 3 and 4. Moving them again made a false walking lane. Walk round the east end now, between the parked bench frame and the crane base (0.76 m). The arms ride above head height. Cross the flush strips at z −0.105 with the cart broadside, move north at x 22.76, then turn at (23.29, −1.72). The pusher clears the bench even at the end of the turn. Both loads use this way.

The west glove stand moves up the aisle to z −2.70 to free the crossing. Pass west of it at x 21.12. Keep the east one where it was. The insert rest moves 0.10 north to z −4.47, leaving 0.785 to the trestle nose. The hand chain belongs to the fixed hoist, 50 mm further inboard to leave the walk past the toe. The stage checks the starting floor against the unmodified layout limits.
