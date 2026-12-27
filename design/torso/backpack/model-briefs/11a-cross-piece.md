# Run 3a: the lower cross piece's four long plates (group 11, first part)

**Plain test shapes of all four plates passed, through the export too** (2026-12-26). Take the numbers, not the plain look: `work/boosters_cross_a/rough.jpg`.

Read [the chest's shared page](../../chest/model-briefs/README.md), then [runs.md](runs.md); with them this brief is complete. RUN is `boosters_cross_a`. Size: about 20 steps. **Robot axes:** X to the robot's right, Y forward, Z up.

The hinge frame is what both boosters hang on. Its lowest member is a box 4.7 m long: four plates on edge round six diaphragms, a cast eye in each end ([its own run](11a-cross-eyes.md)). A booster of 3.7 t on an arm of 1 t stands on each eye. The player lays the first plate on the rig and builds up from there; the crane brings each plate past at eye height. Its depth is **drawn: the forged frame the user chose,** rails along both edges, posts over the diaphragms, slanting ribs between.
**The look:** view once `models/boosters/output/boosters_thrust_forged.jpg` and `models/boosters/output/boosters_barrel_a.jpg`, both passed. Same hand, same weight.
**Where they go,** view once each: `design/torso/backpack/parts/spine-apart.jpg`, `design/torso/backpack/parts/spine-together.jpg`.

| BP- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 322 | Lower front plate | 1 | Frame | 4680 × 290 × 44 | 6000 | Milled from the solid, 20 thick, in front rails 24 and ribs 20 proud, broken for the hooks at X 720 to 1032. In front fields between the ribs, 8 deep beyond X 1050, 4 further in, a land round each diaphragm's slot. Behind long plain fields, 4 and 3 deep, between the diaphragms |
| 326 | Lower rear plate | 1 | Frame | 4680 × 290 × 42 | 6000 | Only 12 thick, but the frame's face from behind: rails 30 and ribs 26 proud from X 587 outward, a short rail and one post in the middle. Fields 3 deep on both faces, behind between the ribs, inside between the diaphragms. A raised rim round each wrench hole, where the ribs leave room, and round the power tubes' holes |
| 327 | Lower top plate | 1 | Frame | 4280 × 190 × 35 | 3900 | The lid, 15 thick: on top beyond X 1050 rails 20 and ribs 16 proud, fields between them 4.5 deep, further in 3. The same depths below, in long bays. By the tubes, X 245 to 445, a low rib 6 to 7 proud along the middle on both faces. A boss round each long screw |
| 321 | Lower bottom plate | 1 | Frame | 4680 × 190 × 15 | 3060 | The floor, 15 thick, on which all stands. Its under side has no ribs: the rig and the brow bear there. Long fields below, shorter ones above, 4.5 deep beyond X 1050, 3 further in. Above by the tubes the lid's low rib |

## What makes it forged (322, 326, 327)

- **Feet.** Each rib's foot is a true fillet of two or three facets, 8 to 12 radius (327: 5 to 6), that runs round the rib's end and into its neighbour's. Where ribs meet, a rounded knot, no sharp crossing.
- **Tops.** Every rib and rail has a flat land with both edges broken 2 to 3. Rails stand 4 above the ribs: keep that step, so that one runs into the flank of the other.
- **Field corners** round, 10 to 14, in the triangles too.
- **Read along the length.** From 2 m the player sees a rhythm: bays between ribs, a thicker place at each joint. It is drawn uneven on purpose; don't even it out.

## How deep a field may be: the beam's strength hangs on it

| X, both sides | 322 front, back | 326 each face | 327, 321 each face |
| --- | --- | --- | --- |
| **260 to 440, the power tubes** | **none** | **none** | **none: ribs only** |
| 0 to 1050 otherwise | 4, 3 | 3 | 3 |
| 1050 outward | 8, 4 | 3 | 4.5 |

This is the hardest worked steel of the backpack, 616 of 690 MPa beside the tubes. `facts.txt` shows room for more there: **leave it.** Fields at most 220 high on 322 and 326, at most 140 wide on 327 and 321.

## In this run

- **Relieve:** 321, 322, 326, 327.
- **`r.plain(321, 'its sole lies on the rig and bears the brow', '-Z')`,** nothing else. No `r.as_drawn`.
- **Paint `K.Steel`:** on 322 the pads for the hooks, X 760 to 1000. Nothing else.
- **Long plates in the pictures:** of a part over 2 m the sheet shows one end on the left and the middle on the right.
- **Order:** 326 first, and look at it beside the thrust frame's box; then 322, 327, 321.

## Numbers that passed, robot millimetres; every field also at -X

- **322, front,** floor Y -1518, (X, Z): (1175, 12750) (1575, 12750) (1398, 12922) (1352, 12922); (1135, 12768) (1135, 12940) (1312, 12940); (1436, 12940) (1622, 12940) (1622, 12765); (1678, 12750) (1678, 12926) (2030, 12750); (1740, 12940) (2104, 12940) (2104, 12752); X 2194..2246, Z 12750..12940. Floor Y -1514: X 498..572 and 628..688, Z 12748..12942.
- **322, back,** Z 12745..12945: floor Y -1526: X 1145..1605, 1695..2085, 2190..2250. Floor Y -1527: X -250..250, 462..568, 645..800, and 920..1060 with Z 12845..12945.
- **326, behind,** floor Y -1697: the slanting bays of 322, but against the wider posts here (1119, 12768) (1119, 12940) (1312, 12940), then X up to 1631 and from 1669; X 462..568; X 20..145, Z up to 12940.
- **326, inside,** floor Y -1691, Z 12745..12945: X -250..250, 462..568, 645..775, 1145..1605, 1695..2085, 2190..2250; X 800..1060, Z 12855..12945; X 995..1060, Z 12745..12835.
- **327, top,** floor Z 12985.5, (X, Y): (1130, -1655) (1148, -1655) (1305, -1562) (1130, -1562); (1195, -1656) (1362, -1656) (1362, -1578) (1335, -1578); (1388, -1656) (1555, -1656) (1425, -1578) (1388, -1578); (1612, -1656) (1620, -1656) (1620, -1562) (1450, -1562); (1680, -1656) (2005, -1656) (1690, -1565) (1680, -1565); (1768, -1562) (2086, -1656) (2091, -1656) (2091, -1562). Floor Z 12987: X 462..568, Y -1675..-1540; X 645..1040, Y -1675..-1575; X -195..195, Y -1675..-1562.
- **327, below,** floor Z 12979.5: X 1135..1615, 1685..2085, Y -1675..-1538. Floor Z 12978: X -250..250 and 462..568, the same Y; X 645..850 and 880..1060, Y -1675..-1575.
- **321,** Y -1675..-1538. Below, floor Z 12704.5: X 1135..1615, 1685..2085, 2115..2310; floor 12703: X 30..250, 462..568, 645..835, 925..1005. Above, floor Z 12710.5: X 1135..1362, 1388..1615, 1685..1872, 1898..2085, 2130..2175, 2225..2270; floor 12712: X 30..250, 462..568, 645..1060.
- **Ribs by the tubes,** X 245..445, Y -1617..-1593: on 327 to Z 12996 and down to 12969, on 321 up to Z 12721.
- **Triangles** used by the test shapes: 322 3,368, 326 3,540, 327 2,684, 321 1,962. The rest is for feet and tops: count after one bay before you round them all.

## Traps

- **Tab slots.** 22 in each of 321 and 327, 80 long, at Y -1700..-1688 and -1530..-1510: a field nearer than 7 to them leaves too thin a wall. The tabs themselves stay exact.
- **321, above, X 2100 to 2340** is the eye's seat: two narrow fields, no more, or too little of it is left. Below, the brow's bars bear at X 280..320, 844..916 and 1016..1020.
- **322:** a rail or rib may gain nothing at the hooks, X 720 to 1032: the chest's pads stand there.
- **On 327, X 210..230 and Y above -1575 between X 260 and 1020** the webs, the spine's front plate and the back plates stand: no rib, no boss there.
- **326 is 12 thick:** 3 a face leaves 6, the least the check allows. A fourth millimetre on either face fails.

## Done

`r.finish()` prints PASS for all 4, in at most 2 rounds after the first full sheet. Report as the shared page says.
