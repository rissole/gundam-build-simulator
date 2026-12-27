# Run 5c: what closes the spine (group 12c)

**Plain test shapes of all six passed, through the export too** (2026-12-26). Take the numbers, not the plain look: `work/boosters_upper_c/rough.jpg`.

Read [the chest's shared page](../../chest/model-briefs/README.md), then [runs.md](runs.md); with them this brief is complete. RUN is `boosters_upper_c`. Size: about 15 steps. **Robot axes:** X to the robot's right, Y forward, Z up.

The last plates round the spine box: a folded front above the upper beam, two folded chin halves round the power tubes below, a roof with a lid for the oil can, and the big rear cover whose slots let the drop beam travel. The dark ones carry on the forged frame of the box, the ivory ones are its armour and stay calm.
**The look:** view once `models/boosters/output/boosters_spine_a.jpg` and `models/boosters/output/boosters_spine_b.jpg`, both passed. 356 stands right above their front plate and corners and carries the same lines on.
**Where they go,** view once each: `design/torso/backpack/parts/spine-apart.jpg`, `design/torso/backpack/parts/spine-together.jpg`.

| BP- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 356 | Top front plate | 1 | Frame | 1106 × 560 × 229 | 2480 | 15 thick, folded round both front corners. Rails 24 and ribs 20 proud, on the folds 12 and 10; fields 4.5 deep between them, and as deep behind |
| 355 | Chin half | 2 | Frame | 690 × 632 × 575 | 1640 | A folded plate only 10 thick, leaning inward to a narrow foot. Outside a frame of ribs 9 proud on both leaning plates, slanting ribs 8, a collar round the tube's hole; fields 3 deep between them. Inside plain |
| 357 | Roof | 1 | Frame | 1132 × 613 × 72 | 2680 | 15 thick, an eight-sided plate with a window and two short wings that shed water. Below fields 4.5 deep between the webs' seats; on top two reliefs under the lid; front and rear edge cut |
| 358 | Service lid | 1 | Ivory | 820 × 430 × 12 | 760 | One broad calm bay 3 deep with cut corners on top, a rim round it; below three reliefs |
| 361 | Rear cover | 1 | Ivory | 1748 × 916 × 17 | 1760 | The biggest face of the backpack from behind, 8 thick: smooth, with a low band 5 proud and 22 wide along its outline and across it. Both long edges folded in |
| 362 | Wheel plate | 1 | Frame | 460 × 200 × 10 | 800 | A small dark plate round the hand wheel's shaft: one bay 3 deep above the hole, its upper corners cut like the plate's |

## Form

- **Forged (356, 355).** Each rib's foot a true fillet of two or three facets, 8 to 12 radius on 356, 5 to 6 on its folds and on 355. Every rib and rail has a flat land with both edges broken 2 to 3, 1.5 on the low ones. Rails stand above the ribs: keep that step. Where ribs meet, a rounded knot.
- **Folds** of 356 and 355 are bent plate: the outer edge a clean bend of two or three facets, radius 12 to 15, that passes under the rails. The rails of front and fold meet at it.
- **Armour (358, 361).** Few edges, all of them clean: bay corners cut, not round, a rim broken 2, the outline broken 3. On 361 the band runs into itself at every corner, both its edges broken 1.5; where it breaks off, its end slants down over 10.
- **Field corners** on the dark plates round, 10 to 14, in the triangles too.

## In this run

- **Relieve:** 356, 357, 358.
- **`r.plain`,** three: `r.plain(355, 'its inside is shut for good by its own screws', '-X')`, `r.plain(361, 'its inside, 8 thick, lies on the webs and is shut for good', '+Y')`, `r.plain(362, 'it lies on the rear cover', '+Y')`. No `r.as_drawn`.
- **Paint `K.Steel`:** on 357 the rims of the two guide rod holes, on 362 the rim of the shaft's hole, 4 wide. Nothing else.
- **355 has a right and a left;** shape the right one, `finish()` makes the left. The others are their own mirror image about X 0, but for the lid's pivot and studs.
- **Order:** 356 first, and look at it beside the spine front plate and the corner plate; then 355, 357, 361, 358, 362.
- **Triangles** used by the test shapes: 356 1,500, 355 798, 357 1,118, 358 320, 361 1,102, 362 384. The rest is for feet, bends and broken edges.

## Numbers that passed, robot millimetres

- **356, front,** floor Y -1539.5, (X, Z), also at -X: (366, 14752) (59, 14752) (366, 14544); (200, 14596) (26, 14714) (26, 14322) (200, 14413); (366, 14444) (68, 14288) (366, 14288).
- **356, behind,** floor Y -1545.5: X -188..188 and 246..412, also at -X, each with Z 14258..14506 and 14532..14782.
- **356, on the folds.** u runs along the fold from (X 430, Y -1550) towards the side, 45° back; (u, Z), 4.5 deep, outside: (41, 14336) (116, 14497) (41, 14497); (133, 14277) (133, 14438) (58, 14277); (116, 14539) (41, 14703) (41, 14539); (58, 14763) (133, 14599) (133, 14763). Inside u 26..146, the two heights as behind.
- **355** in the planes of its two leaning plates, 3 deep, outside only; v runs up along the plate from Z 12720.
  Rear plate, (X, v): (388, 413) (241, 413) (241, 266) (388, 266); (222, 215) (37, 369) (37, 61) (222, 115); (222, 78) (104, 43) (222, 43).
  Side plate, (Y, v): (-1788, 55) (-2117, 314) (-1979, 55); (-1779, 357) (-2114, 357) (-1757, 76) (-1757, 283).
  In code: rear plate, X, `-2.10-(.25*v+.38*h)/K`, `12.72+(.38*v-.25*h)/K`, K .45486, in metres, h outward, the plate's outer face at h -.0095, the fields' floor at -.0125. Side plate `.46+(.12*v+.38*h)/K`, Y, `12.72+(.38*v-.12*h)/K`, K .39850.
- **357, below,** floor Z 14864.5: X 246..440, Y -2004..-1684, also at -X; X -196..196 with Y -1728..-1562 and -2142..-2022. On top, floor Z 14872: X 204..330, Y -2000..-1740, also at -X. Front and rear edge cut 9 × 9 on top, X -330..330.
- **358, on top,** floor Z 14884: X -300..300, Y -2023..-1725, corners cut 38. Below, floor Z 14878: X -162..162, Y -1986..-1754; X 206..326, Y -1996..-1744, also at -X.
- **361, outside,** bands 22 wide to Y -2363. Along the bottom Z 13113..13135, X -292..292; up the slanting edge to (452, 13404); upright X 430..452, Z 13404..14122; upright X 241..263, Z 14100..14849. Across: Z 13404..13426 with X -204..204 and 238..436; Z 14100..14122 with X 238..436; Z 14827..14849 with X -204..204. All also at -X.
- **362, outside,** floor Y -2365: X -62..62, Z 13694..13922, the two upper corners cut 22.

## Traps

- **361 slides up 280 into its place,** and the check moves it past its own screws (X ±220, Z 13180, 14050, 14700) and the wheel plate (X ±100, Z 13530..13990): below these, for 280, nothing may stand out. That is why the bands across are broken at X 204..238. Don't close them.
- **361 is 8 thick:** nothing sunk, on either face. Its two slots, X 270..390 from Z 14140 up, let the beam's necks travel: no band nearer to them than 7.
- **356:** screw heads at X 220, Z 14550, also at -X: a flat land of radius 17. Its wings, X 538 to 553, lie on the side plates: leave them. The webs bear behind on X 200..240.
- **355:** two screw heads at X 220, 287 and 407 up the rear plate: the same land. The power tube passes through its hole with 11 to spare: the collar gains nothing inward. The next part is 2 away at the chin's middle, X 0.5: nothing there.
- **357:** the lid lies on its top: only the two reliefs, no more, or too little seat is left. Screw heads are sunk at X 220, Y -2120 and -1620, also at -X.
- **358** is 12 thick: 3 on top and 3 below leaves 6, the least the check allows.

## Done

`r.finish()` prints PASS for all 6, in at most 2 rounds after the first full sheet. Report as the shared page says.
