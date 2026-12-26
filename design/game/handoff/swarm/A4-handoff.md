# A4 mast handoff, 27 December 2026

Use [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in the main checkout on launch or resume. This design update on `swarm/A4` builds on `ea4bd5ce`. See the board for the reviewed commit and CI.

## Decisions and interfaces

The player chose [C+B, 1A, 2A](../../../arms/direction.md). Match [C’s gauntlet and fist under B’s open shoulder](../../../arms/images/arm-mix.jpg), with a turning shoulder and hanging build. The approved direction allowed 3.55 × 7.25 m. The revised glove bases bring this design to **3.65 × 7.25 m**, 8.86 m high. The [painting brief](../../rig-redesign/concepts/mast-prompt.txt) reflects that change. Earlier pictures predate the new cart and glove positions. There was no rendered review or player acceptance of the revision.

Use [mast.md](../../rig-redesign/mast.md) for the step sequence and [A3’s interfaces](../../../arms/parts/README.md#for-the-mast-packet-a4) for the limb. Workshop checked the east site with the ball above (23.70, −4.78) and the loaded cart centred at (17.74, −1.465). The revised step clears the crane column by 20 mm. The cam holds the bone level to B 1.90 before tipping. At B 4.50, pull the latch runner horizontally towards the wrist.

Both arms leave on the east C-yoke with the rider west. Load both toes under AR-169 and land the two magnetic shoes on the tie bar’s detachable end seats. Both sockets engage 40 mm. Drop 0.50 m, advance 1.85 m, rise to ball height 15, cross west to x 14.10, then go to z 9.90. Going forward first at height hits a crane column.

## Evidence and next work

- [mast.py](../../rig-redesign/mast.py) checks 54 stands, reach, sight, geometry, both contact chains at 21 positions per grip and swept departure. [mast_place.py](../../rig-redesign/mast_place.py) checks zones, all three aisle exits, both cart stops and crane clearance to the old upend point. Run both with `python3 -B` from the repository root. The checks use design envelopes. In-memory faults moving either seat by 30 mm or shortening either stay by 10 mm were rejected.
- Workshop independently checked the yoke and departure before the latest tie seat correction. Look found the 30 mm gap at the front seat. Obtain fresh review of the correction.
- Before modelling, settle A3 motor twist, roll drive holes, actual thumb and latch sweeps and the wrist trial. The approved intention is to exercise the wrist on the mast. Only straight-wrist access has been checked. Prove the side change for the right ride, final 15° approach, shoulder insertion and release past the bridge. Keep existing arm delivery until both new loads fly.
- Prepare [Astra briefs](../../../torso/core/model-briefs/02-core-rig.md) under `models/rigs/mast/briefs/` for the head and carriage, cart with replaceable inserts and yoke, then glove and loose tools. Use the [control kit](../../rig-redesign/controls.md), verify socket locks and load retention and replace the block arm with A3 geometry. Models, gameplay, reload checks, feel and player review remain open.
