# M1 result: leg model repairs

All five items are done. Leg-local metres (+X inner, +Y front, +Z up) unless marked.

| Item | Before | After |
| --- | --- | --- |
| Service arm to PV-130 | 20 mm inside the ring, docked | 30 mm clear docked, 18.9 mm at least over the hip's travel (`src/pv130_check.py`) |
| Ring bolts | Seats w 0.080, H-24070 | Seats w 0.115, LG-H24100; the same as the rings in `thruster.blend` |
| Knee holes | None | 8 in the shin, 8 in the spar, Ø24.5 × 50; all 16 bracket bolts in `knee-drive-left.glb` sit on them |
| Knee axle cap | Model right, game data wrong | No model change; see below |
| Views | PNG | JPG |

**The arm went down 70 mm, not the 50 the docked gap needs.** At 50 mm its edge would pass within
about 1 mm of the ring as the hip swings. LG-250-L, its bolts and LG-255 moved with it.

| Moved | Old Z | New Z |
| --- | --- | --- |
| Arm plate (X -0.230…+0.070, Y 0.440–0.490) | 8.100–8.420 | 8.030–8.350 |
| Its four holes, and bolts H-24070__041…044, W-24__103…106 | 8.125, 8.395 | 8.055, 8.325 |
| LG-250-L U-loop port (-0.080, 0.690) | 8.300 | 8.230 |
| LG-255 parked, whole; free end | 7.700 | 7.630 |

LG-250-L's five pipes only shorten in their straight drop: their far ends, the clamps and every
later pipe are unchanged. Coupled, LG-255 now spans 0.919 m plug to plug (was 0.857), 1.175 m at
most over the travel (was 1.111), with the same 1.45 m hose.

**L6a: LG-255 must now be lifted higher as it goes on.** Its tail dropped but the pipes it passes over
did not. Off the port the path is +Y 0.025, +Z **0.33** (was 0.26), then +Y. At 0.26 only 4 mm is left.

## What the game takes

`shin-left.glb` and `spar-left.glb` are already in the game, so `author_visual_models.py --check`
(run by `run_review.py`) fails until both are copied in again. Copy both in **with this merge**, together
with the arm solids below: without the solids the arm is drawn 70 mm below its collision.

| GLB | Packet | With it |
| --- | --- | --- |
| `spar-left.glb` | This merge (its holes are for L4) | The two arm solids below; add PV-130 to `spar_fit_test` |
| `shin-left.glb` | This merge (its holes are for L4) | No solids. LG-480, LG-482-L and LG-483-L are byte-identical, so L1 isn't affected |
| `cradle-left.glb` | L3 | Ring bolts are LG-H24100__011…022, no longer H-24070__009…020 |
| `service-block.glb` | L6a, never before the new spar | New positions above |

`author_leg_prototype.py` lines 327–328, the arm's solids:

```python
beam((-.23, .07), (8.03, 8.35), (-.49, -.44)),
slope((-.44, (-.20, .04), (8.05, 8.22)), (-.14, (-.20, .04), (8.00, 8.15)), 2),
```

**Axle cap (game data, Integration):** the model's cap holes, axle bores, washers and screws all
stand 74 mm either side of the axle (Z 5.026 and 5.174). `author_leg_prototype.py` puts them at
100 mm: change `.10` to `.074` in lines 375 (axle bores), 379 (cap holes) and 510 (washers, screws).

## For whoever rebuilds

- `knee-drive`, `thruster` and `shin-services.blend` keep older copies of the shin, spar and cradle as
  background. They are never exported, but `services_build.py` and `shin_services_build.py` take
  their spar from `thruster.blend`: refresh it before any rebuild. The spar in `thigh-services.blend` has
  the lowered arm but no knee holes.
- `spar_build.py`, `services_build.py` and `service_routes.py` carry the new arm numbers; not rerun.
- `drill_knee_holes.py` used to leave the hole walls without a material and the finish UVs second.

**Not proven:** anything in Godot; LG-255 coupled over the hip's travel; the ring's front half going on
over the block by hand (the block's top is now 30 mm below it, was 40 mm above).

**Documents to update (Build Sequence):** `design/legs/model-briefs/HANDOFF.md` lines 16–18 are done;
the service arm row in `03-spar.md`; LG-250-L's Z, holes and port and LG-255's lift in
`06a-thigh-services.md` lines 61–62; F25's plug distance in `build-audit.md`.
