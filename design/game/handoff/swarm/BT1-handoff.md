# BT1 · Independent chamber receivers

On resume read [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in the main checkout. Keep the 35% reserve. R1, swarm/BT1 from df31312c. Coordinator owns the commit, review and CI.

## What changed

[Engine cart](../../rig-redesign/engine_cart.md) and [gauge](../../rig-redesign/engine_cart.py) cover both service and cart landings from [WB3](../../workshop-upper-body/WB3.md). Each receiver carries the chamber directly under BP-157 on four recessed soles. The rider pins the shoes 30 mm high, lands and releases before hand work. Keep the cart pinned until the last M16. Prove the barrel holds, lower the unloaded shoes 24 mm, retract, fold and stow. [Thrust](../../../torso/backpack/parts/thrust.md) and its source pages t12, t13, t15 agree. The illustration still shows the low cart alone.

## Reproduce

- Run `python3 -B design/game/rig-redesign/engine_cart.py`. The final design run took 67 s. Both hands passed, including eight actual head fits, 160 GLB bearing points, the 790 mm passage and 223 mm crossing clearance with lead. Six hanging screws plus nut and lead fit. Seven contiguous 30° driver swings, two half slides, two seam pins, two keepers and twelve star pairs clear. Sampled 29 floor rays plus near support views. The design contract covered 17 operations, 370 single faults and four handoffs.
- Thrust source diff changes only three page descriptions. Temporary regeneration of thrust.csv matched byte for byte. The 18 regenerated thrust rows in whole.csv matched, and both units' 36 register rows agree. The design walk found 21 states and no dead ends. No private model changes or generator drift.
- Before integration check the full WB4 lifting jaws, moving compact controls, rider sight, load and pressure proofs, real input, obstruction and reload. The gauge samples nominal geometry and assumes sensor states. No rated equipment, runtime, appearance or player verdict. Follow the verification plan in the study. Fresh review next.
