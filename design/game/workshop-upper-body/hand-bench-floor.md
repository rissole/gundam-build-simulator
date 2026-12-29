# The floor for the arm mast and the hand bench

Settled on 29 December 2026, not in the game yet. Apply it after `BPI4` and `L8` are on main. Hall metres, x east, z towards the gantry. [Bench](../rig-redesign/hand_cart.md), [mast](../rig-redesign/mast_cart.md).

![The hall's east end](hand-bench-floor.jpg)

## Settled

| What | Now | Settled |
| --- | --- | --- |
| Arm mast, middle | – | **x 23.29, z −4.78** |
| Workbench 3 | x 18.0–20.6 | **x 17.09–19.69** |
| Workbench 4 | x 20.6–23.2 | **x 19.69–22.29** |
| Stands E, F, G, H | x 18.65, 19.95, 21.25, 22.55 | x 17.74, 19.04, 20.34, 21.64 |
| Hand bench, waiting | – | Frame x 22.435–24.145, z 0.48–2.82 |
| Hand bench, pushed in | – | Same x, z −1.82–0.52; travel 2.30 |
| Its two handles | – | Out to x 22.32 and 24.26, only above 1.45 m |
| Guard on workbench 4's end | – | x 22.29–22.405, z 1.35–2.15, 0.80 high |
| Its lane, kept clear | – | x 22.405–24.175, z −1.82–3.5 |
| East glove stand | – | Middle x 24.9975, z −0.53, by [the glove's page](../rig-redesign/mast_glove.md) from `08f44058`; all of it inside 0.185 across |
| West glove stand | – | Middle x 21.5825, z −0.53, worn from its west side, by the same page. The older places under "No rule changes" are out |
| Mast's button post | – | Middle x 22.04, z −5.70, joined to the mast's right foot |

Workbenches 3 and 4 go **0.91 m** west, z unchanged. Workbenches 1 and 2 stay.

## No rule changes

A gap is under 0.05 m or at least 0.75.

- **Bench to the crane column's foot:** 0.755, so no guard there.
- **Workbench 4 keeps one guard.** Its end is 0.145 from the bench's frame, too wide to count as closed and too narrow to walk. Plain slate box steel, two posts and two rails, no stripes, no text. Closing the gap with the workbench instead puts the handles over the worktop, 0.03 from the work on stand H.
- **The mast's 11th narrow gap was its button post.** Free-standing, it was too near either the mast's right foot (0.67) or the right foot's pallet (0.25 and 0.52, in the game). It now stands at mast (1.25, −0.92), joined to the mast's foot by a low beam: one solid, x 21.92–22.31, z −6.10 to −5.58. The gap is gone. The player works it from (2.45, −2.00) once the right foot has left its store.
- **East glove stand:** mast (−1.7075, 3.75), turned round. The player wears the glove on its outer side, at hall (25.47, −0.58). The stand has 0.75 to the pushed-in bench and to the wall, so all of it has to stay inside mast x 1.605 to 1.80. No box at the wall.
- **West glove stand:** not turned, mast x 1.7075, f 4.11, all of it at f 4.48 or less, so that it keeps 0.75 to the bench's handle (calculated). The player stands behind it at hall (21.57, 0.47). The outer side is no good: the empty pallet on its rest leaves 0.53 there. If the view from behind fails, the pallet's rest has to move.

## The bench's east side

- **Empty handed:** the player's body is 0.52 wide, so it has 0.12 to spare on each side of the 0.755 m gaps.
- **With a finger,** end first only: 0.15 each side of the finger. Across the arms (1.39 m) it doesn't go through.
- **The glove stand is in the lane** the bench's lead asked for (x 24.26–25.6, z −1.4 to 1.4). He stands at about x 24.52 there, not 24.67, and reaches every place.
- **A few more centimetres:** 0.035 at most, by moving mast, bench and workbenches that much further west. Then the west glove stand is 0.75 from the pallet's rest. Not worth another move.
- **More than that** needs the east glove off the floor: on an arm from the wall that folds away. That would clear the whole lane, and is a new model and a new control.

## The fingers' stock

The parts for five digits are 43 part numbers. They go on the shelves at the **mouth of aisle 7**, the arms' own aisle, x 12.2–16.25, about 11 m from workbench 3: five columns at the plan's ten numbers a column. No new island. Under the workbenches is kept open for dropped parts, and a rack behind workbenches 1 and 2 would stand in the work on their stands. Shelf by shelf it is not laid out yet; aisle 7 opens with the arms.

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

## Order

1. [hand-bench-floor.patch](hand-bench-floor.patch), after `BPI4` and `L8`: the two workbenches, the walked paths in seven tests, and the foot jig's old panel out of the zone check (it is no longer in the game). Then run `author_workshop_blockout.py`, `author_foot_build.py` and the first again.
2. [hand-bench-lane.patch](hand-bench-lane.patch), with the arm mast: the floor openings, the zone `arm_mast`, the lane and its guard. The right arm's store stands on the lane until then.

By hand, with the second: leave out the corner mark `foot_mark_1_0` (x 24.5, z 1.3), stop the Foot Bay's border at the lane, model the guard. With the first: camera places `workbench-close`, `bench-stand`, `wall-foot-bay-east` in `look_places.json`.

## Proof

In a scratch run of the game with both patches in, the arm stores out, the mast, glove stands and arm cart as plain boxes, and the bench by its brief's boxes.

- **Player's body:** 39 checks with the bench pushed in and 23 with it waiting, none failed. Empty handed he walks to every working place on both sides and behind, and back. The bench goes all the way out and in with him leaning left, right or straight on its bar. The jump through the waiting bench ends free.
- **Hall check** on the layout, no rule changed: the only new entries are the ready-made right arm's store, which leaves when the mast comes.
- **Narrow gaps:** 10 with the bench waiting, limit 10. Pushed in 11: the west stand was 0.69 from the bench's handle, before it went to f 4.11.
- **Islands: over the limit.** With the mast 69 pushed in and 68 waiting; the limit is 65 plus 2 for the chest lift. Not solved.
- **East side again,** with the stand turned: walked to the glove, to the bench's places and back, bench pushed in and waiting. **West side:** walked to the glove with a stand-in for the empty pallet on its rest.
- **Carries,** with the bench waiting: the chamber's haul and carry, the pump frame and the clamp band pass, 105 checks. The runner itself ended in FAIL because scratch test files were added while it ran; run them once more when the patch goes into the game.

Not proven: a finger in hand in the game (only a search on paper), the arm cart's way and the crane with the glove stands at their last places, the robot's own room there, the pallet on its rest in the game, the bench's controls, `pitch_build_test`, whole stages, the guard's model, and the look.
