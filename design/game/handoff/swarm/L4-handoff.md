# L4 handoff: slice 1 is in, slice 2 next

Slice 1 is built on `swarm/L4`, not merged. Start with [L4-plan.md](L4-plan.md) (measurements) and the ruling in [L4.md](L4.md). Where they differ, this page is newer.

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

- **Aim** (`targeting.gd`): a ready control on the work (roll ring pin, harness latch) beats an aimed hole that can't take the part yet. With a washer in hand, a missing stay's hole took the ring's last haul.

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

## First, before slice 2: three things stop the merge
1. **Conflicts with main** in `rear_up_ride_test.gd` and `rear_up_return_test.gd` (T2's faster trips, 991ab3a6). Keep both: T2's `pace=4` and `walked()`, and the bracket steps here.
2. **The geometry review job is red, 5 findings, from where the snapshot stands and leaves the leg,** not from the parts:
   - The two lower brackets are tried rear up but only from the floor and the LOW walkways; the page uses HIGH, where the reviewer had 15 of 16 places accepted for each.
   - After the front stays the snapshot leaves the leg rear up, so the kneecap bracket (10 of 32) and the pages from the thigh stays on are judged in the wrong pose. Two walkway ram-arm "deck" findings come with it.
   - Fix `tools/geometry_snapshot.gd` or its staging: walkways HIGH for those two pages, leg front up after the front stays.
3. **Two cases run at the 180 s limit.** On c627a85e `leg_armour_input_test` and `rear_up_ride_test` timed out with no check failed; on 4e9d9fc4 they passed in 173 s and 123 s. The first grew by the
   cradle trip it now supplies: make it faster, don't raise the limit. T2's pace on main should shorten the second.

## Not proven
Look and feel (no renders). Minutes. How the brackets sit on their shelves. The leg's `stage_sequence_test`.
