# Run 5b: hooks, upper eyes, bushes and back plates (group 12b)

**Plain test shapes of all seven passed, through the export too** (2026-12-26). Take the numbers, not the plain look: `work/boosters_upper_b/rough.jpg`.

Read [the chest's shared page](../../chest/model-briefs/README.md), then [runs.md](runs.md); with them this brief is complete. RUN is `boosters_upper_b`. Size: about 20 steps. **Robot axes:** X to the robot's right, Y forward, Z up.

What hangs the boosters on the chest. An eye slides into each end of the upper beam and holds a hinge post; four forged hooks drop over the lips of the chest's pads, pulled tight against the beams by wedges, the upper two backed by a gusset. Ivory plates close the gaps between them. Every one of these is held in both hands before it goes on.
**The look:** view once `models/boosters/output/boosters_cross_b.jpg` (its eye is this eye's elder sister) and `models/boosters/output/boosters_barrel_a.jpg` (ivory), both passed.
**Where they go,** view once: `design/torso/backpack/parts/spine-apart.jpg`, chapters 1 and 3.

| BP- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 346 | Upper eye | 2 | Frame | 455 × 252 × 210 | 2520 | Cast steel: a round boss for the post, a hollow box for a tongue that droops with the beam. On the boss a collar 8 proud at top and bottom, four upright ribs between them on the free outer half, a swept fillet into the tongue. Fields 5 deep on its two broad faces with a land round each dowel's hole; the corners of its hollow round, a lead-in at the mouth |
| 325 | Hinge bush | 8 | Copper | 174 × 174 × 90 | 560 | Right as drawn: `as_drawn` |
| 349 | Upper hook | 2 | Steel | 600 × 240 × 234 | 1640 | A heavy forged hook of 50 mm steel: a long flat shank, a square tenon low on its back, a finger over the top. The throat round, the finger's nose cut and led in from below so that it finds the pad's lip. The faces that bear are lands round shallow machined reliefs; behind, on either side of the gusset's seat, fields 5 deep |
| 348 | Lower hook | 2 | Steel | 300 × 240 × 234 | 1560 | The same hook, half as long: same finger, same nose, same tenon |
| 351 | Hook gusset | 2 | Frame | 360 × 150 × 96 | 820 | Cast: a web 24 thick on a foot. Three fields 5 deep a face, so that ribs run to the hook at each of its two screws; fillets from web to foot |
| 352 | Back plate | 2 | Ivory | 1027 × 420 × 35 | 1540 | Armour 10 thick. Behind, the side you see: three broad calm bays 3 deep with cut corners. Towards the chest two upright ribs 8 proud and two across |
| 354 | Corner filler | 2 | Ivory | 380 × 120 × 35 | 740 | The back plate's little sister: one such bay behind, one rib in front, a small gusset between its two screws |

## What makes it forged (346, 349, 348, 351)

- **Throat.** The inner corners of the hook, where the finger leaves the shank, are true fillets of three facets, radius 8, no more: the chest's pad and lip pass there. The outer corner at the top broad and round, two or three facets, radius 14 to 18.
- **Tenon's root:** a fillet of radius 3 at most, the slot in the plate is square.
- **Feet.** On 346 and 351 each rib and collar meets its wall in a fillet of two or three facets, 8 to 12 radius on 346, 5 to 6 on 351. Where ribs meet, a rounded knot.
- **Tops.** Every rib has a flat land with both edges broken, 2 to 3, 1.5 on the ivory ones. Field corners round, 8 to 12; on the ivory the cut corners stay cut, 30 on 352, 18 on 354.
- **Weight** comes from the broad broken edges: 5 to 8 on the hooks' long back edges, 3 elsewhere.

## In this run

- **Relieve:** 346, 349, 348, 351.
- **`r.as_drawn(325, 'a pressed bush: seat inside, outside and at both ends')`.** No other, and no `r.plain`.
- **Paint `K.Steel`:** on 346 the bore, the two end rings and the tongue's four faces; on 351 the edge against the hook and the sole. Nothing else.
- **346 and 352 have a right and a left;** shape the right one, `finish()` makes the left. The others stand mirrored on the other side and are their own mirror image about X 880 (354: X 650): keep them so.
- **Order:** 349 first, then 348 beside it; then 346 beside the lower eye, 351, 352, 354.
- **Triangles** used by the test shapes: 346 1,608, 349 868, 348 428, 351 534, 352 602, 354 234. The rest is for fillets and broken edges.

## Numbers that passed, robot millimetres

- **346.** Boss round X 2450, Y -1620, radius 105. Collars radius 113 at Z 13872..13898 and 14002..14028; upright ribs 14 wide, out to radius 111, Z 13890..14010, at -75°, -32°, 32° and 75° from +X. On both broad faces (Y -1688 and -1530) fields 5 deep, (X, Z): (2196, 13904) (2322, 13890) (2322, 13985) (2196, 14000) and (2116, 14006) (2240, 13992) (2240, 14070) (2116, 14086), one stepped field between the two dowels. On the sloping top and underside one 5 deep, X 2130..2320, Y -1660..-1560.
- **Both hooks' finger,** T is the throat's height, 14600 on 349, 12980 on 348. Edges cut along X, (Y, Z): top back 17 × 17 from (-1511, T+41); top front 15 × 15 from (-1365, T+41); nose below (-1365, T-35) to (-1379, T-56); lead-in (-1417, T-39) to (-1405, T-56). On top a field 5 deep, X 786..974, Y -1484..-1432; on the nose one 4 deep, X 786..974, Z T-22..T+14. The two upright back edges cut 10 × 10 from Z 14262 on 349, 12992 on 348, to the top.
- **349, behind,** floor Y -1505, (X, Z): (908, 14392) (984, 14392) (984, 14570) (966, 14588) (908, 14588) and its mirror. Floor Y -1507: X 916..984 with Z 14058..14190, X 910..984 with Z 14266..14316, and their mirrors.
- **349, in front,** floor Y -1463: X 904..984, Z 14392..14582 and its mirror; X 784..976, Z 14196..14236. The toe leans back below the pad: (Y, Z) (-1460, 14128) to (-1476, 14030).
- **348, in front,** floor Y -1463: X 784..976, Z 12840..12962. Behind nothing.
- **351,** both faces, floors X 873 and 887, (Y, Z): (-1556, 14330) (-1635, 14330) (-1646, 14298) (-1646, 14270) (-1556, 14270); (-1524, 14452) (-1595, 14452) (-1630, 14346) (-1524, 14346); (-1524, 14586) (-1550, 14586) (-1576, 14508) (-1524, 14508). Fillets from web to foot 13 × 13, Y -1598..-1534. The foot's two rear corners cut 13; its sole relieved 3, X 864..896, Y -1648..-1572.
- **352, behind,** floor Y -1542, X 655..965: Z 13040..13330, 13370..13650, 13690..13960, corners cut 30. In front ribs 14 wide to Y -1527 at X 740 and 880, Z 13030..13975; across to Y -1529 at Z 13350 and 13670, X 625..995.
- **354, behind,** floor Y -1542, X 608..692, Z 14300..14602, corners cut 18. In front one rib 14 wide to Y -1527 at X 650, Z 14262..14602. Gusset 12 thick at X 650: (Y, Z) (-1545, 14250) (-1560, 14250) (-1545, 14271).

## Traps

- **The chest's pads aren't in the check.** They bear on the hooks' front face Y -1460, Z 14150..14600 and 12720..12980 over the whole width, their lip fills Y -1460..-1420 up to T. Nothing may stand out there, not one millimetre.
- **349 is loaded hard:** 346 of 355 MPa at three times the load. No relief deeper or wider below Z 14262, none in front where there is one behind, and no field at all between Z 14236 and 14262.
- **349, behind:** the gusset bears on X 868..892 from Z 14255 up, leave X 856..904 whole there. A land of radius 24 round each bolt hole at X 820 and 940, Z 14350. **348** the same at Z 12800.
- **349, on top at Y -1422..-1410** the neck's back skin rests: no field there.
- **346:** plates 341 and 347 bear on its broad faces, bushes sit in the bore, flush. The post's arm turns above and below: no collar outside Z 13872..14028, no more than 8 proud. The grease nipple sits at +X, Z 13950: no rib there.
- **352, 354 are 10 thick:** 3 a bay on one face only. The plate hangs on two shoulder screws, X 700 and 940, and drops 14 on its way in: nothing proud in front above Z 13975, none on its tongues.

## Done

`r.finish()` prints PASS for all 7, in at most 2 rounds after the first full sheet. Report as the shared page says.
