# L4 handoff: slice 1 is merged, slice 2 is started

Slice 1 is on main. Start with [L4-plan.md](L4-plan.md) (measurements) and the ruling in [L4.md](L4.md). Where they differ, this page is newer.

## What is in
- **Pages of Left-leg construction** (35, was 33): 18 Upper knee brackets; 19 Deliver the Engine cradle; 20 and 21 Cradle and knee bracket, inner then outer side; 22 Front calf stays; 23 Thigh stays;
  24, 25 inner thigh plate; 26 covers; 27 guards; 28 to 35 are the old 26 to 33.
- **All 36 bracket placements are the player's.** The upper brackets go on from the floor while the leg lies front up in its clamps: every hole shows from all 963 to 1,060 standing places in reach, straight on.
  Rear up, the same holes show from 1 to 165. The lower ones are carried up in both hands and fitted in the cradle's walkway rides (83 to 106 places each).
- **The missing cylinders:** both, with their pins and keepers, are drawn as one of the leg's docking attachments (`visual-models.json`), as every unbuilt part is. Nothing waits for them yet. The right leg has the whole set.
- The 16 holes were already in the shin and spar (649c6786).
- **Crane order:** the engine cradle before the inner thigh plate (`STANDS`, `leg_trips`). The inner plate comes with the leg on its hip and foot clamps, its own clamps open (`clamps="either"`).
- **Order rules** the geometry test asked for: calf stays and knee guards wait for that side's lower bracket bolts, rear thigh stays for the upper ones, and the thigh stays for both, so the trip comes before the inner plate. The lower brackets wait only for the seated cradle, so a
  bracket carried up can go on before the bolts.

