# Nozzle bell (`bell`)

The booster engine's 1.7 m wide bell, 200 pieces, 37 part numbers (26 our own, 11 shared), 12 pages, about 32 minutes by the kit's count, 620 kg. Pieces and checks are in [bell.py](bell.py), the list in [bell.csv](bell.csv).
![Pulled apart](bell-apart.jpg) ![Half built, finished, and its mouth](bell-together.jpg)

[BP5 installation order](../../../game/handoff/swarm/BP5-interface.md) and [turnover rig](../../../game/rig-redesign/bell.md) give the exact handling sequence, including the second build. The pictures and page counts below group the work by drawing. The game separates long groups, crane operations and hand work.

## How it works
A real nozzle's wall is made of tubes, or it would melt. Here twelve curved **panels** make the wall and **72 tubes** run up it between two hollow rings. No fuel pipe crosses the quarter-turn joint at the neck, so the bell is a **closed loop**, filled once: in the four fat tubes of each bank, which lie on the hot wall, the coolant boils and rises to the **upper ring**; it comes back down in the two thin ones, which stand clear of the wall in the cold air.
Three **hoop bands** hold the wall together against the gas. Copper-coloured **petals** inside take the worst heat. The **neck** screws into the engine on four rollers, and the **lip** is what the player turns it by.

## Pages
It is built **mouth up on a low turntable**, standing on its neck: the player turns the work, not himself. From page 7 the rim is 1.6 m up or more, so he stands on the mobile platform.

| Page | Pieces | Control | Joint | What you see |
| --- | --- | --- | --- | --- |
| 1 Neck ring | 18 | Press and snap | Press fit, pins, spring rings | Four rollers spin on a heavy ring; a thin sleeve shuts their pins in |
| 2 Upper ring | 20 | Torque wrench round the circle | Screws, round seals, one great spring ring | A hollow ring, closed by a plate with 72 holes |
| 3 Wall panels | 24 | Stand in and screw | Foot in a ring, one screw | Twelve petals open like a flower |
| 4 Seams | 12 | Snap on | Sprung strips over folded edges | The gaps vanish: a wall |
| 5 Cooling tubes | 24 | Swing in and screw | Flat foot on a soft seal | Fat tubes on the wall, thin ones clear of it |
| 6 Hoop bands | 24 | Bolt and nut | Lugs, bolts, washers, nuts | Three sizes, each fits at one height only |
| 7 Lower ring | 14 | Crane, then drive wedges | Tube ends in holes, wedges | Twelve tongues come through, a wedge through each |
| 8 Fill it | 3 | Pour and watch | Taper thread | Pour until it runs clear at the other hole; every joint is dry |
| 9 Heat shield | 24 | Quarter turn | Studs, overlapping petals | The inside turns copper |
| 10 Ribs | 12 | Hook in | Hook under a hoop, foot over a ring | Fins stand all round |
| 11 Lip | 24 | Screws | Screws; traps ribs and petals | An ochre rim with long holes for the hands |
| 12 Turn it over | 1 | Crane | Groove | Down on its three rollers; lay in the seal, walk it round once by the rim |

## What moves
- **Into the engine,** checked with every finished piece near the neck against the chamber's real screw ring, wedge ring and catch, **on both engines:** in from below, 100 mm low, a quarter turn up, caught; it can't turn back and all four rollers carry it.
- **Clear of the armour:** 33 mm to the inside of the lower armour's mouth at worst, 25 mm between the upper ring and the armour's edge. Nothing leaves the outline.
- **The studs** pass petal and panel with their ears upright and lock after a quarter turn. The kit's `fits` list has only these. Round each stud the petal has a small pressed seat, flat to the stud. An outer petal goes in 12 mm further inside, then outward onto the panel's boss.
- **Wall panels** lean outward. A hand holds each one until its foot screw is in; the tube plate's edge backs the foot.
- **Turning it home** lifts 620 kg by 100 mm: about 450 N at the rim before friction. That is a hard two-handed pull; sprung rollers in the cradle could take half.

## The stand and the cradle
**They can't be the same thing.** The bell is built mouth up on its neck; it waits mouth down, leaning, on three rollers under the rim. The cradle's rollers follow that lean and its feet grip the hip arm. So the only fixture here is the turntable, 1.2 m wide and 75 mm high; page 12 sets the bell on its cradle, where it stays until the engine comes.

## The second one, and what is ready-made
The same bell, piece for piece, for either engine. After the second neck lands, build again or exchange it for a finished unit through the lip. Turn and seal both bells individually. When building again, work round the wall, tubes and petals in opposite pairs.
Only the **relief valve** comes as a working assembly, sealed and calibrated by its maker. Each tube bank is one brazed part, each hollow lower ring one weldment, the upper ring a single casting and the spring-backed seal one moulding. The player fits every threaded or removable connection.

## Machined seats, January 2027

Use the following dimensions for the contact faces. The schematic solids in [bell.py](bell.py) allow stock for machining and assembly clearance. Keep the original component axes and instance origins. All dimensions here are millimetres.

- BP-261 is 1.5 thick between plate and bank at Z −234.5 and −236.0. Round to 2 only in whole-millimetre inventory sizes.
- BP-264 lug faces finish at t = 4 and 18 from the split. The other half has the opposite sign. Each hoop half has twelve integral lands behind the hot tubes either side of each bank centre at ±11.25°. Each is 6 wide by 16 along the axis. From small to large the bearing radii at band centre are 611.242, 680.1515 and 731.6785, increasing toward the mouth at 45/133, 0.2278955 and 0.2 per mm. Preserve the 0.58 inward relief on the tube bend at Z −800.
- BP-267 has 18 integral Ø13 lands at r814. Bore Ø8.4 through each into the ring. Bring the screw seats up 1.5 from Z −1445 to −1446.5 to touch BP-275 without filling the spaces for ribs or wedges. Extend the bearing under BP-274's foot to Z −1445. Its lip end stays in place.
- BP-276 meets the BP-251 groove floor at Z +214.5. Its fitted model ends at +239.8 with allowance under the engine face at +240. The free spring projects 26 beyond the neck face at +220. Compress to 20 as the gap closes. Apply the deformation only to the seal above the groove.

The left chamber's nine-hole indexing governs the final bell mounting. Use the right bell basis turned 202.5° in the left engine before applying the climb. See the [rig transform](../../../game/rig-redesign/bell.md#engine-transfer) for the order and motion.

## Not proved, and against the README
- Not proved: heat, coolant flow, the pressure the soft tube seals hold, the cradle's own shape. A tube bank is one piece: its six tubes are brazed to two bars, as real ones are.
- **Weight:** thrust, pump, chamber, bell and band come to about 1.7 t; with a 1.2 t top that is **2.9 t a booster, not the 2.5 t** `arms` and `swivel` used.
- 37 part numbers against the 20 to 30 asked for; the 11 extra are shared screws, seals, nuts and rings. No clash with the README's shapes. It gives no coolant connection for the bell: that is why the loop is closed.
