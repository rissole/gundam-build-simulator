# Calf engine pages handoff (EN3)

Facts about the parts, shelves and frame: [EN1-handoff.md](EN1-handoff.md). Design: `design/legs/engine/README.md`.

- **In:** pages e1 to t7 of the design (10 of 25). Definition `leg_engine`, builds `leg_engine_1` and `_2` (the chapter follows the one the
  player takes: `twins` in `manual-chapters.json`), stage `leg_engine` before `complete`.
- **Generator:** `game/workshop/tools/author_engine_build.py` (`--check`): `PAGES` (goal and side), `NEEDS` (what must be on first), `AIM` (where to
  look when a piece's middle is a hole). A page's pieces and their order come from `engine-parts.json`. To add pages, extend these three.
- **Hold:** hung by its middle on a bench's long hold, the knob's side up, the bell's end to the player. The head's pages say "Turn the engine half
  round" and the TURN dial glows for it. A load brings the bell's end back to the front (stand angles aren't saved).
- **Crank:** `scripts/engine_crank.gd`, for every definition with a `crank` (from `engine-parts.json` `throttle`: which pieces turn, swing and slide). The
  hand knob is dragged; its moves (`MOVES`) are the manual's objectives, saved with the angle. Moving pieces are `render: separate`.
- **Solid shapes:** `engine-parts.json` `solids`, from the design's own shapes, on each slot. Rings are hollow (`"type": "ring"` in
  `solid_handling.gd`), so looks go through them. In the hand a part is still one box.
- **Tests:** `leg_engine_bench_test` (every place by real input, pages 1 to 8; `tests/kit/leg_engine_bench.gd` builds any run of pages, the ones before
  supplied), `leg_engine_throttle_test` (pages 9 on), `cue_leg_engine`, `test_leg_engine_parts`.
