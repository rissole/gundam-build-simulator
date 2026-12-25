# W1c: the workshop plan, third round (Astra)

**Launched 2026-12-25.** Parts lists, read only: backpack `../BP1/design/torso/backpack/parts/storage.csv` (count, size, weight, place), `whole.csv` (page order, where each page is built) and "Limits for others" in its `direction.md`; chest `../M3/design/torso/chest/parts/*.csv` (use this copy, not `../CH1`, which is being edited); core `design/torso/core/core-components.csv`.
Rules of [W1](W1.md) and [W1b](W1b.md) stand. Write only in `design/game/workshop-upper-body/`.

A reviewer checked round 2. Machine layout: accept with fixes. Storage: once more.

## Fix the machines

1. **The leg members have places on the floor** (both shins, forks, left spar and the rest) at x -10.5 to -3, z from 18.5. They are in `crane.tasks` of the layout JSON, outside `workshop`. The lead bed and beam beds 0 and 1 stand on them. Read every task's pick, contact and
   path as obstacles, and move the beds.
2. `workshop_zones.py`: the leg-member corridor allows 3.0 m; the armour stand is 3.9 and beam 0 is 3.2. The socket stand enters the spawn keep-clear by 0.15.
3. **Ride decks hang 1.4 to 2.3 m below their load** in the game. Sweep them there: at -1.72 the bell trip's deck cuts 0.04 into the chest. Give the core trip more than its 0.100 to the hip galleries.

## Redo the storage

4. **Every aisle keeps 2.85 m clear.** That rule and its test stay. So racks are 0.6 m deep; long parts lie along the aisle, never end-on into a deep rack. If the honest count passes 162 columns, first use end walls and floor beds, then deepen the hall by the smallest amount, and say how much.
5. **Respect the rack:** no part or drawer crosses a post; 3 mm between pieces in a drawer and 15% headroom; 30 mm round each part in a slot; a plate shows at least 80 mm of itself. The reviewer found 370 faces across posts, 311 of 578 small drawers too full and 75 plates showing less than 80 mm.
6. **Boosters from BP3's lists,** each engine counted. **Arms and head at the chest's density,** 15 numbers a column, with 30% growth.
7. **Hardware near its use.** 130 of the chest's 134 hardware numbers aren't used by the core, and 83 serve one list. Chest hardware goes at aisle 6's mouth, or aisle 5's for the armour stand. One home a number still holds. Expected: lift 45.8 → 26 m, dock 55.3 → 38, track 36.3 → 22, armour stand 53.6 → 37.
8. **Leave leg and foot stock where it is** at the mouths of aisles 1, 2 and 5: moving it back 4 to 10 m isn't needed and adds 8 to 21 m a trip.
9. Slice 1 is in the game ([W2](W2.md)): aisle 3 deep and one hardware bank at its mouth. Read `game/workshop/assets/workshop-layout.json` again and start your slices after it. The left knee cylinders are taking the places aisle 1 keeps for them; leave those free.
10. **New since round 2:** the backpack's loose floor stands, hoists, rig inserts, bell cradles and three rides (its "Limits for others"); 18 more chest part numbers; the chest's armour stand has clamps that hold a plate while it is screwed.
11. **The core is built into the game next.** Make its place (stands, benches, shelves, ride) one slice that can be built before anything of the chest, list it first, and give exact positions.

plan.py must draw the same files on every run, and its checks must include 1 to 7.
