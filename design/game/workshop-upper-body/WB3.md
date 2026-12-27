# WB3 · Two combustion chambers

Design study from `fd3ff16c`. On recovery read [Current shift](../handoff/swarm/board.md#current-shift) and [Dispatch and recovery](../christmas-swarm-plan.md#dispatch-and-recovery) in the main checkout. Run `python3 -B design/game/workshop-upper-body/WB3.py`. With `--stock-root <checkout>` it reads another checkout’s assets and exports. Checked with [WB2](WB2.md) in memory and with the authored pumps at `0b77f31f`.

## Stock on day one

| Before | Placement in metres |
| --- | --- |
| Aisle 8 has pump bins and empty shelves | Append [WEST and EAST](WB3.py) behind the pumps, west from z −13.05 and east from −10.65. Use one bin per number. Leave the end wall and aisle 9 alone. |
| H-06016 ×48 and H-08025 ×45 | Add 16 of each to the same drawers for 64 and 61. Keep all 48 H-10035 and 40 H-12035 together by number in the west cabinet. Reconcile the wider booster heads with the offline chest drawings before adding those chest pages. |
| Bands occupy both long holds. Pumps occupy E and F | Keep them there. Build one screw and wedge pair each on G and H. The long hold on Workbench 4 stays unavailable while either pair waits. |
| Clear floor north of the hip stock | Fit one low bench at x 0.06–4.79, z 1.49–2.61. Butt the 100 mm high base tie against the yaw stand at x 3.16–3.34, z 2.61–3.90. Leave hip restraints alone. Along z 2.05 at y 0.44 set both BP-156 wedges at x 0.64 and 1.82 and both BP-157 flares at 3.00 and 4.23. The flares start on their working pads. Use [kit](../../../models/rig-kit/NOTES.md) slate steel, rubber seats and yellow locks. |

## Handling and support

- **Carry.** Level BP-151 in bell coordinates before shelving. Its two 980 × 980 × 180 mm rings fit one P rack in depth on the 6° rail. Keep the front copy first. Carry the broad face upright. Turn out at the aisle centre after stepping 100 mm away from the shelf. Come south at x 17.40. Turn east at z −0.22 for G/H or west there for the low bench. The [path check](WB3.py) includes the extra hold distance for wide parts. Loaded walks run 19.96–22.46 m to G/H and 26.59–36.02 m to the flares, with at least 50 mm clear.
- **Pages 1–2.** Stand the tracks open downward. Centre G/H on bell point (0.018, 0, 0.207). Support BP-151 at radius 0.477 and BP-156 in stock at 0.450, both at 45°, 165° and 285°. Ride the wedge over and lower along the dowel. Keep the shoes locked through all four screws. The pair sweeps a 529 mm radius against a 550 mm limit. **The registered box fails the station check.** Use separate collision sectors for the rings and retest the sweep and stack with their corners. Keep the stand limits.
- **Pages 3–14** can precede the pair. Seat each flare on six pads at radius 0.425. On page 15 grip both faces of the secured BP-161 rim at radius 0.485, 0° and 180°. Lift and invert about A −1.4175, allowing 705 mm for the body. Land on six Ø12 mm pads at radius 0.326, starting at 30° and spaced 60° apart. They meet the guide lands and miss both ports. Release the magnets once held. Fly the pair separately, invert it, align the arrow and seat it. Use the left frame’s nine-hole offset once. Fit all sixteen screws before lifting again.

## Crane reservation and handoff

Ride south of the load, offset 2.35, deck 1.80 above its bottom. Reserve 580 mm either side for the gripped load, 850 during turns at 10 m, beam 3.50 above the bottom. Use a steel lifting frame with captive jaws for the aluminium and titanium. The eight sweeps include the neighbouring work, suspension and rider. Least gap 50 mm. The earlier hip and ankle cradle lifts retain 60 mm or more by the new bench.

Keep both inverted chambers here until [thrust](../../torso/backpack/parts/thrust.md) has its cart and pump. Shift the [planned](plan.md) cart from (−0.65, 18.86) to (−0.65, 18.50). This opens the gap to the service bed from 440 to 800 mm. Recheck the hoist stroke and parking before introducing those machines. Hang the chamber at (1.46, 1.70, 18.50) for t12, raise to 3.25 then cross and lower to 1.54. Build Sequence must resolve support through t15. A landed seat must take the load before the magnets release and before fastening. Check independent cart shoes against barrel access.

[318 seats](../../torso/backpack/parts/chamber.csv) checked. Missing exports are OR-037 ×8, OR-068 ×2, OR-327 ×4 and OR-410 ×4. Keep compact delivery. The study uses swept boxes and contact centres. It leaves jaw travel, strength and mating fits to equipment design. Before play require real shoes, interlocks and collision fits, both occupied benches and full stock on fresh boot, unchanged clutter limits, pickup and seating from both sides, ridden turnover and release, retained identities on swap and reload. Recheck existing trips and cart joints in game. No runtime, rendered or player review.
