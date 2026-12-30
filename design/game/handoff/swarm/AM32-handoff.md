# AM32 · Installed covers and finished comparison

## Done on swarm/arm-base

- 3ec8d7f74 merged AF2 at 01d9f440e. No checkpoint commit was present.
- fe4eedf5b, 8bae529c9 added the six mouldings, pages, estimates and [seat and service design](../../../arms/parts/elbow_covers.md). covers.py, whole.py, design.py and groups agree. 526 numbers, 2,447 pieces, 502 component pages, 80 moves, 584 rows, 24,259 kit seconds and about 9,690 kg. Covers add 42.6 kg estimated.
- b668cec14 swept the covers and final fist. whole_fit.py cleared 4,328 samples, retaining 116 blocked combinations, 63 wrist poses and raises through 130° at 20° out. Keep the existing motion limits.
- elbow_covers.py check 5 found no overlaps at 29 bends through 140°, 220 elbow entries, both cheek stops, intermediate straight skirt positions and sampled shoulder approaches.
- 3ea61ebe4, bee336950 and final build 5e590367d passed shape and accept.py for arms_clip_skins (7 copies, 215 KB) and arms_clip_seats (9, 157 KB). One connected mesh per placed cover. Plain constant gauge and running surfaces use the runner's as-drawn declarations. accept.py solids passed 874 source entries.
- 1f72416bc and 9dd3c569a give contact-critical parts named export budgets in the briefs. 1e598b8f3 wrist drive, 6d5ca5365 joint, a180979c5 ram and 1bb6cef36 upper shells passed shape and acceptance after rebuild. Both ball slots passed 795 samples each. AR-723 keeps its approved plain face.
- 7666fae28 improved the coil and brake edges. Motor core remains provisional. AR-108 gear and AR-112 stator report 100% square on 1.6 and 0.4 m against 35%. Brief 03b requires square teeth. Kept the check red. Packed texture fallback appeared during export.

## Pictures

- [Accepted AF2](../../../arms/parts/elbow-covers.jpg) and [assembled comparison](../../../arms/parts/arm-comparison.jpg), 0379f4bb3, 08456c5ce and 9867ffd05. HERO and FRONT now have full barrels, SIDE pairs the ends and BACK keeps the teeth exposed. The guard band still projects. The satin rings are brighter than painted. The truss has more daylight, the chrome reads shorter, the intake is flatter and the curled fingers leave a hole.
- The elbow painting is older. The comparison uses 214 saved hand pieces in the fist, drawings for missing stock, socket, motors and wrist rams, and omits bent digit leads. No in-game review.
- Under models/arms/output/ inspect arms_clip_skins.jpg and arms_clip_seats.jpg. The other runs have arms_wrist_drive.jpg, arms_wrist_joint.jpg, arms_motor_core.jpg (provisional), arms_wrist_ram.jpg and arms_shells_upper.jpg.

## For playable pages

- Leave delivery, bare bend and yoke withdrawal clear. After backAway 535 and rest 536, lock straight at 18.5° and centre roll. E1–E4 are 537–540. Support on the lift. Show the guard tails spreading 22 mm and closing behind both links. Snap both saddles of each shell past centre.
- Slide both cheeks on padded supports. Persist support and each catch across saves. Release each pad only after both corresponding keepers bottom. The cheeks follow the carrier and float 6 mm in or 5 out. Caps and shells follow their individual drums. No rigid bridge between drum rotations.
- Finish nose screws at 582. S1 at 583 wraps three stationary guides clear of the switches. S2 at 584 clips both hoop ends. Remove in reverse before service. Support plates and peel keepers by rocking the buttons. No straight high-force pull. Restore strap wrench and pin spanner access before axle work.

## Not proven and next steps in order

1. Resolve the two motor edge conflicts before promoting the core. Recheck the 620 KB export with accept.py.
2. Fixture-test preload, creep, gloved access, peel force and retention under measured acceleration. The 3 g case, lining friction and 60 N release target are assumptions. Entry uses spread shapes. The motion checks sample design solids and cannot certify continuous flex, loaded movement or tool clearance.
3. Verify finger-end source parity with saved assets, flat poses, manual order and per-number export inventory before game integration. No playable steps, saves or player tests changed.

## Questions

- Should the specified square tooth surfaces on AR-108 and AR-112 receive a named edge exclusion? No exclusion added.
