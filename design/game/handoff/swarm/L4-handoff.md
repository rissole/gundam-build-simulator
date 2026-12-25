# L4 handoff: brackets on main, both knee cylinders on `swarm/L4`

Slice 1 (brackets) is on main. Slices 2 and 3 (the cylinders built, then hung) are finished on `swarm/L4` and merge together. Measurements: [L4-plan.md](L4-plan.md).

## What the player does
Left-leg construction has 59 pages, was 35. 1 to 21 are unchanged; 22 to 32 build the first cylinder; 33 hangs it in the outer brackets; 34 to 44 build the second; 45 hangs it in the inner ones; the old 22 to 35 are 46 to 59.

- **On the bench** (49 pieces, 48 placements each): the bare rod hangs first, the works go on it, the barrel slides over them. It may only roll there. The eye bearings need half a turn.
- **In the leg** (8 pieces each): rear up, walkway LOW, dropped into both brackets, then a pin, keeper, washer and bolt at each eye. Either cylinder fits either side.
- **Order rules:** thigh stays and guards wait for their side's two eye bolts, calf shells for the lower one. While an eye has no pin the leg rig refuses to lift or roll.

## Where it is
- `tools/author_knee_cylinders.py` writes `assets/knee-cylinders.json` and hands its pages to `author_leg_armour.py`. Run order: leg wiring, leg armour, knee cylinders, workshop blockout, visual models.
- The second cylinder reuses the first one's sources, so `author_visual_models.py` (`TWINS`) draws the model's second cylinder only on the right leg.
- The rods lie on a solid deck in aisle 1: `part_storage.gd` opens the shelving unit's solid over it (`rests`).
- Stage runner: `_knee_cylinders()`, after the rear-up trip. A test that supplies the engine cradle must call it too, then fill the hand slots again.
- **The manual opens a started page before a ready one, and a rig already standing right counts as started.** The leg lies ready from step 21 on, so it skipped the bench pages. Now a page-level `requires_state` locks a page (the two hanging pages, until a finished cylinder is free to hang), and `starts_after` names what comes before a page whose rig may already stand right ("Front calf stays", "Kneecap bracket"). A new page that starts with rig steps needs the same check: `opened()` in the fit test.
- `supplied_progress.gd`: a second copy of a build takes the stock made for it. It used to take the right leg's bolts.

## Tests
`knee_cylinder_bench_test` (every placement and the half turn by real input; a load half built), `knee_cylinder_fit_test` (both carried up the stair and pinned by real input; interlock, saves, undo), `leg_armour_test` (each finished cylinder's way in, and every plate's way in past the cylinders, triangles against triangles).
`clamp_beams_test` saves the player touching the foot with no gap, so a hair's breadth of settling decides whether a load puts them at the spawn. It now accepts both.

## Not proven
Look and feel (no renders). Minutes per cylinder. The walk from aisle 1 to the bench, and from the bench to the stair, as one unbroken journey. The leg's `stage_sequence_test`.
