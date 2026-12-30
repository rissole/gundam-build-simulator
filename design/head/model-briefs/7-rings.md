# Head run 7: the hoops and bowl rings

Read [README](README.md) first. RUN is `head_rings`. The bent bars that guards and bowl lie on: dark, plain, exact. The player hangs them one by one, then the armour covers them; from below the two lower hoops show between the guards. 5 numbers, 10 pieces. No big show: clean bars with crisp edges.

| HD- | Part | Copies | Finish | Triangles |
| --- | --- | --- | --- | --- |
| 111 | Upper guard hoop | -R, -L | Frame | 1600 |
| 112 | Middle guard hoop | -R, -L | Frame | 1600 |
| 113 | Lower guard hoop | -R, -L | Frame | 1600 |
| 211 | Lower bowl ring | -R, -L | Frame | 2400 |
| 212 | Upper bowl ring | -R, -L | Frame | 1800 |

**Corners of the outer face,** (x, y) in mm, from the rear middle round to the front; straight between them and between the two heights:

| | Z | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 111 foot | 16660 | (0, −1081.5) | (581.1, −1081.5) | (1029.3, −566.1) | (1029.3, 443.5) | (849.5, 477.3) | |
| 111 top | 16875 | (0, −1054.0) | (560.6, −1054.0) | (998.8, −550.1) | (998.8, 437.3) | (849.2, 470.9) | |
| 112 foot | 16515 | (0, −1034.9) | (543.4, −1034.9) | (984.5, −527.6) | (984.5, 366.9) | (823.4, 400.6) | |
| 112 top | 16575 | (0, −1023.0) | (532.3, −1023.0) | (968.3, −521.5) | (968.3, 363.9) | (823.2, 397.5) | |
| 113 foot | 16115 | (0, −1064.0) | (592.4, −1064.0) | (1050.2, −537.5) | (1050.2, 322.1) | (808.9, 356.1) | |
| 113 top | 16175 | (0, −1045.5) | (583.1, −1045.5) | (1029.7, −532.0) | (1029.7, 318.4) | (808.8, 352.4) | |
| 211 foot | 17010 | (0, −882.2) | (385.5, −882.2) | (783.5, −524.0) | (783.5, 453.8) | (459.1, 713.3) | (0, 713.3) |
| 211 top | 17070 | (0, −857.7) | (391.0, −857.7) | (770.1, −516.5) | (770.1, 440.9) | (455.1, 692.8) | (0, 692.8) |
| 212 foot | 17495 | (0.0, -569.3) | (241.9, -569.3) | (428.4, -401.5) | (428.4, 202.0) | (265.5, 332.3) | (0.0, 332.3) |
| 212 top | 17525 | (0.0, -532.4) | (200.7, -532.4) | (365.5, -384.1) | (365.5, 161.7) | (225.7, 273.4) | (0.0, 273.4) |

The inner face runs level behind it, square to each side's line in plan: 14 behind on 111 to 113, 16 on 211, 30 on 212. The hoops begin 20 beside X 0 and end 15 short of corner 4, along the bar. 211 and 212 meet their mirror image at X 0, in front and behind.

## Shape

One function for all five: corners, thickness, ends, bays.

- **One solid bar,** mitred at every corner: at a fold you see one line, never a step or a gap. Outer face, top and foot stay the drawing's planes: guards, plates and the frame's ledges lie there. Each side is one flat plane, except 3 to 4 on the hoops: its four corners are not in one plane, so its outer face has one straight fold from the foot at 3 to the top at 4, starting at the foot of the facet there; the inner face folds the other way, from the top at 3 to the foot at 4. The other diagonal is refused.
- **Edges.** All long edges, inside and outside, lose one flat facet, 3 off each of the two faces, meeting in mitres at the folds. On 111 the outer upright fold at corner 3 also gets one facet, 4 off each face, over the full height: it is long enough for the check to ask for it. All other folds stay one line.
- **Ends of 111, 112, 113:** both free ends lose their two corners, top and foot, by 12 at 45 degrees, seen square to the bar. Break all edges round the end's face by 2, the upright ones and those of the two cuts of 12 too: on 111, 215 high, the check refuses them square. The ends of 211 and 212 at X 0 are joints: flat and full, their edges broken by 1.
- **Shallow bays on the inner face,** 4 deep, their long sides 10 from the bar's edges, their walls sloped in over 3. Between the given distances in mm along the outer foot line, from the first corner of that side (corner 0 is at X 0, not at the bar's end):

| | 0 to 1 | 1 to 2 | 2 to 3 | 3 to 4 | 4 to 5 |
| --- | --- | --- | --- | --- | --- |
| 111 | 60–230, 292–425 | 35–310, 372–480 | 35–293, 362–527, 592–760 | none | |
| 112 | 50–213, 275–425 | 35–304, 366–470 | 35–194, 256–644 | none | |
| 113 | 50–235, 297–425 | 35–317, 528–663 | 35–185, 247–617 | none | |
| 211 | 129–264 | none | 35–163, 225–751 | 131–279 | 193–336 |

  212 leans and is only 30 high: no bays. Give it `r.as_drawn(212, 'a bent bar with broken edges')`, or the check calls it a block-out.
- **Holes** last, `r.holes(o)`: the armour's threads and three stepped holes a side for the frame's screws. The hole of radius 62 in the facts, the crest stud's, misses 211 and 212: cut nothing for it. **For 30 on both sides of each of those three there is no bay and nothing added, inside or outside; the edge facets of 3 run through:** the frame's ledges lie there, and the check doesn't know them. The bays above keep to it.

## Rules of this run

- Nothing grows, nothing on the outer face: no `grow`, no rows of small screws, no `r.row`.
- `r.plain(number, 'its outer face carries the armour', '+X -X +Y -Y +Z -Z')` for the other four.
- Tried: all five pass the check in exactly this shape, at 900 to 1100 triangles, 212 at 650. Split every quad that isn't flat into triangles before `r.holes`, or it reports folded faces.
- The pictures of the head don't show these parts. View only `sheet-a.jpg` for the finish; of your own pictures two are enough, one from inside.
- **Order:** 112 alone, look; then the other four; one full round. **Export at most 900 KB.** Pass: the runner's PASS and `python3 models/head/src/accept.py head_rings 900`.
