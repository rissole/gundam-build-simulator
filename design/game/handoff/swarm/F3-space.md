# F3: space for the core, torso, arms and head

Measured by [F3-space.py](F3-space.py) on main `715dcdcc`; nothing was run in the game. "Estimate" marks
anything not read from the layout, a part list or a model.

**Answer:** the core fits now. The chest, arms and pauldrons clear the crane routes and gantry with small moves. **The
shelves don't fit a full breakdown:** about 120 more columns are needed (estimate, ±30%) and 12 are free. Every
measure below together gives room for 88 against 102 (71 to 133 with the ±30%, so only the low end fits). Growing the hall moves a zone, so it needs the user.

![Workshop from above](F3-space.svg)

## 1. Shelves and floor (one column is 0.8 m; an aisle holds 21)

Aisle 5 has 1 column free, aisle 6 none; the other 11 are in the foot and hip aisles.

| Section | Columns | Big parts, standing on edge | Basis |
| --- | --- | --- | --- |
| Leg lane, left | 30 | 12 parts, 17 m² | accepted models |
| Right leg, mirrored parts | 6 | 17 m² | estimate: 13% of leg rows are handed |
| Core | 4 | none | budget (section 4) |
| Chest and cockpit | 37 | 30 m² | estimate: as the hip |
| Backpack | 18 | 8 m² | estimate: as the engines, cradle and knee cylinders |
| Left arm and pauldron; right arm | 33; 4 | 34 m² | estimate: a leg without engines and pipes, plus the foot's drives |
| Head | 12 | 7 m² | estimate: as the prototype |
| **Total** | **120** after 24 prototype columns go | **113 m²** | floor estimate: the leg's share of its outer surface |

The big parts fit only on edge, in plate stands: module and assembly stores are 299 m² with their walkways. Flat, the left leg's
12 parts alone take 36 m².

| Change | Room after it, in columns | Moves a zone? |
| --- | --- | --- |
| Third deck 1.95 m up, on the bays that can take one: at most 16 of 32 (the rest hold tall parts) | 25, against 102 then needed | No |
| Aisles 7 and 8, east into staging | 67 | **Yes** |
| Aisle 9 | 88 | **Yes** |

- **Staging is full today.** Aisles 7 and 8 stand where the cassette, right foot store and pallet rest are. The cassette's
  only other place (x 21.3–23.3) is the right arm store's. So they must wait until the right foot and arms are built by hand. The pallet
  rest has no new place yet: the crane sets the foot rig's empty pallet there, so option "grow east" must find one.
- **The leg lane runs out first.** Of L1's four large parts, three can take third decks in aisle 5 (two of its five large bays hold parts too tall for
  one); the fourth has no place yet, and mustn't take the core's back column; L3 onwards has no place. Until
  staging clears, one double-sided shelf fits there (18 columns, 1.5 m walkways). It moves no zone, but adds an island and splits the
  Limbs aisle, which the user dislikes.
- To close the last gap: fewer part types, or more parts on stands. Count again when the chest's part list exists.

## 2. Chest, arms and pauldrons

Envelopes: chest 4.80 × 2.85 × 4.32 m, sockets to ±2.90 (estimate until F1); pauldron 1.67 × 1.90 × 2.20; forearm 1.45. Margin
0.10 m. Loads were swept along today's routes as boxes. Crane ride platforms were checked at the pauldron stands only.

| Item | Before → after | Result |
| --- | --- | --- |
| Right pauldron to thigh plate stand | 0.03 → overlaps 0.27 m | **Must move** |
| Left ride platform to right pauldron | 0.40 → 0.10 m | **Must move** |
| Both stands: left to (-4.55, 5.55), right to (-10.35, 7.35) | | Same zone. 0.76 m to equipment, 0.44 m to platforms. Check the walk from the stair |
| Pauldron carry under the upper wings | 1.00 → 0.60 m | Clears |
| Chest and pauldrons on the robot | nothing fixed within 1.2 m | Clears |
| Hanging arm over the bay towers | 0.07 → 0.05 m | Carry both arms 0.1 m higher |
| Arm in the 2.00 m cassette, each side | 0.45 → 0.27 m | Clears; new saddle pads |
| Chest store to zone edge | 2.25 → 2.00 m | Clears |
| Chest on the rig between the galleries | sockets 0.55 m above a standing head | Clears; coarse boxes overlap 0.11 m low down (0.35 m today), where the chest tapers |

The arms need the lower wings swung open, as today.

## 3. What the prepared deliveries free

| Delivery | Floor | Crane trips |
| --- | --- | --- |
| Core / chest / backpack | 1.7 / 13.5 / 7.0 m² | 1 each (21, 18, 24 m) |
| Arms: cassette and right arm store | 24.9 m² of staging | 2 (38 m) |
| Pauldrons / head | 3.1 / 3.8 m² | 0 / 5 (41 m) |

None frees a shelf. The cassette goes only if Build Sequence can build the arms without it.

## 4. The power core (pilot)

**Build it on the heavy module rig's core saddles, keep its parts in aisle 5, and remove the prepared core and its stand.**
No zone moves; no new stand or fixture.

| | Before | After |
| --- | --- | --- |
| Parts | none | aisle 5: a large bay and a cabinet in the back corner, a shelf column at the mouth |
| Build place | none | rig saddles (3.25, 13), axis 1.30 m up |
| Prepared core | stand at (-7, 31.3), 21.0 m crane trip | gone, with task `core_store` |
| Finished core | rig → rear dock | the same route and guide |

**Why the rig:** a bench holds a 0.80 m sphere; the core needs 1.02 m. The crane order uses the rig for nothing else between the chest
leaving and the backpack arriving. A bench unit may be up to 1.36 m long at Ø0.84, but walks 25.5 + 19.4 m instead of 16.8.
There is 1.82 m of floor each side to the galleries, 1.26 m past the rig's feet.

**Shelf moves in aisle 5:** the 8 CH and BP hardware types go from three drawer columns into one cabinet in the first of them; the core's
large bay takes the other two. H-24090, S-36140 and S-24090 go into the Legs cabinet's empty drawers; their column becomes the core's
shelf. The core's cabinet takes the empty back column. **L1 must not take that column.**

**Limits for the core design (P2)**
- **17 part types:** 2 large, 3 medium (0.78 × 0.60 × 0.50 m), 12 small (0.55 × 0.37 × 0.28). The Ø0.94 flange takes the upper deck, on
  edge; one body stave type (1.70 × 0.75 × 0.60) takes the lower. A half shell is too deep.
- **First part:** the saddles touch only the two lower diagonal keys, 1.10 m apart along the core. It must carry both keys and be at least 1.26 m long.
- **Bolts:** the floor sees none in a 25° strip along the top and the underside. The jaw posts, 0.08 m off the west flank, hide more;
  line of sight past them isn't measured.

**Decide before building**
1. **Jaws.** Open, they rise only 0.25 m and still hang over the core, and only a crane landing closes them. Upper parts can't drop straight
   in. Recommended: they park clear until the last part is on. That changes an accepted rig, so ask the user.
2. **Order.** The rig accepts the core insert once both legs are docked, so a part-built core could block the chest. Recommended: the first part
   needs the chest secured on the gantry, as the core guide does.
3. **Home.** Recommended: the core belongs to the rig at (3.25, 1.30, 13); its stage starts with the insert fitted, the chest on the
   gantry and the parts shelved.

**Files that name `core_store`:** the workshop generator, `author_core.py`, `workshop_zones.py`, `build_stages.gd`, the crane order and
several tests. Removing the stand should not raise the layout counts; the game check decides.
