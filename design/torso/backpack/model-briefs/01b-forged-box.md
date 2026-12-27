# Run 1b: the forged box of the thrust frame (from group 01)

**Plain test shapes of all three parts passed, through the export too** (2026-12-26). Take the numbers, not the plain look: `work/boosters_thrust_forged/rough.jpg`.

Read [the chest's shared page](../../chest/model-briefs/README.md), then [runs.md](runs.md); with them this brief is complete. RUN is `boosters_thrust_forged`. Booster axes, engine upright.

Three parts, eight pieces on the robot: the box that takes a rocket engine's push into its two axles. **They set the look for every frame on this robot, so spend your care here.** An earlier version read as sheet metal beside a person: its ribs were 7 proud. The user then chose the heavier one, and its depth is now drawn: an edge frame 30 to 32 deep, ribs 26 to 30, a post at each bend, a ring 34 deep round the axle. The starting sheet shows it as plain blocks.
**What was chosen,** view once, the right half: `models/boosters/output/boosters_thrust_ab.jpg` (a mock-up: take its weight, make better shapes). The eleven parts beside it are done: `models/boosters/output/boosters_thrust_frame.png`.

| BP- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 202 | Side plate | 4 | Frame | 505 × 500 × 169 | 5800 | Forged titanium, the most loaded piece. A horseshoe ring round the axle: turn its face, a step or groove 5 to 6 deep between two lips, its outer flank drafted. Five ribs fan out from it and die into the lower rail and the posts, each foot swelling as it lands. The two bosses with the dowels' holes grow out of the posts. Inside, fields 5 to 7 deep beside the block for the lock plate, ribs left standing behind the outer ones |
| 208 | Fore beam | 2 | Frame | 1271 × 505 × 172 | 4600 | Forged aluminium. Two bays, each a deep frame with two uprights and an A of two slanting ribs, whose feet stand in the lower corners and whose tips carry the upper rail. The channel in the middle, open for the fuel pipe, is a clean half-round trough between two posts. Beyond each bend a smaller framed bay with a gusset in two corners, and a leaning knee up to the flange |
| 209 | Aft beam | 2 | Frame | 1285 × 505 × 292 | 5600 | Its twin at the back, and the same hand. Its rails run right through above and below the rear socket. Round the socket's opening inside, a machined ring 20 wide and 5 proud, tied by ribs to feet and lower edge. The slanting ends are longer: inside each one field 3 deep or one rib from corner to corner, since a bare flat fails there |

## What makes it forged

- **Feet.** Each rib's foot is drawn as a 45° strip 8 high. Make it a true fillet of two or three facets, 10 to 12 radius, that runs round the rib's end and into its neighbour's. Where three ribs meet, the metal heaps up: a rounded knot, no sharp crossing.
- **Tops.** Every rib and rail has a flat land with both edges broken 2 to 3. Slanting ribs are 28 high, uprights 26, the frame 32: keep those steps, so that one runs into the flank of the other.
- **The frame's outer corners** and the posts are broad and round: 8 to 10 radius in two facets, not a crisp box.
- **Rails** may have a shallow trough down the middle, 12 to 16 wide and 5 deep, ending in a round 25 before each corner. Choose it for the rails or for the posts, not for every edge.
- **Walls:** 12 thick in the beams: fields 3 deep on one face, never on both at one place; 20 thick in the side plate: 7 on one face. Nothing pierced: air runs behind these walls.
- **Inside faces** are seen too, before the box closes: the ribs drawn there swell into the feet of the flange and the lower edge.

## Numbers that passed, booster millimetres

Everything is the same at X and -X. Cuts start 1 to 4 outside the face.

- **208,** wall Y 348 to 360. Inside (+Y is outside) fields 3 deep, floor Y 351, Z -298 to 95, X 66..158, 194..273, 309..400: between them stand the drawn uprights at X 170..182 and 285..297. The rails' tops lie at Y 392: a trough 12 wide and 5 deep, X 90..455, at Z -318 and Z 76.
- **209,** wall Y -480 to -468. Inside fields 3 deep, floor Y -471, Z -298 to 95, X 194..273 and 309..400. The rails' tops at Y -512: the same trough, X 90..455, Z -318 and 76. **Slanting end,** inside face from (460, -462) to (598, -250.5), 10 thick at the first corner and over 20 at the second: a field from 40 to 205 along it, 3 deep at the start and 8 at the end, Z -290 to 80.
- **202,** wall X 620 to 640, tops at X 670. In the ring's face a groove turned 6 deep, radius 172 to 188, on the lower half and a little above (112° each side of straight down). Troughs 6 deep: posts Y 225..237, Z -300..-150 and -90..80, the dowels' bosses between them left whole; lower rail Z -326..-312, Y -195..195. Inside, floor X 626, 6 deep: Y 42..204, Z -292..-206.
- **Triangles** used: 208 2,264, 209 2,780, 202 4,262. What is left, about 1,300 to 2,300 each, is for the feet, knots and round corners above.
- **Where this run could stay dull:** the inside of all three, the channel's back on 208, the bare middle of 209 round the socket, the side plate's underside. Look at each.

## In this run

- **Relieve:** 202, 208, 209.
- **Paint `K.Steel`:** on 202 the cone's seat, the ring's turned face and the strip under the flange; on 208 and 209 the feet under the flange and the lower edge where the base plate lies. Nothing else.
- **No `r.as_drawn`, no `r.plain`.**
- **Nothing grows upward.** Above 100 the clamp band's keepers, and its shoes standing open, have what is left of the room. Nor sideways past the ribs' tops: the armour and the arms' cups pass there. The check knows some of it; keep to it everywhere.
- Every beam's end slides down a T-slot in the side plate: the slot, the T and the strip beside them stay crisp.
- **Order:** 208 first and look at it: from 3 m, is it a forging or sheet with strips on it? Then 209 with the same helpers, then 202.

## Done

`r.finish()` prints PASS for all 3, in at most 2 rounds. Report as the shared page says.
