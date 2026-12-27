# A3f arm oil and control lines

Recover from [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in the main checkout. Respect the explicit pause and 35% weekly reserve. R1, swarm/A3f from 7d8292f4. Use [A3e](A3e-handoff.md), [arm interfaces](../../../arms/parts/README.md) and [line sequence](../../../arms/parts/lines.md). This is a design packet for review.

## What to carry forward

- One arm adds 79 separate pieces, 42 stock numbers, 32 pages, about 22 kg and 15.7 minutes. There are 53 pocket, 10 hand and 16 two-hand picks. Only the two potted branch blocks arrive sealed. Keep the four AR-526 hoses in their wrist ram kits.
- [AR-157](../../../arms/parts/bone.md) receives one Ø14 dry return under the cap, at f +80 and t 1125 mm. The envelope stays fixed. Install AR-351 through the plate, AR-352 before the cap, the four coil contacts before AR-264 and the two wrist branches before AR-342. Wind AR-363 on the stud and bond its folded tab to the outer face of the sliding T head.
- Follow A8 at `31f30512`, `design/game/rig-redesign/mast_cart.md`. Hold both mast shoes loaded and pinned at 0° through pages 10–27 with the cart clear. On page 28 verify ram load before withdrawing the shoes. With both booms parked, drive to 100° then back to 90°. Pin and load both shoes before unloading the drive. Return the cart, lock the deck and prove the raised, pinned heel under load before fitting the shells. Keep both shoes pinned and the deck locked for the wrist trial.
- [Trial cuts](../../../arms/parts/lines.md#elbow-travel) are 4553, 4593 and 4604 mm from three 4650 mm blanks. Preserve the withdrawal stems, four rear tools at 90° and support through the mast stroke. [AR-526 trials](../../../arms/parts/services.md#access-and-movement) are 2360, 2505, 3731 and 3605 mm including the collets. Fit six clips, four moving guides and six gates during wrist ram pages 19–20 and test on wrist page 30.

## Checks and next action

In design/arms/parts run `python3 -B lines.py draw`, `python3 -B lines_fit.py`, `python3 -B services_fit.py` and `python3 -B bone.py more`. Limit the machine to two kit processes. Use the corrected [shells](../../../arms/parts/shells.py) from 1326aba8 with the current shared kit when bringing R1 forward.

The checks cover the gland and five dry contacts, 17 roll positions, four M24 sockets, pressure isolation, 141 bends for fixed length, slot travel, preload and radius, 29 solid elbow poses, two withdrawal stems, four rear tools, 30 cuff stations and 63 wrist poses. Minimum sampled centre radii are 45 mm on oil, 55 mm on the trunk and 23 mm by the wrist heads. These are geometry limits. Verify pressure ratings, swages, forces, wear, sag, actual tool access and loaded movements before freezing stock.

Request fresh review, then join the [whole-arm checks](A3e-handoff.md#next-interfaces) and A8 mast controls. At a bend `a` use `lines_fit.pose(a)[1]` for fittings in forearm axes. Add `kit.pipe(lines.run(i,a),lines.RADII[i])` for all three lines. Check both deliveries, moving rack and mast, both shoulder stops and the 130° raise. Require the left-arm play gate before mirroring. No game implementation, rendered review or player acceptance in this packet.
