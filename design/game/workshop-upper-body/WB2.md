# WB2 · Turbopumps on Workbench 3

Design study on `swarm/WB2` from 3688668c. On recovery read [Current shift](../handoff/swarm/board.md#current-shift) and [Dispatch and recovery](../christmas-swarm-plan.md#dispatch-and-recovery) in the main checkout. Run `python3 -B design/game/workshop-upper-body/WB2.py`. It tests the combined layout in memory, using [pump.csv](../../torso/backpack/parts/pump.csv) and the workshop register.

## Stock both pumps from the start

Open the [planned aisle 8](plan.md#the-hall-grows-in-slices) behind staging. Leave aisle 2’s sides for the frame, the two bands on benches 1 and 2 and the existing compact delivery available. Aisle 9 and the new floor rows can wait. No powered transfer or crane route changes for these pickups.

| Before | Placement for Integration |
| --- | --- |
| Closed wall behind the foot store | Open x 16.25–20.30 at z −8.85, roof 3.40. Start the south wind post at x 17.60 above the entrance at 3.90 m. Back wall at −21.65. Use the existing deep aisle kit, both side walls and an unobstructed 2.85 m walk between x 16.85 and 19.70. |
| No pump bins | Start both runs at z −9.05, 0.20 m inside the opening. Use [WEST and EAST](WB2.py) in order, 0.80 m per column. The west side takes 32 BP numbers in k, s, T, m, k. The east side’s second m takes seven hardware numbers. Keep its mouth cabinet free for pocket parts so the Ø218 seal can turn clear of the parked pallet. |
| Shared bank at aisle 3 | H-06016 adds 22 to 26 for 48. H-08025 adds 32 to 13 for 45. Keep both medium drawers, one kind and one card per number. Count the loose chest stock, the first calf engine and both bands. The second calf engine arrives assembled. |
| Two free stands on bench 3 | First pump on E (`prep7`, x 18.65), second on F (`prep8`, x 19.95). Both at y 1.45, z 1.75. Keep them on separate holds after closing the hot sides. Leave bench 4 free. |

Use `deep_half` with a standalone side start of 0.80 m from its normal datum. The script passes the offset through two temporary measurements, never stored columns. Stop the units and floor stripe at −9.05, omit their shallow joins, append the room, section, units and bins before fitting furniture. Register the 39 numbers once, and regenerate rails, rotations and lettering. This placement supersedes the pump entries in [homes.csv](homes.csv). Set the BP-101 pair on the first low half shelf with the front disc first in pickup order. Use the band stack logic and the 6° rail. BP-126 and BP-130 stand unassisted. The remaining open stock uses 6° rails. Recompute from exported boxes.

## Carry, work and park

Keep hand loads within 700 × 610 × 180 mm across, tall and deep, 1.10 m ahead of a level view. BP-108 is 681 × 590 × 171 mm when carried upright. Turn out at x 18.275. Move west to x 17.40 and walk south past the cassette. At z 0.50 step west to x 17.20. Turn east at z 2.93, continue at z 3.20, face the bench 120 mm before the chosen stand and step up to z 3.05. The measured walks are 15.25–18.45 m to E and 16.55–19.75 m to F. The closest gaps are 77 mm by the band on bench 2 and 60 mm by bench 4. Pocket screws follow the cross aisle at z 0.50.

Keep the shaft vertical with fuel up. Put the pump point (P 0, Q 0.071, A −0.670) on the pivot. For BP-101 rooted at (0, −0.8215, 0) in Godot axes, use `station_hold` rotation [90, 0, 0] degrees and position [0, −0.071, −0.1515] before the stand basis. Leave TURN and TILT available. Support the wheel first, the three feet after the frame seats, then tilt through 180° for page 12. Keep each finished pump inlet down for the future cart. The tested sweep including rotor rise and elbow turn has a 464 mm radius, 86 mm inside the stand limit and 372 mm between sweeps. Both pods remain in reach.

## Checks before play

- The zone audit kept the same known violations. Each 14-page set has 108 unique seats. The current register lacks 80 pieces. The reviewed pump exports cover 62 of those. Bearings B-30062 ×4, spring rings R-62 ×2 and seals OR-072 ×4, OR-098 ×2 and OR-218 ×6 still need meshes. Check the H-06016 head against the shared chest model, 9 mm across instead of the booster drawing’s 9.6 mm. Verify the shaft, cover and elbow seats before sharing.
- Rerun the study after registration. Require zero missing pieces, then test stock cards, both disc pickups, full stacks, shared screw withdrawal and swap counts. Check wall openings, sign, room collisions, earlier crane trips and loaded carries in game. The walk proof covers floor boxes, pallets and parked bands. It does not establish player sight lines, moving-load clearance or comfort.
- Test the real holds and controls with both pumps present, including partial turns, the spin test, elbow lock, hot-end access and reload while inverted. Keep each pump secured until a supported handoff to the engine cart works. No game, rendered or player review here.
