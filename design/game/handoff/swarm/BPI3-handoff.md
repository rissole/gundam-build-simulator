# BPI3 booster chambers: handoff

Worktree `.claude/worktrees/BPI1`. Slice one is on `swarm/BPI3a`; pages c3 and c4 follow on `swarm/BPI3b`.

## Slice one: pages c1 and c2 of both chambers

- Stage "Booster chamber rings", `./play.command -- --stage=booster_rings`. Four pages: Screw ring and Wedge ring, for ring 1 on stand G and ring 2 on stand H of Workbench 4.
- Sources: `tools/author_chamber.py`, `chamber_storage.py`, `chamber_crane.py`; then `author_workshop_blockout.py`, then `author_lettering.py`. `restraints` in `workshop-layout.json` is kept by hand.
- The catch is `scripts/ring_catch.gd`. It has a say in how the ring turns (`work_stands.gd` MACHINES), like the pump:
  - Turned within 0.3 rad of level once the catch is proved and the dowel is in, the ring catches level and holds still for the crane.
  - With the wedge ring only resting on the dowel, the pair spins and never tips, so a click brings each far screw round. Nobody walks round the bench.
  - Bolted, it turns any way.
- The wedge trips' landing lamps stand on the bench top's front corners (`landing_lamps`).
- Any build with its own workbench stand is cued where it lies (`manual_placement_guidance.gd _bench_build`), with no list of builds.

## The left leg's cue cases, split on the same branch

- Seven cases instead of eight. `_4` to `_7` start from `left_leg_lugged`, a save made once at page 22 (`tests/kit/stage_recipes.gd`). All 58 pages are in exactly one range.
- After a green GitHub run, `python3 game/workshop/tools/ci_seconds.py <run id>` refreshes `tests/case_seconds.json`, which still has the old cases' times.

## Next: c3 and c4 with the low bed

Read `design/torso/backpack/parts/chamber.md`, `chamber.csv`, `chamber.py`, `storage.csv` and the low bed in `design/game/rig-redesign/mast.md` and `mast_cart.md`. Models are in `models/boosters/output/`. A model that is only on `swarm/M7` is copied by path and scanned with `game/workshop/verification/paused-bpi1/swarm-check-private.py`; that branch is never merged or pushed.

## Dead ends

- Stepping round the bench for the far screws: replaced by spinning the ring.
- Letting the levelled ring spin before the wedge ring lands: the crane's route has one exact seat, so the ring holds still.
