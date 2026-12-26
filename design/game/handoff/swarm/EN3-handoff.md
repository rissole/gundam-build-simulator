# Calf engine pages handoff (EN3)

Facts about the parts, shelves and frame: [EN1-handoff.md](EN1-handoff.md). Design: `design/legs/engine/README.md`.

- **In:** all of the design's pages: 203 pieces on 27 pages. Chapter and stage `leg_engine`, the last before `complete`. The chapter follows whichever of
  the two of each first piece the player takes (`twins` in `manual-chapters.json`, matched by definition).
- **Builds:** `leg_engine` (root LG-601, a bench's long hold) and three sub-assemblies on a stand of another bench, carried over and set in: `leg_engine_plug`
  (LG-621 and its two rings), `leg_engine_chamber` (LG-628 and its seal), `leg_engine_bell` (LG-642 to the collar bands). Two of each.
- **Two pages more than the design's 25:** "Plug rings" and "Chamber seal". The design puts those together loose first; in the game a ring can't be fitted
  round a part that is already in, so they are their own small builds. One change of order: a needle sleeve goes into its valve after the valve is on, from
  its open end (its bore lets it through), not before with nothing to hold it.
- **By hand:** LG-628 (67 kg) and LG-441 (58 kg) go in both hands (`CARRY` in `author_leg_engine.py`), as the finished engine does in the leg's step.
- **Generator:** `game/workshop/tools/author_engine_build.py` (`--check`): `PAGES` (goal and picture side), `SUBS` and `FIRST` (sub-assemblies), `NEEDS` (what must
  be on first), `AIM` (where to look when a piece's middle is a hole), `MOVES` (pages worked on the crank). Pieces and order come from `engine-parts.json`.
- **Hold:** hung by its middle, the knob's side up, the bell's end to the player. "Turn the engine half round" (TURN) on "Throttle rod", "Spring and plug" and
  "Belt"; side on and rolled with TILT for the chamber's twelve pins; side on for "Open and shut". A load brings the bell's end back to the front (stand
  angles aren't saved); TURN or TILT then glows if the open step needs it.
- **Crank:** `scripts/engine_crank.gd`, for every definition with a `crank` (from `engine-parts.json` `throttle`: which pieces turn, swing and slide). The
  hand knob is dragged; its moves (`MOVES`) are the manual's objectives, saved with the angle. With the nut on (`nut`) the spring shuts it when let go. The
  head cover waits until that has been tried, since it shuts the knob in. Moving pieces are `render: separate`.
- **Solid shapes:** `engine-parts.json` `solids`, from the design's own shapes, on each slot. Rings are hollow (`"type": "ring"` in
  `solid_handling.gd`), so looks go through them, and half shells only have their own half (`arc`). Slices run together within 3 mm (`SMOOTH`): the finished
  engine has 2300 solids. In the hand a part is still one box.
- **A click's cost:** `workshop.gd` `refresh_assembly_collision()` now keeps the solids of pieces that haven't changed and makes many at once outside the physics
  world. Before that, a bolt on the finished engine froze the game for four seconds. `stale_solids()` (`tests/kit/save_roundtrip.gd`) compares with solids made afresh.
- **Stage fill:** `build_stages.gd` `fill_whole()` fills a build and sets in each sub-assembly as soon as it can.
- **Tests:** `leg_engine_bench_test`, `leg_engine_throttle_test`, `leg_engine_chamber_test`, `leg_engine_bell_test`, `leg_engine_head_test`: every place by real input;
  `tests/kit/leg_engine_bench.gd` builds any run of pages, the ones before supplied. `cue_leg_engine*`, `test_leg_engine_parts`, `leg_engine_storage_test`.
- **Pictures:** `engine-*` places in `tools/look_places.json`; `turned` there swings a bench's work round.
- **Not done:** the finished engine into the leg (E01 on), which needs both engines as one object each (`thruster_unit`).
