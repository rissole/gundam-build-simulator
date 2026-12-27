# Run 5a: the upper beam's plates, flanges and diaphragms (group 12a)

**Plain test shapes of all five passed, through the export too** (2026-12-26). Take the numbers, not the plain look: `work/boosters_upper_a/rough.jpg`.

Read [the chest's shared page](../../chest/model-briefs/README.md), then [runs.md](runs.md); with them this brief is complete. RUN is `boosters_upper_a`. Size: about 20 steps. **Robot axes:** X to the robot's right, Y forward, Z up.

The beam across the top of the spine, 4.7 m long: the boosters hang on its ends, its four hooks carry everything to the chest. Its ends droop from X 1050 outward. The player slides the rear plate into the webs' notches by crane, sets the flanges' tabs into it, threads the diaphragms on tie rods and closes it with the front plate. Its back and front both show to the last page. The depth is **drawn: the forged frame the user chose,** rails along the edges, slanting ribs from knot to knot.
**The look:** view once `models/boosters/output/boosters_cross_a.jpg` and `models/boosters/output/boosters_spine_a.jpg`, both passed. This is the lower cross piece's sister: same hand, same weight, lighter.
**Where they go,** view once: `design/torso/backpack/parts/spine-apart.jpg`, chapter 3. The plates are still flat in that picture; `start.jpg` has their depth.

| BP- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 341 | Upper rear plate | 1 | Frame | 4680 × 371 × 32 | 6000 | 12 thick. Behind, rails 20 and ribs 16 proud, posts at the bends and at every diaphragm, fields 3 deep between them. Inside long bays 3 deep |
| 347 | Upper front plate | 1 | Frame | 4680 × 371 × 44 | 6000 | 20 thick, faces the chest. Rails 24 and ribs 20 proud, fields 5 deep between them, broad flat pads where the hooks bear. Inside long bays 4 deep |
| 342 | Middle flange | 2 | Frame | 2100 × 190 × 12 | 1780 | The same plate above and below: fields 3 deep on both faces |
| 343 | Outer flange | 4 | Frame | 1038 × 190 × 12, sloping | 1500 | The same plate four times: three fields 3 deep on each face |
| 344 | Upper diaphragm | 4 | Frame | 158 × 150 × 40 | 720 | A strut, held in the hand: the tie rod's tube with a web above and below it, a window in each, four gussets left in the corners |

## What makes it forged

- **Feet.** Each rib's foot is a true fillet of two or three facets, 8 to 12 radius, that runs round the rib's end and into its neighbour's. Where ribs meet, a rounded knot, no sharp crossing.
- **Tops.** Every rib and rail has a flat land with both edges broken 2 to 3. Rails stand 4 above the ribs: keep that step, so that one runs into the flank of the other.
- **The bend** at X 1050 is one clean fold in rail and plate, not a rounded one.
- **Field corners** round, 10 to 14, in the triangles too. On 344 the windows' corners 8, their rims broken, and a fillet where web meets tube.

## In this run

- **Relieve:** 341, 347, 342, 343, 344. No `r.plain`, no `r.as_drawn`.
- **Paint `K.Steel`:** on 341 the cleats' lands, X 130 to 210, Z 14060 to 14200, also at -X; on 347 the hooks' pads, X 720 to 1040; on 344 its two ends. Nothing else.
- **Long plates in the pictures:** of a part over 2 m the sheet shows one end on the left and the middle on the right.
- **Order:** 341 first, and look at it beside the lower rear plate; then 347, 342, 343, 344.
- **Triangles** used by the test shapes: 341 3,142, 347 3,224, 342 1,348, 343 226, 344 256. The rest is for feet and tops: count after one bay before you round them all.

## Numbers that passed, robot millimetres; every field also at -X

- **Bays of both plates outward of the bend,** (X, Z), behind on 341 and in front on 347: (1510, 14021) (1332, 14139) (1153, 14063); (1433, 14135) (1594, 14028) (1594, 14113); (1955, 13969) (1646, 14091) (1646, 14005); (1799, 14087) (2099, 13968) (2099, 14047); X 2194..2246, Z 13938..14032.
- **341, behind,** floor Y -1697, those and X 26..103, Z 14075..14185; (303, 14185) (303, 14098) (442, 14185); (504, 14075) (504, 14162) (365, 14075); (647, 14185) (647, 14099) (759, 14185); (966, 14075) (833, 14176) (702, 14075); (908, 14185) (1024, 14096) (1024, 14185); (1076, 14181) (1076, 14087) (1122, 14106) (1122, 14175); (1180, 14131) (1246, 14159) (1180, 14168).
- **341, inside,** floor Y -1691: X -130..130, 235..565, 640..1030, all with Z 14050..14210; (1075, 14043) (1590, 13983) (1590, 14143) (1075, 14211); (1650, 13976) (2080, 13925) (2080, 14079) (1650, 14135).
- **347, front,** floor Y -1515, those of the first line and (140, 14075) (26, 14162) (26, 14075); (82, 14185) (196, 14098) (196, 14185); (388, 14075) (248, 14165) (248, 14075); (314, 14185) (454, 14095) (454, 14185); X 506..572 and 628..682, Z 14075..14185; (1078, 14181) (1078, 14088) (1246, 14159).
- **347, inside,** floor Y -1526: X -195..195, 235..565, 640..800, 960..1030, all with Z 14050..14210; outward of the bend the two long bays of 341.
- **342,** floor Z 14029 above and 14023 below, both the same: X -195..195 and 245..535, Y -1675..-1568; X 590..672, 728..818, 942..1035, Y -1675..-1580.
- **343,** measured along the plate from its inner end at X 1056: 35..335, 365..675, 705..1010. Above, Y -1632..-1546; below, Y -1672..-1546; 3 deep square to the plate.
- **344,** the window above, (Y, Z), right through in X: (-1672, 14162) (-1546, 14162) (-1572, 14192) (-1646, 14192); the one below is its mirror about Z 14130.

## Traps

- **341, behind, X 1122 to 1180, Z 14100 to 14160** is flat: the boosters' arm rests on its rubber stop there, at X 1150, Z 14129. And nothing behind may stand further out than Y -1720: the next part is 2 away.
- **347, X 720 to 1040:** no field, no rib, no gain in front: the hooks bear on it. Round the four nuts, X 600 and 1620, a flat land of radius 17.
- **341 and 342, 343 are 12 thick:** 3 a face leaves 6, the least the check allows. A fourth millimetre on either face fails. And 5 and 4 on 347 is all its strength allows: no deeper.
- **Tab slots,** 80 long, in both plates along the upper and lower edge: a field nearer than 7 to them leaves too thin a wall. The rails run inside them and the tabs' ends show: don't lead a rail over a slot. The tabs of 342 and 343 stay exact.
- **343, above, Y -1700 to -1632** stays flat: the power lead's clips sit there.
- **342 and 343 are the same plate above and below.** What you do to one face must be right in every place: the check looks at all of them.

## Done

`r.finish()` prints PASS for all 5, in at most 2 rounds after the first full sheet. Report as the shared page says.
