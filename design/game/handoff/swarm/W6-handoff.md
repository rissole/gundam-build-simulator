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

## Generator entries for the first stage
`DEEP_AISLES["head"]`, like aisle 5's entry, sides `west`, `back` (a new list: `deep_half()` lays only empty bays there today) and `east`. **The part numbers, place by place, are in [aisle-6.json](../../workshop-upper-body/aisle-6.json)**, `bays`; `also` lists all places of a number that needs several: the first is the pickup, the others only show stock. The six bins on the old end wall lead the east side by the generator's own rule. Lay every bay; a place is stocked once its number has a model. The last column counts what the first stage takes.

| Side | Front z | Kind | First stage's numbers |
| --- | --- | --- | --- |
| 6W | -8.25 | `h` | 28 |
| 6W | -9.05 | `h` | – |
| 6W | -9.85 | `m` | 1 |
| 6W | -10.65 | `w` | 1 |
| 6W | -11.45 | `h` | 18 |
| 6W | -12.25 | `m` | 20 |
| 6W | -13.05 | `m` | 2 |
| 6W | -13.85 | `m` | 2 |
| 6W | -14.65 | `m` | 2 |
| 6W | -15.45 | `c` | 5 |
| 6W | -16.25 | `k` | 6 |
| 6W | -17.05 | `k` | 2 |
| 6W | -17.85 | `f` | 4 |
| 6W | -18.65 | `f` | 3 |
| 6W | -19.45 | `g` | 8 |
| 6W | -20.25 | `g` | 8 |
| 6B | end wall | `g` | 7 |
| 6B | end wall | `g` | – |
| 6B | end wall | `s` | 2 |
| 6E | -10.65 | `s` | 1 |
| 6E | -11.45 | `s` | 1 |
| 6E | -12.25 | `s` | 1 |
| 6E | -13.05 | `s` | 1 |
| 6E | -13.85 | `t` | 1 |
| 6E | -14.25 | `t` | 1 |
| 6E | -14.65 | `t` | – |
| 6E | -15.05 | `t` | – |
| 6E | -15.45 | `l` | 2 |
| 6E | -17.05 | `L` | – |
| 6E | -18.65 | `R` | 4 |

New kinds, clear sizes in [lists.py](../../workshop-upper-body/lists.py) `FURNITURE`, from the kit's models: `h` = `cabinet_h` + `front_h`; `w f g` = `divider_80`/`divider_166`; `k` = `deck_80` halved; `l` = `deck_160` ×4; `R` = `rack_strip` + `rack_arm`.

| Also | Where |
| --- | --- |
| Bank, aisle 3's mouth | 14 numbers, `bank` in the file; N-36 is in 1W with the leg engines' screws |
| Floor rows CH (beams) and C1 | 39 pieces with place and size, `floor` in the file: number, row, x, y, z, width, height, depth |
| Chest lift C, with its pendant | (-7.4, 10.4); keep x -11.6 to -3.2, z 5.3 to 13 clear |
| Trestles N, shoes, timbers | x -4.62 to -3.62, z 1.5 to 4.1 |
| Floor hoist | (-3.9, 13.5) |
| Thigh plate stands | (-10.05, 3.15) and (-8, 3.15), fronts at z 19.9: out of the lift's ground |
| Benches, trolley | as today |

Lift, trestles and floor hoist aren't in the game yet; whether `models/chest/chest_flat_lift.blend` is the lift was not checked.

## Left
1. **The ridden trips of the five head pieces and two pauldrons** from behind the gantry (`plan.md`, slice 3). Without them the lift has no ground. A packet of its own, before Integration places the lift.
2. A fresh reviewer: none has read this branch.
3. The drawings `after.svg` and `stages.svg` were redrawn by the script but not looked at. Socket stand and trestles were swept by the crane to the lift only; the way from trestles to the socket stand, the foot's turn on its timbers and the ridden deck there were not.
