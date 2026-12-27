# Run 4a: the spine's webs, side plates and front (group 11b, first part)

**Plain test shapes of all three passed, through the export too** (2026-12-26). Take the numbers, not the plain look: `work/boosters_spine_a/rough.jpg`.

Read [the chest's shared page](../../chest/model-briefs/README.md), then [runs.md](runs.md); with them this brief is complete. RUN is `boosters_spine_a`. Size: about 20 steps. **Robot axes:** X to the robot's right, Y forward, Z up.

The upright box between the boosters, over 2 m tall. Two webs rise from the lower cross piece, shelves and ribs stick out of them like branches, then a front, folded corners ([their own run](11b-spine-corners.md)) and side plates close it. The hand wheel's gears turn between the webs; the drop beam's springs stand outside them. Behind it stays open to the last page, so its inside is seen for a long time. Its depth is **drawn: the forged frame the user chose,** rails along the edges, slanting ribs from knot to knot.
**The look:** view once `models/boosters/output/boosters_thrust_forged.jpg` and `models/boosters/output/boosters_cross_a.jpg`, both passed. Same hand, same weight: the spine stands on that cross piece.
**Where they go,** view once each: `design/torso/backpack/parts/spine-apart.jpg`, `design/torso/backpack/parts/spine-together.jpg`.

| BP- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 329 | Web | 2 | Frame | 2140 × 800 × 56 | 5000 | A steel upright 2.1 m tall, 20 thick. Outside rails 20 and ribs 16 proud, one line of force from the foot to the head; behind the drop beam's guides the rear rail is only 11. Fields 6 deep between them. Inside ribs only above Z 13958, 16 and 12 proud; below, where the gears turn, broad fields 7 deep and nothing proud. A low ring round the shaft's bore outside, a boss round each of the four gear case threads, a lip round both windows |
| 339 | Side plate | 2 | Frame | 1700 × 527 × 39 | 3000 | What you see of the spine from the side, 15 thick: rails 24, ribs 20 proud, zigzag; the rail steps in round the power socket. Fields 5 deep between them; the screws stand on a plain flange outside the rails. A machined ring round the socket's hole. Inside four fields 4 deep between the tabs' slots |
| 333 | Spine front plate | 1 | Frame | 1045 × 860 × 39 | 3200 | Faces the chest, 15 thick: a frame of rails 24 proud, seven ribs 20 proud running to a hub round the wheel shaft's seat. Fields 4.5 deep between them. Behind 4.5 deep, laid out round webs, corner plates and hub |

## What makes it forged

- **Feet.** Each rib's foot is a true fillet of two or three facets, 8 to 12 radius, that runs round the rib's end and into its neighbour's. Where ribs meet, a rounded knot, no sharp crossing. The hub's ring flows into its ribs.
- **Tops.** Every rib and rail has a flat land with both edges broken 2 to 3. Rails stand 4 above the ribs: keep that step, so that one runs into the flank of the other.
- **Field corners** round, 10 to 14, in the triangles too.
- **The drawing is uneven on purpose.** On the web a rib runs on where rib 338 butts on its other side; it stops short of it. Don't close such gaps.

## In this run

- **Relieve:** 329, 333, 339.
- **Paint `K.Steel`:** on 329 the ring round the shaft's bore and the notch for the lower cross piece; on 339 the socket's ring. Nothing else.
- **`r.as_drawn`** and **`r.plain`** aren't needed.
- Webs and side plates have a right and a left: shape the right one, `finish()` makes the left.
- **Order:** 339 first, and look at it beside the lower rear plate; then 329, 333.
- **Triangles** used by the test shapes: 329 2,716, 339 1,324, 333 1,974. The rest is for feet and tops: count after one bay before you round them all.

## Numbers that passed, robot millimetres

- **339, outside,** floor X 563, (Y, Z): (-1986, 13324) (-1986, 13638) (-1807, 13638); (-1986, 13214) (-1986, 13219) (-1766, 13605) (-1766, 13214); (-2090, 13726) (-1766, 13990) (-1766, 13726); (-2129, 13761) (-2129, 14317) (-1786, 14041); (-2092, 14354) (-1766, 14354) (-1766, 14092); (-2129, 14442) (-2129, 14708) (-1838, 14442); (-2093, 14746) (-1766, 14746) (-1766, 14447).
- **339, inside,** floor X 557: Y -2026..-1755, Z 13220..13634; Y -2145..-1755 with Z 13690..14030, 14054..14394, 14448..14785.
- **329, outside,** floor X 224: (-2004, 12778) (-1778, 12967) (-1778, 12778); (-2068, 12792) (-2311, 13159) (-2311, 13166) (-1621, 13166); (-2311, 13310) (-2311, 13581) (-2072, 13310); (-1950, 13250) (-2288, 13634) (-1624, 13634); (-2311, 13775) (-2311, 14278) (-1979, 14278) (-2289, 13775); (-2228, 13775) (-1888, 14326) (-1778, 14058) (-1778, 13775); (-1594, 13746) (-1689, 13978) (-1594, 13978); (-1735, 14306) (-1735, 14398) (-1594, 14398) (-1594, 14282) (-1710, 14282); Y -1755..-1594, Z 13190..13328; Y -1964..-1896, Z 14540..14815; Y -1844..-1774, Z 14445..14815.
- **329, inside,** floor X 217: (-2050, 12778) (-2306, 13165) (-1808, 13165) (-1808, 12778); Y -2235..-1815 with Z 13225..13640 and 13690..13930; Y -1745..-1582 with Z 13035..13330 and 13510..13930; (-2275, 13984) (-2036, 14235) (-1810, 14235) (-1810, 13984); (-2311, 14022) (-2311, 14300) (-2046, 14300); Y -1964..-1896, Z 14262..14815; Y -1844..-1774, Z 14230..14815; Y -1744..-1594, Z 14282..14486.
- **333, front,** floor Y -1539.5, (X, Z), all also at -X: (26, 13046) (26, 13495) (48, 13495) (192, 13254) (192, 13046); (125, 13468) (125, 13594) (339, 13594) (339, 13109); X 248..339, Z 13646..13974; (122, 13646) (122, 13819) (179, 13974) (192, 13974) (192, 13646). One in the middle: (-39, 13742) (-123, 13974) (123, 13974) (39, 13742).
- **333, behind,** floor Y -1545.5, also at -X: X 256..346 with Z 13022..13330, 13356..13664, 13690..13998; X 26..192 with Z 13022..13318, 13342..13498, 13812..13998.

## Traps

- **329, cleat screws** at Y -1755, Z 12870 and 14130 come from inside to X 224: no field outside nearer than Y -1778 there. The cover's, chin's and roof's screws end 25 deep in the web's edges: fields stay 38 off them.
- **329, inside below Z 13940** nothing may stand out: worm case and wheel come past. Outside, bracket 488 lies on the web beside the big window, Y -2100 to -1955, Z 14400 to 14520: no lip there.
- **329, outside, X never past 250,** and not past 241 behind Y -2100 from Z 14120 to 14490: the drop beam's guides.
- **339:** nothing proud at the socket, Y below -2030, Z 13140 to 13640: it is pushed in from outside. The slots at Z 13180, 13660 and 14420 take tabs that end flush.
- **333:** round each of the eight screw heads, X 220 and 395, a flat land of radius 17. The hub's ring starts at radius 83: inside it lies the shaft's seat with its three screws, flat on the plate.

## Done

`r.finish()` prints PASS for all 3, in at most 2 rounds after the first full sheet. Report as the shared page says.
