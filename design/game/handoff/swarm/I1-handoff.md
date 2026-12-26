# I1 handoff: the chest's first stage is data; not yet on shelves, not yet loaded by the game

Branch `swarm/I1`, not pushed (push when slice 2 stands). Slice 1 is done, slices 2 and 3 are not started.

## Done
`tools/author_chest_parts.py [--check]` (7 s) writes `assets/chest/chest-parts.json` and copies the models; its docstring explains the fields. `author_chest_hardware.py` turns screws, washers, nuts, pins and one seal on the core's lathe (`author_core_hardware.py`, `build()` now takes tables; the core's file is byte for byte the same). `test_chest_parts` checks counts against the design's CSVs, seats, order and current files.

- 628 pieces, 150 numbers, 107 page entries from "First beam" to "Neck on". Seats come from the models' own copies; hardware's from the design's solids; the four mounts are placed by `MOUNTS`.
- **The eight model files hold this stage and nothing else,** so copying them whole loads nothing for later. 8.8 MB, with hardware 9.6 MB. The next stage: add its sub-assemblies to `STAGE`, move `LAST`.
- **19 numbers, 67 pieces, have no model** (the script prints them): CH-101, 102, 104 (the first beams, cross beams, keel: **pages 1 and 3 of the stage**), 130, 139, 140, 203, 261, 262, 302, 303, 305, 306, 307, 311, 358, 366, 372, and OR-280, a square frame seal. Most are in Modelling's plain "Flat and straight" and "Round" runs.
- Model against design, by box: seven numbers are over 5 mm, CH-243 by 16. `models/chest/src/placed.py` checks their holes; nobody has looked at the boxes.
- `kg` is the model's volume by the design's density. The design's `carry` decides the class; trolley, hoist and crane are `equipment`.

## Slice 2: aisle 6 and the parts on it
1. `author_workshop_blockout.py`: `DEEP_AISLES["head"]` from [aisle-6.json](../../workshop-upper-body/aisle-6.json) `bays`, west and east; `deep_half()` lays only empty bays at the back, so `back` is new. New kinds `h w f g k l R`, clear sizes in `workshop-upper-body/lists.py` `FURNITURE`; `m` is `core_storage.KINDS`. The bank's 14 numbers go beside `core_storage.SCREWS`. All 150 numbers have a place in the file; `parts_hall()` asserts that stocked ⊆ planned.
2. Generalise `core_storage.shelved()`/`standing()` to take a data file, and `scripts/core_parts.gd` to take a parts path (`PARTS`, `ALIASES`, the static caches), then `_apply_core_stock` in `workshop_content.gd` for both. Merge kinds only where `shared_kinds` doesn't name one.
3. **Decide first: 28 machine-only numbers stand on aisle 6's shelves** (CH-106, 111, 120, 129, 133, 135, 136, 138, 201, 204, 212, 214, 222, 224, 233, 236, 243, 244, 251, 272, 351, 352, 353, 361, 365 with their R and L). `assembly_model.gd` line 79 refuses an `equipment` part without a `support`. Proposal: let an `equipment` kind that has `carry` stand in a bin, and refuse the hand with `_machine_move` ("Move the rib foot with the floor hoist."). The 25 floor numbers need supports or the same rule. So "takeable by real input" holds for pocket, hand and two-hand parts only, until the hoist, lift and trolley of R1 are in.
4. Input test after `core_storage_test`: every hand part taken from its place, card, lit when asked for. `lift_ground` and the layout limits stay as they are.
5. Load cost: measure start-up and web size before and after; `CoreParts.load_sources()` loads all its models at start. Not measured yet; the baseline is commit 956bcb55.

## Slice 3: the assembly check
`order` and `ways` hold what it needs: seat every piece of `order` in the running game, compare with `sources`, then test each arrival along `ways` against what is there, on the meshes. Leave out pairs in `fits`; `design/torso/chest/parts/squeezes.csv` says how deep a squeeze goes. Bench pages (neck, mounts) are drawn in place, so their seats hold; on the bench they are the same offsets. Expect gaps where the 19 numbers belong.
