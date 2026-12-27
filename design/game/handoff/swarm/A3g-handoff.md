# A3g whole left arm

Recover from [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in the main checkout. Keep the explicit pause and 35% weekly reserve. R1, swarm/A3g from fde639eb. [Approved C+B, 1A and 2A](../../../arms/direction.md) · [Whole build](../../../arms/parts/whole.md) · [Motion](../../../arms/parts/whole_fit.md).

## Reproduce from the project root

- `python3 -B design/arms/parts/whole.py` passed against both generated ledgers after generation with `--write`. Sixteen sources, 23 units, 2,406 pieces, 506 numbers, 491 component pages and 23,710 kit seconds. Two split pages and 80 further control moves give 573 rows. The 27 sealed numbers account for 104 items. Estimated 8.19 tonnes on the mast and 9.66 tonnes finished before rigging and fluids.
- Additional ledger audit matched all 900 page and stock allocations in both directions, checked every cue and counted at most 18 pickups per page. Sixteen deliberately inverted dependencies were rejected. The design summary adds to the same pieces, pages and seconds. Local links and whitespace checked.
- `python3 -B design/arms/parts/whole_fit.py` passed on the shared files. Both signed delivery checks gave 9.94 mm to the hip allowance, 8 mm at the neck in the rack feed. The scan included 63 wrist positions, 255 elbow and roll pairs, 4,146 clear samples and 121 paths stopped by contact. Append `--contacts` to print all first witnesses.

## Carry forward

1. Follow [the operation ledger](../../../arms/parts/whole.csv) with [the stock list](../../../arms/parts/whole-stock.csv). Keep the junction open until both gland leads terminate. Support the locked elbow on both drums. Use the two forearm trips in A8 at 31f30512, withdrawing after elbow 15 before lowering and after shell 12 before the palm. Recheck mast_cart.py with `--lines` on the combined batch. Keep the rack low before boarding and the tongs through retention and tie recovery.
2. Deliver at 15°, fit the pauldron at 18.5°, splay to 20° before raising with centred roll and wrist. Keep the straight raise separate from a deep bend at zero raise. At 18.5° and 114° raise AR-135 meets CH-918-C. At 140° bend and 50° raise AR-735 meets CH-914-R. Replan the earlier head reach before implementing coordinated movement. The contact grid cannot establish continuous clearance or a safe stopping margin.
3. Verify load ratings, fixture and flexible geometry, chest connections, all equipment, sight and real input before relying on these operations. No game change, rendered review or player acceptance. Keep the left build gate before implementing a mirrored arm. Next step is fresh branch review through the coordinator.
