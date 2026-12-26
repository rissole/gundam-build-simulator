# EN1 handoff: the calf engine into the game

**Nothing is playable yet.** This branch holds the design and the models only; no file under `game/` changed. The lead used its context up reading. Everything it found is here, so the next one can start with the generator.

## On the branch
- `design/legs/engine/` as modelled, with main's later change kept (LG-441 and LG-628 go by parts trolley). `engine.py`: ALL CLEAR; it takes about 2 minutes.
- `models/leg-engine/` (scripts, 4 blends, 4 GLBs), `models/hardware/leg-engine.blend` and `output/leg-engine.glb`, `models/tools/copies.py`. `design.py` got a budget for `trolley`, without which it stopped.
- Scanned for private paths and mails, the packed blends too: none. main's `hardware.py` and chest hardware are untouched.

## Read in the code
- **There is no engine in the game today.** No stage, page or manual step names LG-450 to 455, and nothing later waits for an engine: `thruster-unit` lives only in the two CSVs and as empty shelf places in `author_workshop_blockout.py`. So there is no old object to keep and no switch to make. The accepted unit shows nowhere.
- **Closest pattern: the power core.** A source names a model and a node, and `core_parts.gd` draws it (`FILES`, `add_sources`, `add_stock`). `author_core_build.py` makes definitions, pages, stage and chapter from it; `core_shell` was shipped with 3 of its pages, as this engine can be. The long hold and the half turn are in `author_knee_cylinders.py`, its test in `knee_cylinder_bench_test.gd`.
- **Frames:** engine (s, t, w) is GLB (s, w, -t), so the bell points to +Y. Nodes are `LG-606__001` and so on, already posed. `Piece.way` in `engine.py` is each part's way in and `Piece.placed` its copies.
- **No model in the engine's GLBs:** seals OR-412, 470, 536, 590, 374, 024, 026; rings R-12, R-44; bearing B-20042. `author_chest_hardware.py` turns seals, screws, washers and nuts; `spec()` would take R and B for plain pins, so give those two a profile. LG-453, 455-A and 455-B are in `models/leg-3d03/output/thruster-unit.glb`, LG-441 in `engine-rings.glb`, both posed in the leg's frame.
- **In the game already:** H-10025, H-08030, H-06016, N-36, W-12, H-12030, H-12040. Reuse their kinds; give the engine's copies their own ids, as the chest does with `__CH001`.

## Storage: by the plan it fits (not built)
[W5](W5.md) has the bays, all in empty bays of aisles 1 and 5. Its furniture kinds `h`, `k`, `w` and `m` exist by now in `core_storage.KINDS`, with slightly other sizes than W5 lists, so check each part against them. Copy `chest_storage.py` and fill `DEEP_AISLES["foot_1"]` and `["limbs_torso"]["west"]`, in place of LG-450 to 455.
- Bank, free now: 2 medium and 45 small drawers. New: H-08025 and H-10050 medium (that fills them); H-06050, H-10030, OR-026, R-12, R-44, W-10 small. N-36 has its place in aisle 6.
- `plan.py` stops before its table: the engine must be measured again (`measure_lists.py`), and its own `reserve('6E', ...)` fails.

## Proposed, not tried
1. `tools/author_leg_engine.py` writes `assets/leg-engine/engine-parts.json`, copies the GLBs and turns the hardware. The game's `_apply_engine` loads it.
2. Definition `leg_engine`, root LG-601, `bench_span`, `station_hold` turned 90 about X so that the bell end faces the player, w 0.187 on the hold's middle. TURN stays free. Pages in order: e1, e2, e3, then half a turn, t1, t2, t3, t4.
3. Its own stage and chapter "Calf engine" before "Left-leg construction", like the hip cylinders. **Decide first:** a half-built engine then holds one of four benches through later stages; `hip_build_drive_test`, `cylinder_bench_room_input_test` and `cylinder_set_down_input_test` count on particular benches.
4. When all 25 pages work, E01, E02, E04 and E05 go into the leg's chapter and take the finished `thruster_unit`. Until then the engine is a build nothing waits for.

## Left
All three slices: the game's data, `engine.csv` for the `thruster-unit` rows (`gen_leg_steps.py` and `check_leg_steps.py` read them), shelves, pages 1 to 7 with their test, checklist texts. No Godot ran and no game test ran. Pages 8 and 15 need movement.
