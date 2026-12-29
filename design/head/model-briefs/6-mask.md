# Head run 6: the mask

Read [README](README.md) first. RUN is `head_mask`. The lower face: a hard folded nose, a muzzle with three slots, two calm dark sides, and over each a pale cheek plate. Under the eyes this is what gives the robot its jaw. 5 numbers, 13 pieces.

| HD- | Part | Copies | Finish | Triangles |
| --- | --- | --- | --- | --- |
| 311 | Mask | 1 | Frame | 14000 |
| 312 | Fork | -R, -L | Frame | 3000 |
| 313 | Cheek plate | -R, -L | Ivory | 4400 |
| 314 | Standoff | 6 | Frame | 240 |
| 315 | Pin with flange | 2 | Frame | 500 |

## The mask's outside

Corners in mm, the same at −x. The drawing is put together from blocks, with overlaps and small steps where they meet. **You make one folded skin from this net,** 12 thick, 8 on the return:

| | Corner | x, y, z | | Corner | x, y, z |
| --- | --- | --- | --- | --- | --- |
| A | nose, top | 49, 865, 16448 | H | nose, rear | 105, 730, 16447 |
| B | nose, foot | 62, 910, 16300 | I | foot | 280, 763, 15696 |
| C | muzzle, top | 126, 998, 16188 | J | foot | 500, 662, 15708 |
| D | muzzle, foot | 128, 930, 15731 | K | foot, outer | 655, 591, 15720 |
| E | chin | 130, 860, 15696 | L | top, outer | 655, 591, 16336 |
| F | side, inner top | 200, 800, 16200 | M | return, front | 812, 517.5, 15720 to 16319 |
| G | side, inner foot | 200, 800, 15746 | N | return, rear | 812, 427, 15720 to 16319 |

- **Front strip,** across x 0 from corner to mirrored corner: nose A–B, bridge B–C, muzzle C–D, chin D–E. Four flat fields.
- **Nose side:** A–B–F, A–F–H and H–F–T. T is the rear corner (115, 730, 16300) from the design. Keep the upper nose closed back to this corner. **Muzzle side:** B–C–F, C–D–G, C–G–F, D–E–G, E–I–G. Flat triangles, each fold a clean line.
- **Side:** one flat plane F–G–I–J–K–L, y = 800 − .46 (|x| − 200). It is the largest dark field and stays bare: the cheek hangs before it.
- **Return:** Two convex sections joined at M. K–L to M flat, then M–N straight back. Keep the second section level at the drawn 16319. It wraps the hinge and the catch.
- **Underside:** chin plate from E and I back to y 660, 12 thick; from I to K a ledge 50 deep, 10 thick. The player hangs below: finish it like an outer face.

## Shape

- **The two long edges of the front strip,** A–B–C–D–E on both sides, are the face's hardest lines: one flat facet with a 4.5 offset on each adjoining face, mitred at B, C, D. The cross folds at B, C, D and the fold at M use the same offset. K–L stays almost coplanar. Break F–G too. Expose steel on the front strip and upper bevels with the shared wear finish.
- **Inner fold.** Rear H and T sit 29 inward along X and 5 forward. Lower H by 1 from the drawing to clear the upper ledge. Continue the rear plane to |x| 174 at F and G, extend the upper slope and bring this edge 6 forward, blending out by |x| 265 at top and 280 at bottom. Set the chin plate front 5 behind E–I and the front of the return 1.5 behind the drawing.
- **Free edges:** Use the same 4.5 offset around the foot and the top under the eyes. Break the rear edges of the return and lower ledges by 2. Preserve the fork seats at y = 892 − .46 |x| − 13.2.
- **Three slots,** x −95 to −57, −19 to 19 and 57 to 95, z 15786 to 16155, right through, as wide and high as drawn. In front each has a bevel of 5 all round and corners cut off by 4 to keep at least half the slot wall. Behind each a collar 10 thick reaches 42 deep along Y from the outside at |x| ≤ 105 and z 15776 to 16165, so the slots look like cut in a thick block; neighbours share the wall between them. Their inner walls are `K.Rubber`, by `r.paint`: three black bars.
- **Eight fork screws** at (±610, z 16129, 16103, 15983, 15957) and six plain holes for the cheeks: as drawn, 20 of flat round each, no bevel.
- **Plain:** all its fields, front, sides, returns and underside. No panels, ribs, grooves or small screws. `r.plain(311, 'dark calm planes', '+Y -Y +X -X -Z')`.

## Cheek, fork, standoff, pin

- **313, the cheek plate:** five corners (|x|, z): (375, 16174) (718, 16285) (750, 15956) (505, 15752) (342, 15919), its face parallel to the mask's side, 56 before it, these corners on the face; its sides run straight back along Y, not square to the face. A thick pale slab: one bevel of 12 round the whole front edge, five clean mitres, no rounding. Rear edge broken by 2. Behind it is a tray, 8 thick in front, as drawn, with three sleeves for the screws; a small foot 6 wide at 45 degrees where a sleeve meets the plate. Three real screws in stepped holes. **Screws.** Use the three positions from `face.CB` at the mask plane, in mm (389, 16144), (640, 16225), (484, 15804). Follow the normal 56 to the cheek face. The upper outer screw sits inboard to leave its nut on the flat behind the mask. Keep the low M8 heads inside raised dark rims, 28 across and 4 high. Two matching fixed socket heads sit 40 inside the other two corners. Replace small rings with shallow dimples at quarter intervals. Widen the inside bevel from inset 10 at depth 40 to inset 39 at 48 to support the span between sleeves.
- **312, the fork:** plate, two arms, two barrels, cast in one: barrels round with 24 sides, their mouths bevelled by 3; break the outer edges by 3. No added web. Cut pockets 4 deep, 8 from the edges, except on the lower inboard face. Keep the underside at 15945 and the contact face clear for HD-548. Its nose rides underneath, then rises to 15957 and catches the arm at 93.5°. The horn resets as the mask shuts. **Between the arms, z 15997 to 16089, nothing grows:** the frame's lug and catch lie there.
- **314:** `r.as_drawn(314, 'a plain sleeve')`, both mouths broken by 1.5.
- **315:** `r.as_drawn(315, 'a turned pin')`: flange edge broken by 1.5, the pin's end by 2. It turns in its bore: nothing grows.

## Rules of this run

- **The mask swings** on the pin's line at (770, 470), 95 degrees, past the lower guards' front edges and over the shut faceplate: nothing grows outwards, and inside only the slots' collars. The collars stop at |x| 105. Check the inner nose fold with the inside lead before integration. `r.finish(grow={'HD-311': .032})`.
- **Pictures:** from the front beside the sheet; a quarter from below, as the player hangs; the inside. Look at every corner of the net: a triangle that doesn't belong, a step or a kink means it isn't done.
- **Order:** the outside of 311 alone, look; its slots and edges; 313, look; 312, 314, 315. **Export at most 1200 KB.** Pass: the runner's PASS and `python3 models/head/src/accept.py head_mask 1200`.
