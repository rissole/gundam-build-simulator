# F3: space for the core, torso, arms and head

Measured by [F3-space.py](F3-space.py) on main `715dcdcc` (Python only; nothing was run in the
game). "Estimate" marks everything that isn't read from the layout, a part list or a model.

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

This uses all of aisle 5's free space, and the leg lane also needs some (section 1). **L1 must not
take the empty back column.**

**Limits:** removing the stand should lower both counts; the game's own check decides (not run).
**Generator edits:** `HALL_STOCK["limbs_torso"]` and the armour kit's first module, kept as a column so no other bin moves; drop
`core_storage`, the `core_store` group, support, task and ride; the core's home becomes the rig.
