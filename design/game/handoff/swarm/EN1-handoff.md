# Calf engine handoff: facts for the page builder

The engine's parts are in the game and on shelves (packet EN2). **No page, build, stage or chapter exists yet**, and there is no old engine to switch.

- **Decided:** its own chapter and stage "Calf engine", last in the order for now. Nothing follows it and it takes no bench from the leg's steps.
- **Data:** `game/workshop/assets/leg-engine/engine-parts.json` by `tools/author_leg_engine.py` (`--check`), loaded with `core_parts.gd` `ENGINE`.
  `order` has the 25 pages, each with its `slots` in the order they go on, `control`, `where` and `waits`; `ways` the way in, offsets from the seat;
  `sources` the finished pose. `tests/test_leg_engine_parts.py` holds the counts to `design/legs/engine/engine.csv`.
- **Copies:** `LG-606__EA007` is the first engine's, `LG-606__EB007` the same seat in the second. `order` lists the first engine only. Shared numbers
  keep the game's kind (`w-12`, `h-12030`, `h-12040`, `n-36`, `h-06016`, `h-08030`, `h-10025`) under the engine's own ids.
- **Frame:** design (s, t, w) is (s, w, -t) in the game, metres: the bell opens to +Y, its root LG-601 is at the origin.
- **Halves** LG-453, 455-A, 455-B, 643 and 644 are one model a number; the second copy is it turned half round about +Y.
- **Shelves:** `tools/leg_engine_storage.py`, one place a number, test `leg_engine_storage_test`. Aisle 1's empty lower decks on the east side and one
  bay of aisle 5 are kept for the other calf's engines (W5). The bank's medium drawers are full now.
- **By parts trolley:** LG-628 (67 kg) and LG-441 (58 kg); no hand takes them (`carry` "trolley"). No machine takes them yet: that comes with e7 and e9.
- **Plain shapes:** the spring rings R-12 and R-44 are closed rings without their gap. The plug spring LG-620 is drawn at its working length.
- **Proposed, not tried:** definition `leg_engine`, root LG-601, on a bench's long hold (`bench_span`), `station_hold` turned 90 about X so the bell
  end faces the player. Three half turns: pages 1 to 3 the bell end, 4 to 10 the head end, 11 to 20 the bell end, 21 to 25 the head end. The long hold and the half turn are in `author_knee_cylinders.py`, their test in
  `knee_cylinder_bench_test.gd`; pages from such a file in `author_core_build.py`. `hip_build_drive_test`, `cylinder_bench_room_input_test` and
  `cylinder_set_down_input_test` count on particular benches.
- **Movement** is needed on pages 8 and 15 (the crank turns).
- **Then:** the leg's E01, E02, E04 and E05 take the finished engine; `gen_leg_steps.py` and `check_leg_steps.py` still read the old `thruster-unit` rows.
