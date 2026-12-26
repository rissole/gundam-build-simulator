# Run 2b: seven joints of the skeleton, shaped again

**State:** this run is made. On the final data every part of it passes with the same shapes; 361 has a new design and is in [run 20](20-neck-box.md).

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_skeleton_neck`. Size: about 30 steps.

Run 2 made fifteen parts and all pass, but seven came out as boxes with holes and thin lines scratched in: the player lifts each one alone by crane or in two hands, turns it over, and stands beside it. The rules were part of the reason: every face another part touches had to stay whole. Now those seats may be sunk in the middle (`r.relieve`), and the check refuses bare flats.
**Look once:** `models/chest/output/chest_skeleton_neck.jpg`: 204 (row 1, second) is the look wanted from all: a deep web between ribs that follow the load. Then the new starting sheet.

**Edit the script that is there,** `models/chest/src/chest_skeleton_neck.py`: rewrite the functions of these seven, and put `r.relieve(201, 204, 205, 207, 211, 214, 222, 224, 226, 243, 252, 361)` before the first shape. Leave the other eight as they are, but for 243 below; if the check now names a bare flat on one of them, add one feature there or `r.plain` with the reason (224 and 361 may have one).

| CH- | Part | Copies | Triangles | Was | Shape it as |
| --- | --- | --- | --- | --- | --- |
| 207 | Rib head | 2 | 1020 | A cube with a step and a scratched arc | Collar and plug. The plug, all of it hidden later, is an I both ways: 14 deep between 20 wide lands, a boss left round each cross hole. The collar stands out as a band with its corners cut 10; a round turned recess, 6 deep, round the socket in the free top |
| 211 | Spine foot | 1 | 2020 | A box with three framed windows | Cast base of the column. Both big side faces: a pocket 14 deep with a rib from the upper block's seat down to each lower corner, bosses round the pin holes. Lower block wider than the upper one: the web of CH-212 fills the step at the sides, so break its edges and leave it. Window rims raised 4 and 14 wide |
| 214 | Column head | 1 | 1110 | A slab with two tongues | The same family upside down: long faces with two pockets 14 deep and an upright rib under each tongue, end faces with one; corners of the underside cut back 20 at 45° where they are free. Tongues with a groove 6 deep down each broad side and a 5 lead-in |
| 222 | Shoulder block | 2 | 1930 | Two bare slabs with a rectangular step | The most loaded block of the robot, still solid: forged, with a waist. Free side: a raised panel round the four bolts with a 10 chamfer, a big saddle 25 deep between it and the far edge, all outer edges there cut back 20 at 45°. The long bare back (0.37 m): three deep bays, 20, between two ribs that run on from the bolt rows. Top and bottom: one bay each |
| 226 | Rib cap | 2 | 1110 | A stack of plain blocks | Cast cap: flange 12 to 16 thick with two gussets to the box, box with walls and a hollow underside at least 25 deep, its ends cut back towards the flange, a boss round each hole |
| 252 | Rail riser | 2 | 1050 | A block on a block | Pillar with a head and a tongue: a waist 12 deep on three sides of the free part of the pillar, not where the second M16's counterbore lies 7 behind the front, the head's underside sloping into it, a pocket 10 deep in the tongue's two broad sides |
| 205 | Rear rib fork | 2 | 2350 | A tall bare arm on a box | Forged fork: the long arm an I in section over its whole length, 10 deep on both broad sides with a boss at each hole, tapering to its tip; the sleeve's walls pocketed 12 deep between thick rims at top and bottom; the short arm like the long one |

243, lifting bracket: its boss and taper are right. Add a pocket 12 deep in each cheek between boss and collar, and a waist to its flat back.

## In this run

- **One foundry** with 201 and 204: same wall, pocket depth 12 to 14, chamfer 5, corner radius 14 to 18.
- **Paint `K.Steel`** as run 2 did, whole faces only.
- **Order:** 211 and 214 as a pair; 222; 205; 207; 226; 252; 243.

## Done

`r.finish()` prints PASS for all 15, in at most 2 rounds after the first full sheet. Report as the shared page says.
