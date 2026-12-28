# BPI3 booster chambers: handoff

Worktree `.claude/worktrees/BPI1`. Slice one is on `swarm/BPI3a`, slice two on `swarm/BPI3b`.

## Slice one: pages c1 and c2 of both chambers

- Stage "Booster chamber rings", `./play.command -- --stage=booster_rings`. Four pages: Screw ring and Wedge ring, for ring 1 on stand G and ring 2 on stand H of Workbench 4.
- Sources: `tools/author_chamber.py`, `chamber_storage.py`, `chamber_crane.py`; then `author_workshop_blockout.py`, then `author_lettering.py`. `restraints` in `workshop-layout.json` is kept by hand.
- The catch is `scripts/ring_catch.gd`. It has a say in how the ring turns (`work_stands.gd` MACHINES), like the pump:
  - Turned within 0.3 rad of level once the catch is proved and the dowel is in, the ring catches level and holds still for the crane.
  - With the wedge ring only resting on the dowel, the pair spins and never tips, so a click brings each far screw round. Nobody walks round the bench.
  - Bolted, it turns any way.
- The wedge trips' landing lamps stand on the bench top's front corners (`landing_lamps`).
- Any build with its own workbench stand is cued where it lies (`manual_placement_guidance.gd _bench_build`), with no list of builds.

## The left leg's cue cases, split on `swarm/BPI3a`

- Seven cases instead of eight. `_4` to `_7` start from `left_leg_lugged`, a save made once at page 22 (`tests/kit/stage_recipes.gd`). All 58 pages are in exactly one range.
- Slice one is green at `9c0323df`, GitHub run 52398239645. The slowest of the seven took 92.9 s there. `tests/case_seconds.json` on `swarm/BPI3b` has that run's times.

## Slice two: pages c3 and c4 of both chambers, on `swarm/BPI3b`

- Stage "Booster chambers", `./play.command -- --stage=booster_chambers`, after the chamber rings and before the backpack. Four pages: Flare and Armour ring, chamber 1 then chamber 2.
- Same generator chain as slice one, with `render_part_images.py` before `author_lettering.py` for new pieces. That script also redraws calf engine pictures that differ from main's: put those back.
- The flares stand on the low bed from the start, on six pads each. They are parents on a support (`chamber_bed_1`, `chamber_bed_2`), as the chest base is on its lift, so hands can't lift them and the crane can take them for page c15.
- The player works from the bed's two long sides. Each flare has eight screws, spokes and armour screws all round, and the aim points of the rings lie on the rim to the east.
- Aisle 8: BP-160 and H-10035 in the west drawers, BP-161 in its own rack, BP-159 on the next shelf, BP-158 on the east side.
- `chamber_haul_test` walks both wide rings from aisle 8. The parts trolley parks across WB3's way at z -0.22, so the walk goes west at z 0.5.

## Next: c5, the cooling jacket

It drops between the fuel ring's teeth and turns 30° under them by hand, then two screws lock it. That needs a hand turn on a build that isn't on a workbench stand (`work_stands.gd` only turns work hung there). Read page 5 in `design/torso/backpack/parts/chamber.md` and `bayonet()` in `chamber.py`. A model that is only on `swarm/M7` is copied by path and scanned with `game/workshop/verification/paused-bpi1/swarm-check-private.py`; that branch is never merged or pushed.

## Dead ends

- Stepping round the bench for the far screws: replaced by spinning the ring.
- Letting the levelled ring spin before the wedge ring lands: the crane's route has one exact seat, so the ring holds still.
