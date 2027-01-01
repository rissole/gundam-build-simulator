# BP1 · After Second engine covers

Main `7e21bfeb7`, 1 January. Read [Current shift](board.md#current-shift), [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) and [BE2](BE2-handoff.md). This is a source and stock audit only. No game changes, test runs, visual review or player verdict.

## What was in play before the bell

Under `game/workshop/assets/boosters`, matching the four catalogues’ `items[].instance_id` to `rest/booster-rest.json` gives 1,012 distinct pieces of 4,243 designed. The offline registry has geometry for 3,945. Its 298 missing instances span 79 numbers. Count installed identities separately from alternate mesh poses.

| Catalogue and stages | Stock across both units | Boundary |
| --- | ---: | --- |
| band, Booster clamp bands | 106 | d1–5. Leave the 32 keeper pieces for d6, then fit the bands open on d7 |
| pump, Booster pumps | 216 | Mounted |
| chamber, Booster chamber rings through Second booster chamber | 318 | Mounted with the second wedge nine holes round |
| thrust, Booster axles through Second engine covers | 372 | Both engines pinned on separate carts. Keep the second Swap |

## First playable slice (completed in BP2)

Insert [Bell](../../../torso/backpack/parts/bell.md) b1 and b2 before Backpack delivery. Build one 38-piece neck and upper ring, supported mouth up. Both bells together need 400 pieces. Main has 294 registered.

1. Inspect private `swarm/M7`’s M21 handoff. Review and copy only `models/boosters/{boosters_bell.blend,output/boosters_bell.glb,src/bell_models.py,src/bell_check.py}` from `49fd060c` onto clean main ancestry. Scan unpacked contents and metadata. Never merge or push the private branch. These supply 92 instances. Add OR-898, OR-884 and OR-1050 from `bell.py` and resolve R-16.
2. Fix BP-253 first. The exported `boosters_small_bell.glb` pin stays Ø16 through the 477–478.5 mm ring seat. The specified Ø15.2 bore overlaps by 0.4 mm radially. Cut a retaining groove in design and model (`models/boosters/src/batch_sets.py`, small_bell). Check the actual shared ring fit before pooling with chest or head. Their meshes differ in thickness.
3. Check [stand E](../../workshop-upper-body/plan.md) against live geometry. At x −0.9, z 2.4 the finished rim leaves just 100 mm to the chamber bed in plan. Reserve the mobile platform approach from b7. Ride BP-251 to a Ø1.2 m turntable 75 mm high. Press four eyes, insert four pins from inside, fit rollers and spring rings outside, then trap the pins with the sleeve. Let the player index the work by its rim. Fit OR-898, ride BP-256 in, screw down all twelve, fit both coolant seals, tube plate, dowel, ring and upper tube seal.
4. Follow [BPI5](BPI5-handoff.md) for regeneration. Add a bell catalogue to `core_parts.gd`, stock and trips to the layout, chapters and stage recipes including the second-engine completion boundary in `build_stages.gd`. Use annular collision. Check real grip, obstruction, seated return before fastening, retention, reload mid-index, each cue and both rides with rider and rigging. Check downstream delivery still starts.

## Following work

[BP3](BP3-interface.md) adds b3–4. The two new chapters bring live booster stock to 1,086 identities. See [Current shift](board.md#current-shift) for review and the next drawing. The private snapshot work and BP-253 fix above are complete.

- b3–11 finish the wall and lip. b12 turns the bell onto a separate three-roller cradle. Offer Swap on bell two. M21 found left catch interference with the nominal transform. Use `Rz(202.5°) × kit.BELL[1]` in booster axes on the left, then the 100 mm quarter-turn climb on each side.
- [Order](../../../torso/backpack/parts/order.py) takes swing arms on the bench through shut (first 68 pieces exported), then spine on the rig through chin (first 37 exported). Both need heavy support. Resolve G-01, N-20 and R-110 to finish those groups. Hang and pin both arms before swivel, gears, beam and [wiring](CABLES-task.md). Close the spine before fitting the hand wheel.
- Follow [fitting](../../../torso/backpack/direction.md) steps 1–17. Prove both cradles, guided engine transfers, axle caps, bands, lower armour, loaded flight, chest hooks, bolts and plugs, tops and full swing before retiring `author_backpack.py`’s six compact steps. Verify Left-arm delivery and reload with both engines attached.
