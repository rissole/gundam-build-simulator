# CM1 handoff: the chest's models in the game's data

Branch `swarm/CM1`, with main's batch 30 merged. The local branches `swarm/M3` (models, never push it) and `swarm/R1` (design data) are the sources; files were taken over by path, no merge. **State: all four slices done.**

| Slice | State |
| --- | --- |
| 1 Source files | 58 `.blend` and `.glb`, their pictures, scripts and briefs, the hardware file, `parts.csv`, the final design data. Adds 75 MB to a checkout, 43 MB to the repository |
| 2 The ten files the game had | Replaced together, with the chest's screws; no stand-ins left. 699 pieces, 166 kinds are the game's **stock** |
| 3 The other 48 | 3776 pieces, 869 kinds on 600 pages in the same form in `game/workshop/assets/chest/rest/` (49 MB). Nothing loads them and the web build leaves them out |
| 4 Tests | `test_chest_parts` (every piece of `parts.csv` in one of the two files, sizes, titles, order; 18 s), `core_parts_test` (every kind and mesh loads, right size, right place; 4 s) |

| Headless start, three runs | Main before | Now |
| --- | --- | --- |
| Time | 8.9, 8.7, 8.9 s | 9.0, 7.8, 7.1 s |
| Static memory | 570.3 MB | 570.2 MB |
| Largest resident size | 919 to 923 MB | 918 to 920 MB |
| Web pack | 90.94 MB | 90.97 MB |

## Put a kind on a shelf and in a step

1. In `tools/author_chest_parts.py` name its page in `STOCK`: `"skeleton": "lids"` means the skeleton up to and with that page, `None` the whole sub-assembly.
2. Run the tool. The pieces move from `rest/chest-rest.json` to `chest-parts.json` with their models; **piece ids never change by that**.
3. Kind = the part number in small letters. `parts` has title, weight, carry, finish and box; `sources` the mesh and seat of each piece; `order` the page, what it `waits` for and its `slots`; `ways` how each goes in; `fits` which places one kind may take.
4. Place on a shelf: the plan `design/game/workshop-upper-body/` gives small and hand-carried numbers their bay, `tools/chest_storage.py` reads it. Hoist and crane pieces: a rack in `tools/chest_racks.py`.
5. Run `author_workshop_blockout.py`, `render_part_images.py` and `author_lettering.py` (needs `GODOT_BIN`), then import in Godot and commit the `.import` files.
6. A step: add the page to `PAGES` in `tools/author_chest_build.py` and run it; a crane piece needs its magnets there too (`design/torso/chest/parts/eyes.csv`).
7. A set (four mounts, four screens, two motors, two sticks) has `unit` on its pages: which one the page builds.
8. Lifting eyes are `gear` in `rest/chest-rest.json`: a mesh and the point it hangs by, no kind, no shelf.
9. To see one piece without any of this: `mesh(id)` and `seat(id)` of `scripts/core_parts.gd` read the rest as well, on demand.
10. Counts in `chest_storage_test` (660 on shelves) and `core_parts_test` (699 + 3776) follow; then `test_chest_parts` and `tools/chest_assembly_check.py --jobs 6` (seats, ways and carries of the stock, 3.5 min).

## Decided here

- **Split in -R and -L:** CH-957, 337-B, 571, 937-A. They are rigid, mirrored, and no turn makes one fit the other's place. The design still has one number for each: Build Sequence, please write the two into the design.
- **One number kept:** CH-738, 739 (straps), 190 to 193, 193-F, 469, 524, 906-E (cables, wires). They bend either way; every place has its own mesh, so the piece in the hand takes the shape of the place it goes to.
- **Second units that are mirrored** (turn, sockets, intake) have their leads CH-824, 829, 846, 847, 879-D as a mirrored mesh in the same file.
- `CH-675` is counted 4 in `parts.csv`; only the two lower screens have one, so the game has 2.
- `L-12016` is new in the stock and took the free drawer beside L-06012 in aisle 6, which the plan (`aisle-6.json`) doesn't name yet; `C-12030` left it.

## Beams on the lift

CH-101 and 102 have the same box, middle and seats as before. Steel under the magnets, share of the face: 101 87 % at both (before 87 %), 102 92 and 93 % (before 95 %); the rule asks for 75 %. The lift's keys pass both openings of CH-101 clear.

## Open

- **Modelling:** the split pin P-06070 is drawn with its legs already bent and brushes the lifting post on its way in (2.9 mm; two places, named in `chest_assembly_check.py`). The Vane motor CH-863 isn't quite its own mirror image: the second one stands 2.2 mm off.
- **Model and design differ more than 13 mm in size** in eight numbers: `OTHER_SIZE` in `test_chest_parts.py`. The pressed ribs of CH-605 and the fan's ring CH-879-B are the largest.
- **Build Sequence: OR-026 is two different seals.** The chest's (cockpit door, 5) is 26 inside and 31 outside; the calf engine's (8) is 26 outside. One needs another number before the door's pages join the stock, or both would come from one drawer.
- R-12, H-08025, H-10050, H-16040, W-10, H-10030 and H-06050 are numbers of the calf engine too, and the same parts. When such a page joins the stock, the chest's kind counts for both (`FILES` in `core_parts.gd`, first one wins).
- The rest is tested for its data, meshes and seats only. Its ways in are the design's; `chest_assembly_check.py` tests a page's once it is in the stock.
- `design/torso/chest/parts` is at R1's last state. Where main had an older copy of the base (crane eyes, rear plank from above) the later one stands: magnets, plank pushed in.
- **On a merge** never hand-merge `chest-parts.json`, `chest-rest.json`, `engine-parts.json`, the layout, cards or lettering: run their tools.
