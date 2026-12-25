# L4 handoff: slice 1 is done, slice 2 next

Slice 1 is finished on `swarm/L4` and ready to merge. Start with [L4-plan.md](L4-plan.md) (measurements) and the ruling in [L4.md](L4.md). Where they differ, this page is newer.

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

## Slice 2: what to know
- List a cylinder part in `hall_bays` (`HALL_BAYS` in `author_leg_armour.py`, or the new author's JSON) and it gets the place aisle 1 keeps for it.
- When the cylinder's parts exist in a JSON, add that file to `CONTENT_SPACES` in `author_visual_models.py`: pairing takes them off the left leg's attachment by itself, and the right leg keeps them.
- `knee-cylinder.glb` holds both cylinders (`__001` pieces at -X, `__002` at +X, meshes shared). Pieces have their origin on the upper eye.
- **All 34 placements a cylinder,** none bundled. The plan's four bench pages are too few: aim for about 9, as the hip cylinder's, with one half turn.

## Slice 3: what to know
- Turn `waits_on` into `requires` for the cylinder pins (K06, K07, K09, K10): thigh stays, guards, calf shells.
- Slot `requires` for the cylinders: that side's upper and lower bracket bolts.

## For Modelling (detail the cylinder could gain)
Piston seals and wear ring on LG-343; rod seal and O-ring in the gland LG-342; a check valve, spring and plug in LG-349, with its two port plugs loose; sensor plug and lead; grease nipples on the eyes.

## Test times
`leg_armour_input_test` supplies the cradle's trip (the leg set in each pose), since `rear_up_ride_test` and `rear_up_return_test` work it by hand. `rest()` keeps the aim and cues off in frames with nothing to aim at; use it in new input tests.
On GitHub, two runs: `leg_armour_input_test` 86 and 100 s (was 173 s, then over the 180 s limit), `rear_up_ride_test` 64 and 53 s (was 123 s, then over the limit), `rear_up_return_test` 68 and 50 s (was 105 s).
Still near the limit, and not touched here: `foot_rig_refusals_test` 170 s, `leg_turnover_input_test` 168 s, `calf_armour_input_test` 153 and 109 s.
A click that fits a part takes about 0.27 s of game time beside a nearly finished leg. Worth a look by whoever next does performance.

## Not proven
Look and feel (no renders). Minutes. How the brackets sit on their shelves. The leg's `stage_sequence_test`.