- **Aim** (`targeting.gd`): a ready control on the work (only the roll ring's pin and the harness latches) beats a hole that can't take the part yet, but only when the aim is nearer to it than to any hole. `connection_discovery_test` has both sides.
- **Stage runner** (`build_stages.gd` `_leg_build`): after a rear-up trip it fits only the rear-up slots (`fitting_only`), turns the leg front up, then fits the rest. A new slot fitted rear up needs `fitting_only`.
- **Geometry review:** stands ride a walkway that has moved, and a page whose objectives raise one is judged from up there. The 5 findings are gone with no known-findings entry. A lower bracket made too big on purpose fails from every stand. The kneecap bracket is judged weakly: 8 of 32 samples, all from the LOW walkways. Made 0.4 m wider it failed, 0.16 m deeper it passed, and the reviewer's own oversized ones never failed. A walkway move the rig refuses is only printed in the snapshot's log.
- **Rear thigh stays:** `leg_armour_gantry_test` skips the upper brackets' coarse boxes only while the stay is under 2 cm off its seat; `leg_armour_test` clears the real triangles along the same way in.

## Slice 2: started, most of it still to build
**Done, tested by input-free cases only:** the bench's long hold. A build whose `station_hold` has `"turns": false` may reach the bench's ends (2.6 m), only rolls, refuses TURN ("Tilt the knee cylinder instead."), gets the TILT wheel as its cue and "Tilt the stand" as its refusal.
Code: `work_stands.gd` (`rolling`, `square`), `solid_handling.gd` `fits_station(..., turns)`, `targeting.gd` (`rolls_only`, `turn_request`); test `roll_only()` in `hip_build_drive_test`. No build uses it yet; list both lines in the playtest checklist when one does.

**The works** (seals, wear and magnet rings, check valve, plugs, nipples; LG-355 to 365): [brief 4b](../../../legs/model-briefs/04b-knee-cylinder-works.md), part rows in `leg-components-detailed.csv`. Astra runs it on `swarm/K1`; don't touch its files. 49 placements a cylinder.
Sensor plug and lead left out: harness LG-510 brings them.

**Order, decided:** the root is the ROD (LG-343), not the barrel: the works go together in the open and the barrel slides over them. The hip cylinder does it the other way round, so the two feel different.

| Page | Slots | Waits for |
| --- | --- | --- |
| (cue, no page) | rod hung on a bench | |
| 1 Rod seal and gland, 4 | LG-358, 342, O-ring 359, wiper 351 | each the one before; the wiper only the gland |
| 2 Piston rings, 4 | LG-355 (gland side), 357, 356, 355 | the O-ring (it passes the bare piston), then in order |
| 3 Barrel, 1 | LG-341 | rings, O-ring |
| 4 Rod eye, 1 | LG-344 | wiper |
| 5 Valve block, 11 | 2 LG-364, LG-349, 4 W-12, 4 H-12040 | barrel; the block its seals |
| 6 Check valve, 5 | LG-360, 361, 362, 2 LG-363 | the block; in order |
| 7 Position sensor, 5 | LG-352, 2 W-12, 2 H-12030 | barrel |
| 8 Eye bearings, 6 (half turn first) | 2 LG-347, 2 LG-348, 2 LG-365 | its eye; ring after bearing |
| 9 Lock collar, 5 | LG-350, 2 W-12, 2 H-12030 | rod eye |
| 10 Index rail, 5 | LG-353, 2 W-12, 2 H-12040 | collar's bolts, barrel |
| 11 Index pin, 1 | LG-354 | rail's bolts |

Pages go after 21: first cylinder 22 to 32, second 33 to 43, and today's 22 to 35 become 44 to 57. Until the works' models arrive pages 1, 2, 5, 6 and 8 can hold only what exists (34 placements, 9 pages).

**Next, in this order**
1. New `author_knee_cylinders.py` writing `knee-cylinders.json`: parts, sources, items, one definition `knee_cylinder`, builds `knee_1` and `knee_2`. Pattern: `cylinders()` in `author_hip_build.py`; pose and boxes from the GLB as `author_leg_armour.py` does. Load it in `workshop_content.gd` as `_apply_leg_armour` is, builds as `_apply_hip` does.
   Hold, worked out by hand, not tried: `rotation_degrees [180, 0, -90]`, `position [-0.8895, 0, 0]`, `turns false`, `bench_span true`: upper eye at the player's left, valve side facing, check-valve hole up. GLB frame: +X outward, +Y towards the rod eye, origin on the upper eye.
2. The two rods are loose bodies with a home, as the hip barrels are, so LG-343 is not a bin. Lay them on the empty shelf aisle 1 keeps for LG-343 (large bay, z -9.85); the rest are bins through `hall_bays`. The drawer cabinet has room for today's 11 small types only: the works need one more `("c", [...])` at the end of `DEEP_AISLES.foot_1.west`.
3. `author_visual_models.py`: add the JSON to `CONTENT_SPACES`. Cylinder 2 shares cylinder 1's sources, so its `__002` pieces won't pair: take them off the LEFT attachment by hand, keep them on the right leg.
4. `build_stages.gd` (`_leg_build` after the rear-up trip), chapters, tests. `pages_by_input` in `hip_cylinder_aim_visibility_test` is the start of the new one; it fits one slot a page and knows only "Turn the stand".

**Problem to settle: benches.** There are four, and "Hip cylinders, left" needs three free. Two finished knee cylinders waiting on benches leave two. In slice 3 they are in the leg by then, so: build slice 3 on the same branch and merge 2 and 3 together. Merged alone, slice 2 breaks that stage.

## Slice 3: what to know
- Turn `waits_on` into `requires` for the cylinder pins (K06, K07, K09, K10): thigh stays, guards, calf shells.
- Slot `requires` for the cylinders: that side's upper and lower bracket bolts.

## Test times
`leg_armour_input_test` supplies the cradle's trip (the leg set in each pose), since `rear_up_ride_test` and `rear_up_return_test` work it by hand. `rest()` keeps the aim and cues off in frames with nothing to aim at; use it in new input tests.
On GitHub, two runs: `leg_armour_input_test` 86 and 100 s (was 173 s, then over the 180 s limit), `rear_up_ride_test` 64 and 53 s (was 123 s, then over the limit), `rear_up_return_test` 68 and 50 s (was 105 s).
Still near the limit, and not touched here: `foot_rig_refusals_test` 170 s, `leg_turnover_input_test` 168 s, `calf_armour_input_test` 153 and 109 s.
A click that fits a part takes about 0.27 s of game time beside a nearly finished leg. Worth a look by whoever next does performance.

## Not proven
Look and feel (no renders). Minutes. How the brackets sit on their shelves. The leg's `stage_sequence_test`.
