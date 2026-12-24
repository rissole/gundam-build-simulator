# F3: space for the core, torso, arms and head

Measured by [F3-space.py](F3-space.py) on main `715dcdcc` (Python only; nothing was run in the game).
"Estimate" marks anything not read from the layout, a part list or a model.

**Answer:** the floor fits everything. The parts hall doesn't: it needs about 120 more shelf columns and
has 12 free. A third shelf deck and three aisles in staging would hold it. **Growing the hall moves a zone, so it
needs the user, and the leg lane needs the room first.** The core fits now.

![Workshop from above](F3-space.svg)

## 1. Shelves (one column is 0.8 m; an aisle holds 21)

Aisle 5 has 1 column free and aisle 6 none. The other 11 free columns are in the foot and hip aisles.

| Section | Columns | Basis |
| --- | --- | --- |
| Leg lane, left | 30, plus 12 parts too big for a shelf | sizes from the accepted models |
| Right leg, mirrored parts only | 6 | estimate: 13% of leg rows are handed |
| Core | 4 | budget (section 4) |
| Chest and cockpit | 37 | estimate: as the hip |
| Backpack | 18 | estimate: as the engines, cradle and knee cylinders |
| Left arm and pauldron; right arm | 33; 4 | estimate: a leg without engines and pipes, plus the foot's drives |
| Head | 12 | estimate: as the prototype head |
| **Total, less 24 prototype columns replaced** | **120** (±30%) | |

| Change, in this order | Before → after | Moves a zone? |
| --- | --- | --- |
| Third deck, about 1.95 m up, on all 32 large bays | 2 → 3 large parts a bay: 32 more; the new stock then needs 90 columns, not 120 | No |
| Hall grows east by aisles 7 and 8 | room for 44 → 86 | **Yes: staging** |
| Aisle 9, once the arm cassette is gone | room for 86 → 107 | **Yes: staging** |

The leg lane fills aisle 5 before the torso starts: with third decks, L1's four large parts fit and L3 onwards don't.
If staging must stay, one double-sided shelf fits between the cassette and the right foot store (18 columns, 1.5 m
walkways, one more island). That covers part of the leg lane only.

## 2. Chest, arms and pauldrons

Envelopes: chest 4.80 × 2.85 × 4.32 m, with sockets to ±2.90 m (estimate until F1); pauldron 1.67 × 1.90 × 2.20 m; forearm
1.45 m. Wanted margin 0.10 m. Routes were swept as boxes every 0.1 m against the fixed equipment.

| Item | Before → after | Result |
| --- | --- | --- |
| Right pauldron stand to the thigh plate stand | 0.03 → overlaps by 0.27 m | **Move it (-8.8, 7.3) → (-8.8, 6.2): 0.83 m gap, same zone** |
| Left pauldron stand to the spawn square | 0.45 → 0.15 m | Clears; (-5.5, 5.7) gives 0.35 m |
| Pauldron carry under the upper wing floors | 1.00 → 0.60 m | Clears |
| Pauldrons and chest seated on the robot | nothing fixed within 1.2 m | Clears |
| Hanging arm over the bay towers | 0.07 → 0.05 m | Under the margin: carry both arms 0.1 m higher |
| Arm in the 2.00 m cassette | 0.45 → 0.27 m each side | Clears; saddles need new pads |
| Chest store, west wall / zone edge | 4.20 / 2.25 → 3.95 / 2.00 m | Clears |
| Chest on the rig, between the galleries | sockets pass 0.55 m above a standing head | Clears |

The arms still need the lower wings swung open, as today. Chest parts too big for a shelf stand where the chest store is now.

## 3. What the prepared deliveries free

| Delivery | Floor freed | Crane trips saved |
| --- | --- | --- |
| Core | 1.7 m² | 1 (21 m) |
| Chest | 13.5 m² | 1 (18 m) |
| Backpack | 7.0 m² | 1 (24 m) |
| Arms: cassette and right arm store | 24.9 m² of staging | 2 (38 m) |
| Pauldrons / head | 3.1 / 3.8 m² | 0 / 5 (41 m) |

None of them frees any shelf. The arms matter most: their floor becomes aisle 9. The cassette goes only if Build Sequence
can build the arms without it; until then it moves to x 21.3–23.3, beside aisle 8.

## 4. The power core (pilot): ready to build

**Build it on the heavy module rig's own core saddles, keep its parts in the back corner of aisle 5,
and remove the prepared core and its stand.** No zone moves, no new floor stand or fixture.

| | Before | After |
| --- | --- | --- |
| Parts | none; the core arrives whole | aisle 5, back corner: 1 large bay and 1 cabinet; 1 shelf column at the mouth |
| Build place | none | rig, core saddles (3.25, 13), axis 1.30 m up |
| Prepared core | stand at (-7, 31.3), then a 21.0 m crane trip to the rig | gone, with crane task `core_store` |
| Finished core | rig → rear dock by the existing route | the same route and guide, unchanged |

**Why the rig, not a workbench.** The bench's long hold is a 0.80 m sphere. The whole core needs
1.02 m and the bare body 0.90 m. The rig already has the saddles, the jaws and the crane route.
It is free from the moment the chest is on the gantry until the backpack arrives, which is where the
core comes in the build order. One bench unit is fine if it helps: the longest Ø0.84 m unit a
bench holds is 1.36 m. It costs a 25.5 m walk to the bench and 19.4 m on to the rig, against 16.8 m
straight from the shelf.

**Room to work.** 1.82 m of clear floor each side to the hip galleries (1.26 m past the rig's feet), and
both ends open: nose 0.85 m and flange 1.07 m from the eye.

**What the core design (P2) must keep to**
- **Parts budget, 17 types:** 2 large (each up to 1.70 × 0.75 × 0.60 m), 3 medium (0.78 × 0.60 × 0.50)
  and 12 small (0.55 × 0.37 × 0.28). Identical staves share one place. A Ø0.84 half shell is too
  deep for a shelf, so split the body into three or more staves.
- **First part:** it must span both saddles, 1.10 m apart, so at least 1.26 m long.
- **Bolts:** a strip 25° wide along the top and another along the underside can't be seen from the floor. Put
  bolts on the flanks and ends, or roll the core. The rig has no roll drive today.
- **Jaws:** both reach over the top from the west. They must stand open while the core is built.

**Shelf moves in aisle 5** (20 of 21 columns are full today)

| Bins | Before | After |
| --- | --- | --- |
| CH and BP pins, keys, washers (8 types) | 3 drawer columns, west side at the back | 1 compact cabinet in the first of the three |
| H-24090, S-36140, S-24090 | 1 drawer column at the east mouth | 3 empty drawers of the Legs cabinet (4 of 12 used) |
| Core: large bay | | the 2 columns freed at the back of the west side |
| Core: cabinet | | the empty column on the back wall beside them |
| Core: shelf column | | the column freed at the east mouth |

This uses all of aisle 5's free space, and the leg lane needs some too (section 1). **L1 must not
take the empty back column**; its large parts can go on a third deck.

**Limits:** removing the stand should lower both counts; the game's own check decides (not run).
**Generator edits:** `HALL_STOCK["limbs_torso"]` and the armour kit's first module, kept as a column so no other bin moves; drop
`core_storage`, the `core_store` group, support, task and ride; the core's home becomes the rig.
