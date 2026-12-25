# W3 handoff: the core's place is planned and checked; nothing is built in the game yet

Branch `swarm/W3`. Read [plan.md](../../workshop-upper-body/plan.md) "First playable slice" (nine points and the order gates), then `core_slice.py` beside it: its tables `STOCK`, `BANK`, `WAIT`, `RACK` and `NEW` are the data to build from. `core-homes.csv` gives every part's pickup.

**Done:** real sizes measured from the finished models (`measure_core.py`, compared on every run); 23 columns; no nests; 23 waiting places; yoke's way home from the game's own release point; core's end tied to the chest's seat; screws in the bank; gates listed. `plan.py` and `core_slice.py` both pass.

## Build next, in this order

1. **Aisle 2:** `DEEP_AISLES["foot_2"]` in `author_workshop_blockout.py`. `_runs` already moves its three back cabinets to the new east side. Check signs, `test_workshop_layout.py` and `parts_hall_test.gd`.
2. **Two new column types,** `T`/`t` (tall bay, 1 or half a column) and `m` (21 small drawers over two wide). `WIDTHS` and `_fill` take widths in columns, so half works if the t bays come in pairs. In `part_storage.gd`, `_column` picks the levels by type; `P` already stands a part on one low deck, and `_front_drawer` with its `front` size gives the m drawers their aim, outline and label.
3. **Planned families:** door on 2E 4.25 sits in the aisle's front half, which `deep_half` doesn't fill, so it needs its own list. The rest go in `DEEP_AISLES` (`foot_2` west, `hip_1` west). A family is stocked only once its author lists it, so all can go in now and stand empty.
4. **Six screws** appended to the bank's medium list. Its comment says only shared fasteners live there; reword it.
5. **Waiting rack** as solids with its zone, and its 23 poses in the layout for Integration. Zone `foot` or `module`: it stands at x 8.06 to 8.71, inside `module`.
6. **Button post and stands** by the rig, kept clear in `workshop_zones.py`. The two trolley spots go there as keep-clear floor; TR1 builds the trolley.
7. **Yoke:** new pickup points and the 0.14 m slide need a look at `service_crane.gd`, which this packet may not touch. If the ride needs it, stop and tell the coordinator.
8. **When swarm/C1 is on main:** stock from `core-parts.json`. Old `core_store` and the prepared core stay until the built core replaces them.

L4 edits the storage generators too: merge main first, keep edits local.

## Decisions

- 23 columns, not about 20: the hall's own shelf and drawer sizes, so the core looks like the rest. `plan.py`'s tight packing takes 14, which no furniture in the game can hold. It leaves no spare column in the later, longer hall; the arms' and head's counts are still estimates.
- Bench parts in aisle 2, shell in aisle 3, all screws in one bank.
- Waiting rack at (8.38, 5.75), not by the rig: there it met the left spar's crane task and the later carts.

## Not proven

Anything in the game, and no reviewer has seen this version. Bay fit ignores which face of a plate shows, so set each shelf's rotation by eye against the 80 mm rule. Sizes of finished pieces on the waiting rack come from the design's envelopes, not from the models. Walks are straight runs, not walked. Drawer room is taken from front sizes less the sheet. The reel (Ø480 × 100) is the design's figure, not a model. Ropes clear the chest's rear beam by only 0.055 m until the yoke has slid back: watch it when the ride is built. Putting a finished piece down on the rack is a new action for Integration.
