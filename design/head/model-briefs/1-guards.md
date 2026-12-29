# Head run 1: the guards

Read [README](README.md) first. RUN is `head_guards`. Three guards a side, stepped like roof tiles: thick, pale, calm slabs with one bright bevel along the foot. Beside the face they are the most seen armour of the head, and the player hangs below them. 4 numbers, 16 pieces.

| HD- | Part | Copies | Finish | Triangles |
| --- | --- | --- | --- | --- |
| 102 | Middle guard | -R, -L | Ivory | 8000 |
| 103 | Lower guard | -R, -L | Ivory | 9000 |
| 101 | Upper guard | -R, -L | Ivory | 9000 |
| 121 | Quarter-turn stud | 10 | Frame | 500 |

**Corners of the outside,** (x, y) in mm from the rear seam round to the front edge; straight between them and between the two heights. The plate is 8 thick, measured level:

| | Z | 0 seam | 1 | 2 | 3 | 4 front edge |
| --- | --- | --- | --- | --- | --- | --- |
| 101 foot | 16500 | (3, −1110) | (600, −1110) | (1060, −581) | (1060, 455) | (851, 490) |
| 101 top | 16930 | (3, −1055) | (559, −1055) | (999, −549) | (999, 452.2) | (851, 477) |
| 102 foot | 16100 | (3, −1125) | (624, −1125) | (1104, −573) | (1104, 395) | (825, 430) |
| 102 top | 16580 | (3, −1030) | (535, −1030) | (975, −524) | (975, 386.2) | (825, 405) |
| 103 foot | 15700 | (3, −1200) | (660, −1200) | (1200, −579) | (1200, 355) | (810, 390) |
| 103 top | 16180 | (3, −1052) | (586, −1052) | (1036, −534.5) | (1036, 339.7) | (810, 360) |

Four flat faces: rear 0–1, rear corner 1–2, side 2–3, front return 3–4. **The inside stays as drawn:** the hoop lies on it, and behind the return it is not flat but folded, so the plate is thicker there towards corner 3.

**How to build it.** Start from the drawn solid without its holes, `r.body(o)`; it has these faces, the rims and the inside already. Its outside is convex, so every bevel and fold outside is one plane cut: a slab from `r.solid('chunk', ...)`, larger than the guard, taken off with `r.cut`. For a break along an inside edge use one closed tool with a three-cornered profile that runs through all five places and is mitred at the corners; separate wedges leave slivers there.

## Shape, all three

One function, three sets of numbers.

- **Foot:** a bevel along the whole lower outer edge: from 14 in on the underside (18 on 103) outwards and up at 45 degrees. The player looks straight up at this line: even, straight, unbroken. The rim behind it is drawn, 20, 24 and 34 deep from the outside and 30 high; break both its inner edges by 4.
- **Free front edge:** the end the face looks at. The upright rim is drawn: 12 thick, as deep as the foot's, up to 10 under the hoop. Outside one bevel over the full height, meeting the foot's bevel in a mitre: 10 on 102 and 103, 6 on 101. From the front the guard is a solid slab. The rim's inner edges broken by 2.
- **Rear seam:** the same rim, drawn. Its outer edge broken by 3 only, so that right and left close in an even dark line 6 wide. The inner edges broken by 2, over the full height, above the rim too.
- **Folds** at corners 1, 2 and 3: one facet 8 wide from foot to top, meeting the foot's bevel.
- **Upper edge** of 102 and 103: broken by 4 outside and by 1.5 inside; it hides under the guard above. 101's top is drawn folded back over the bowl. That fold: one facet 8 wide. Its free inner edge broken by 2 above and below. Its rear corner field is twisted: two triangles, parted from outer corner 1 to inner corner 2, as drawn.
- **Everything else stays plain:** no ribs, no pressed panels, no grooves, no extra steps, outside or inside.

**101's side has the one ornament,** as in the picture: a dark line round six flanged bolts, in the plain plate. No raised frame; `whole-quarter.jpg` and `form-compare.jpg` still show one. The line is a groove 20 wide and 3.5 deep, its floor `K.Frame` by `r.paint`, both its edges sloped at 45 degrees. Outside 640 along Y by 290 along Z, middle at y −8, z 16764, corners rounded with radius 35 in three facets, the inner line parallel. The field inside lies level with the plate and is bare but for the bolts.

**Rows of small screws,** `r.row` after `r.holes`, on the outside, in metres. Nowhere else:

| | From | To |
| --- | --- | --- |
| 101 | (.055, −1.106, 16.535) | (.547, −1.106, 16.535) |
| | (.629, −1.068, 16.535) | (1.022, −.616, 16.535) |
| | (1.055, −.528, 16.535) | (1.055, .404, 16.535) |
| | (.605, −1.013, 16.905) | (.965, −.599, 16.905) |
| | (1.003, −.500, 16.905) | (1.003, .405, 16.905) |
| | (1.036, .405, 16.665) | (1.020, .405, 16.785) |
| 102 | (.055, −1.118, 16.135) | (.568, −1.118, 16.135) |
| | (.650, −1.080, 16.135) | (1.062, −.607, 16.135) |
| | (1.095, −.519, 16.135) | (1.095, .343, 16.135) |
| | (1.045, .398, 16.135) | (.875, .422, 16.135) |
| | (.860, .418, 16.235) | (.859, .406, 16.440) |
| | (1.064, .345, 16.250) | (1.018, .340, 16.420) |
| 103 | (.055, −1.187, 15.742) | (.604, −1.187, 15.742) |
| | (.686, −1.149, 15.742) | (1.153, −.613, 15.742) |
| | (1.186, −.525, 15.742) | (1.186, .302, 15.742) |
| | (1.136, .357, 15.742) | (.860, .383, 15.742) |
| | (.845, .378, 15.842) | (.845, .364, 16.040) |
| | (1.150, .305, 15.850) | (1.092, .295, 16.020) |

**121, the stud:** a low round head with a slot 3 wide across it, its edge bevelled by 1, a plain shank with a small cross lug inside the drawn shank's width. `r.as_drawn(121, 'a turned stud')`.

## Rules of this run

- The hoops lie on the inside at Z 16660 to 16875, 16515 to 16575 and 16115 to 16175: the inside there stays exactly as drawn.
- Nothing grows, outside or inside: `r.finish()` without `grow`.
- `r.plain(number, 'calm outer faces', '+X -X +Y -Y +Z -Z')` for 101, 102 and 103. Keep 20 of plain face round each drawn hole.
- **Pictures:** the three together from the front quarter beside `sheet-a.jpg`; from below, as the player hangs; the front edges close. First question: calm thick slabs, one bright line at each foot?
- **Order:** 102, look; 103, 101, 121. **Export at most 1500 KB.** Pass: the runner's PASS and `python3 models/head/src/accept.py head_guards 1500`.
