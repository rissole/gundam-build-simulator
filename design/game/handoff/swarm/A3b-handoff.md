# A3b arm design

Resume from [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in the main checkout. Respect the user pause and 35% weekly reserve. Worktree R1, swarm/A3b from 3563d0ff. The [A3 handoff](A3-handoff.md) lists the remaining arm. Use the approved [C+B, 1A, 2A direction](../../../arms/direction.md) and [part interfaces](../../../arms/parts/README.md).

## Checked design

Run in design/arms/parts, two kit processes at most. The draw commands generate the parts list and design diagrams. These checks use sampled geometry. No game models, manual, player acceptance or rendered review in this packet.

| Check | Evidence |
| --- | --- |
| `python3 -B bone.py draw` and `python3 -B bone.py more` | 177 pieces, 53 numbers, 16 pages. Full bracket and parked lead, real ring, drive insertion, lead through bored gland and cap closure. Four M24 bores and outside tool access. 96 socket entry stations over 1.13 m with the common ring halves in both peg orientations. |
| `python3 -B motor.py` and `python3 -B motor.py more` | 112 pieces per motor. 52 shoulder poses, 817.651 to 1110.364 mm between pins. Body rotated 53% toward the lower pin projection, at least 4.02 mm eye clearance around either tilted pin. Six actual pins checked in the balls, with motor entry, toe sweep and final extension. |
| `python3 -B ring.py draw` | 106 pieces, 35 numbers, 21 pages. 12 upper and 8 lower threads, 160 mm passage, 81 roll angles, detent, stops and socket travel. Gear flank gaps 0.091 to 0.124 mm. |
| `python3 -B finger.py draw` | 107 pieces per finger, 31 numbers and 12 pages. Both lengths, simultaneous curl, neighbours and all three pads on the tie bar. |
| `python3 -B thumb.py draw` | 98 pieces, 33 numbers, 10 pages. Bound f +0.895, four M12 seats, opposition, fist and bar poses. Tip pad squeeze 1.54 mm. |
| `python3 -B palm.py draw` | 99 pieces, 30 numbers, 18 pages. 60 screw seat and driver paths, 30 contacts, all four fingers and thumb installed on actual seats, three thumb gestures and bar. |

The gland nuts are AR-187. The bone shares R-40 with the chest. The wider Ø16 and Ø20 shaft rings in the digits are AR-567 and AR-601. Compare the several G-01 grease nipples across machines before shelf allocation.

## Next interfaces

- At B 3.00 install the shoulder motors and ring. Return the capstan bar before fitting the drive to the fixed post, connecting its lead and closing the cap. Raise to 4.50 before the lower bone. Seat the 20 mm top plate before the blade. Use eight H-16045 from below, r 0.30 starting at 22.5°, tapped 28 mm. The driver needs access before the blade blocks four screws. Park the detent after aligning the lower bone.
- Build the [palm](../../../arms/parts/palm.md) in place from the 24 mm crown plate on the locked wrist. The wrist owes a Ø440 flange, eight M16 on r 0.18 clocked 22.5° and a Ø60 passage. Follow [thumb.md](../../../arms/parts/thumb.md) for the palm seat, bevel, open back and plug window. Preserve the finger rim. Keep the wrist straight for bar pickup.
- Before delivery remove the dust cap and CH-837 pins with clips. Keep upper motor eyes at t 0.660. Fit the socket halves after docking and extend each motor by 18.676 mm to pin it. The pauldron uses M24 sleeves AR-173. October M20 carrier dimensions describe the earlier workshop.
- Workshop still needs to check geared cart trunnions, split pad, temporary motor restraints, cable movement and supported thumb transfer. At B 4.50 strip the cart saddle and test a side lift from e below −0.8, descending mandrels and access from e +1.05. Verify mass, stability, tool access and withdrawal. Test mirror, saves, refusals, cues and real handling in the playable build.
