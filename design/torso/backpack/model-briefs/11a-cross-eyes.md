# Run 3b: eyes, diaphragms, floor, cleats, tubes, seats (group 11, second part)

**Plain test shapes of all six parts passed, through the export too** (2026-12-26). Take the numbers, not the plain look: `work/boosters_cross_b/rough.jpg`.

Read [the chest's shared page](../../chest/model-briefs/README.md), then [runs.md](runs.md); with them this brief is complete. RUN is `boosters_cross_b`. Size: about 25 steps. **Robot axes:** X to the robot's right, Y forward, Z up.

What goes in and round the lower cross piece, a box 4.7 m long of four plates ([its own run](11a-cross-piece.md)): a cast eye slides into each end and carries a booster of 3.7 t, six cast walls keep the box from folding, a floor lies behind it, two bored tubes run right through, and cleats tie the spine's webs to it. Most of it is held in the hand; the eyes hang on the crane.
**The look:** view once `models/boosters/output/boosters_thrust_forged.jpg` and `models/boosters/output/boosters_barrel_a.jpg`, both passed. Same hand, same weight.
**Where they go,** view once each: `design/torso/backpack/parts/spine-apart.jpg`, `design/torso/backpack/parts/spine-together.jpg`.

| BP- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 324 | Lower eye | 2 | Frame | 455 × 300 × 210 | 2560 | Cast steel, the heaviest-looking part of the frame: a round boss for the post and a hollow box, the tongue, that slides into the beam's end. On the boss a collar 8 proud at top and bottom, upright ribs between them on the free outer half, a swept fillet where it flows into the tongue. The tongue's faces are seats: fields 5 deep, a land round each dowel's hole; the corners of its hollow round, a lead-in at the mouth. Clip the corners of the raised block on top |
| 323 | Lower diaphragm | 6 | Frame | 260 × 178 × 44 | 580 | Cast wall 20 thick with a bored post in its middle: an X of ribs from the post to the corners, a window right through on each side with round corners, a true fillet along the post, a crisp tab |
| 328 | Floor plate | 1 | Frame | 872 × 383 × 12 | 1620 | Plate 12 thick, corners cut back: below four fields 3 deep, two between the feet's slots and one outside each; on top a fan of ribs 7 proud from the tongue, never more than 170 apart; raised rims round the slots |
| 330 | Cleat | 4 | Frame | 140 × 90 × 80 | 760 | Forged angle, 12 thick: a low gusset at each end of the fold, clear of the web screw's head, a rounded heel, pads round the three screws, the outside sunk 4 between the two beam screws, corners cut |
| 331 | Power tube | 2 | Steel | 575 × 211 × 190 | 1860 | A bored tube the player looks through, only 6 thick: **nothing is sunk in it.** Over its upper half three bands 6 proud between ear and port cap, two ribs that run into the ear and brace it; the ear with a drawn outline and cut corners |
| 332 | Shaft seat | 2 | Steel | 136 × 136 × 44 | 1260 | Turned bearing seat: a shoulder, a groove for the ring, its outer face turned back 2 to 3 deep between a lip round the bore and one at the rim, six scallops 3 deep round the rim (they alone are too little) |

## What makes it forged (324, 323, 330)

- **Feet.** Each rib and collar meets its wall in a true fillet of two or three facets, 8 to 12 radius on 324, 4 to 5 on 323 and 330. Where ribs meet, a rounded knot, no sharp crossing.
- **Tops.** Every rib has a flat land with both edges broken, 2 to 3 on 324, 1 to 1.5 on the small ones.
- **Outer corners** of the castings broad and round, 6 to 10 radius in two facets on 324's tongue where no plate bears.

## In this run

- **Relieve:** 324, 323, 330.
- **Paint `K.Steel`:** on 324 the bore, the two end rings and the tongue's four faces. Nothing else.
- **No `r.as_drawn`, no `r.plain`.**
- **Only 324 has a right and a left;** shape the right one, `finish()` makes the left. 323, 330, 331 and 332 stand mirrored on the other side and are their own mirror image: keep them so.
- **Order:** 324 first and look at it beside the thrust frame's box; then 323, 331, 330, 328, 332.

## Numbers that passed, robot millimetres

- **324.** The boss stands round X 2450, Y -1620, radius 105. Collars radius 113 at Z 12722..12748 and 12958..12984; upright ribs 14 wide, out to radius 111, Z 12740..12965, at -75°, -32°, 32° and 75° from +X. On both broad faces of the tongue (Y -1688 and -1530) fields 5 deep: X 2114..2242 with Z 12822..12957, and X 2202..2326 with Z 12733..12866, one stepped field between the two dowels. Below (Z 12715) one 5 deep, X 2150..2250, Y -1650..-1568.
- **323.** Windows right through, (Y, Z): (-1674, 12750) (-1674, 12940) (-1641, 12880) (-1641, 12810), and (-1548, 12750) (-1548, 12940) (-1577, 12880) (-1577, 12810).
- **328.** Below, floor Z 12723, both sides of the middle: X 8..196, Y -2050..-1715; X 244..420, Y -1970..-1715. On top ribs 14 wide to Z 12739 at X 0 and ±150 from Y -2055, ±300 from Y -1970, all to Y -1715.
- **330.** Gussets 7 thick at both ends, legs 21 long. Outside of the beam leg a bay 4 deep, open at the edge X 130, Z 12848..12892. Seats relieved 2.5: on the beam's X 152..200, Z 12844..12896; on the web's Y -1778..-1712, Z 12814..12850 and 12890..12926. Corners of the web leg cut 23 × 30, only to X 205.
- **331.** Bands 14 wide to radius 92 round X 350, Z 12820, at Y -1975, -1895 and -1815, from -15° to 195°. Ribs 12 wide at 45° and 135° from Y -1890, radius 91, to the ear at Y -1705, radius 95.5.
- **332.** Outer face turned back between radius 50 and 60; six scallops of radius 23, their middles on radius 88, the first at 30°.
- **Triangles** used by the test shapes: 324 1,802, 323 326, 328 594, 330 370, 331 1,776, 332 1,232.

## Traps

- **324, low outside:** no collar below Z 12722, the beam's floor plate runs up to the boss. At its top the arm's open stop passes 4 mm beyond the collar: no more than 8 proud. The grease nipple sits at +X, Z 12850: no rib and no collar there.
- **324, the tongue's under side** is a seat on the floor plate, which has fields of its own: one small field, no more, or too little of it is left.
- **331 passes through both plates from behind:** ahead of the ear (Y above -1700) nothing stands out of radius 86. Under it the floor plate is 2 away: no band between 200° and 340°. Behind Y -1990 the port cap goes over it.
- **330:** at most 10 may stand out past the drawing, so the gusset stays low. The seats' outer edges are exact.
- **323's end faces** bear on the plates above and below, its front and back edge on the other two: keep a border 14 wide round the windows.

## Done

`r.finish()` prints PASS for all 6, in at most 2 rounds after the first full sheet. Report as the shared page says.
