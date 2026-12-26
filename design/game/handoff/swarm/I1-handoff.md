# I1 handoff: aisle 6 is written, not yet run in Godot; the assembly check is being written

Branch `swarm/I1`, not pushed: **the last commit is work in progress and the game probably doesn't start on it** (no `lettering/chest.png` yet). Sits on W7 at 956bcb55; merge `swarm/W7` again only when it is pushed and green.

## Proven
- Chest data: 695 pieces, 169 numbers, 107 pages. `test_chest_parts`, `test_core_parts`, `core_parts_test`, `chest_content_test` and `core_storage_test` passed **before** the shelves; since then `test_chest_parts` again (then `floor` was added; `--check` is clean).
- Layout data: `test_workshop_layout` (10, with a new one: every chest number stands where the plan puts it), `author_workshop_blockout.py --check`, `core_slice.py` and `clear_ways.py` pass.
- **No GDScript below has been parsed or run,** nor has `tests/chest_storage_test.gd`. Layout limits, crane sweeps and the lift ground were not measured after the change. The deep half adds nothing to the open floor, but measure it.

## Next, in this order
1. `author_lettering.py` (needs Godot and Pillow; add `GODOT_BIN`), then `--import`; commit `lettering/`, `part-images/` and their `.import` files. Its card sheets may show four core images re-baked from today's core models (PC-218, 228, 235, 252); that is right.
2. `run_regressions.py --only chest_storage_test core_storage_test parts_hall_test test_workshop_layout deep_aisles_input_test chest_lift_ground_test core_parts_test chest_content_test`, then the layout limits.
3. Start-up time and web size against 956bcb55: `CoreParts.load_sources()` now loads the chest's 10.6 MB of models too. Not measured.
4. Push for GitHub's tests.

## How the shelves work
- `tools/chest_storage.py` reads `workshop-upper-body/aisle-6.json`; only numbers with pieces are stocked. Kinds `h k w f g l R` are in `core_storage.KINDS`, `between()` stands a plate in an upright slot. `part_storage.gd` builds them from the existing kit; `front_h` is the bank's small front drawn taller, `cabinet_h` a plain closed box. Nobody has looked at either.
- `core_parts.gd` reads both parts files (`FILES`); `_apply_core_stock` stocks both.
- What only a machine lifts (a kind with `carry`) stands on a shelf; its prompt says "Lift the … with the floor hoist." (new text; also parts trolley, crane). The hoist and trolley aren't in the game, and no step asks for these parts yet.
- **Departures from the plan, for the Workshop lead:** CH-139 (780 long) stands in the empty tall bay, a shelf opens 750; N-36 has a drawer in aisle 6, aisle 1 has none yet; only two of the four CH-111 and CH-201 fit their place (`FEW`), the shelf shows one either way.
- **27 numbers, 39 pieces, stand on the open floor in the plan** (`floor` in the data; the first beams are among them). They are not stocked: they need rows and supports on ground W7 is changing.

## Models
- 101, 102, 104, 203 are in (from aeb9d3a9). 15 numbers, 58 pieces, stand in as plain boxes and cylinders (`standins.glb`), listed under `waiting`: CH-130 139 140 261 262 302 303 305 306 307 311 358 366 372, OR-280.
- `chest_round_01` had no commit in worktree M3 at f4fef22e. When it has: copy glb, blend and jpg into `models/chest`, run `author_chest_parts.py`, `render_part_images.py`, `author_workshop_blockout.py`, `author_lettering.py`, import. A stand-in goes by itself once its number has a model.
- **OR-280 has no run. It needs one:** the neck window's seal (page `neck/window`), a flat rubber frame 360 × 320 × 4 mm round a 280-wide opening, `K.Rubber`, origin and place as `design/torso/chest/parts/neck.py` line 67. The lathe can't turn it.

## Assembly check
A swarm-worker is writing `tools/chest_assembly_check.py` (its brief: seats free, ways in clear, every piece visible, on the meshes; waiting numbers skipped). Unfinished when this was written, not committed, no result yet. It writes its findings to a scratch file, `chest-assembly.txt`, and its report has to be picked up by the coordinator. The check in the running game (seats against `sources`) isn't started.
