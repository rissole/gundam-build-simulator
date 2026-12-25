# W6 handoff: a place for every chest part

Branch `swarm/W6`. The brief's three deliverables, what is settled and what is left. Read this, `workshop-upper-body/plan.py` (`FACES`, `new`, `path_to`, the feeds near `for k,w,h,d in [('sockets'`), then `homes.csv`.

## Settled
- **`list-sizes.json` was stale,** so nothing ran (`KeyError ('hatch', 'hinge-arms')`). Measure again with `python3 measure_lists.py chest` (one book, minutes, in the background).
- **Socket stand S moves** to the free strip between the west walkway and the hip's stands: (-0.975, 5.65), 2.2 wide (what it needs while it turns) × 2.8. At its old spot only 1.8 is free between the spawn and the walkway.
- **Trestles get a place of their own,** x -4.62 to -3.62, z 1.5 to 4.1: the old socket stand's spot, with the neck's foot on its timbers behind them. They no longer take turns at E.
- **Booster stand E** goes 1.0 north, to (-0.9, 2.4).
- **Chest armour's long racks choose first** in `plan.py`, and aisle 5's east side from -13.85 is its last resort. 5E -11.45 to -13.85 holds LG-501-L and LG-502 today, which the old script took for free.
- `where` "socket stand" now goes to S.

## Store stands and jaws
The jaws that stand in the loads are **not on the store stands.** They are on the heavy module rig's inserts (`bulky_jaw_chest_*`, `bulky_jaw_core_*`, `bulky_jaw_backpack_*`, the head's); `chest_store`, `core_store`, `backpack_store` and `head_*_to_fixture` are the names of the trips to that rig.
- **Chest from pieces:** it goes from the lift straight to the waist. The stand `chest_store` (-7, 27.5), the insert `bulky_insert_chest` with its four jaws, and the trips `chest_store` and `chest` from the rig all go, once the built chest lands. No jaw fix needed.
- **Stay until their own builds:** `core_store` with `bulky_insert_core` (built core), `backpack_store` with `bulky_insert_backpack` (built boosters), the five head stands with their inserts (head). While they stay their jaws need the hip's way of opening, 500 mm straight back.

## The first chest stage
In build order (`design/torso/chest/parts/whole.csv`) the skeleton stands on the base and its mounts, and the neck is built between the base and the skeleton. So the first stage is base, mounts, neck, skeleton: from "First beam" to "Neck on".
It needs: aisle 6 deep (`DEEP_AISLES["head"]`), lift C (-7.4, 10.4), trestles N, beam row CH, large hand pieces C1, the four benches, floor hoist, parts trolley. Not S, clamps, lead bed, dock or cockpit shelves.
The head's and pauldrons' stands now stand in the lift's ground (x -11.6 to -3.2, z 5.3 to 13), and their new spots behind the gantry are still unproven for the ridden crane (`plan.md`, slice 3). **This is the first blocker for Integration.**

## Left
1. Run `plan.py` to PASS, then `homes.csv` and the four drawings follow by themselves.
2. The generator table for the first stage: `plan.py --slice "chest frame"` and `"chest screws"`, cut down to the numbers of `base mounts neck skeleton`, as in [W5](W5.md) section 2; furniture kinds h k v w f g l r R per `core_storage.KINDS` with the kit's models (`models/workshop/output`: `cabinet_h`, `front_h`, `divider_*`, `rack_arm`, `rack_strip`).
3. The ridden trips of head and pauldrons from their new spots.
4. `plan.md`: new places above, counts, the two "Open, for the Workshop lead" points.
