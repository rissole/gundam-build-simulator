# The armour's holes for the frame's screws: 30 in hoops and bowl rings, 12 in the roof, 4 in its lids

HM10 supersedes the upper ring and roof coordinates. HD8 must reconnect their supports.

**Fixed on 29 December 2026: the outer armour is modelled with them.** If a seat can't be built behind one, change the seat. In the armour's files as `guards.SEATS` and `bowl.SEATS` (right side: place of the head's top, way out); `ASKS` in [top.py](top.py) has to agree. For the revised HD-212 sections see [ring screws](../model-briefs/rings-screws.md). The models keep 30 mm plain on both sides of every place.

15 holes a side, all alike. Right side, robot axes, metres; the left half gets the mirror image. No tabs, no flats, no other change of shape.

- **Screw:** L-10030 (M10 x 30, low head), from outside, before guards and plates go on. Right through; the thread is in the frame's seat behind it, not in the hoop or ring.
- **Hole:** clearance 11.2 mm right through along the way out. Counterbore 18 mm wide, 5.5 deep from the place; the place is where the head's top lies, about 1.5 mm under the outer face. In code: `shell.hole(place, way, 10)`.
- The way out is the same everywhere on hoops and lower ring: straight out from the side, 13.5 degrees up. So it is up to 6 degrees off square to the metal; at least 6 mm stay under the head. On the upper ring it is 62 degrees up.

| Part | Seat | Place | Way out |
| --- | --- | --- | --- |
| HD-113 | front | (+1.0383, +0.2700, +16.1453) | (+0.9724, -0.0000, +0.2334) |
| HD-113 | corner | (+0.9082, -0.6837, +16.1453) | (+0.7338, -0.6380, +0.2334) |
| HD-113 | rear | (+0.4600, -1.0531, +16.1453) | (+0.0000, -0.9724, +0.2334) |
| HD-112 | front | (+0.9748, +0.2700, +16.5453) | (+0.9724, -0.0000, +0.2334) |
| HD-112 | corner | (+0.8670, -0.6479, +16.5453) | (+0.7338, -0.6380, +0.2334) |
| HD-112 | rear | (+0.4600, -1.0273, +16.5454) | (+0.0000, -0.9724, +0.2334) |
| HD-111 | front | (+1.0235, +0.2700, +16.6904) | (+0.9724, -0.0000, +0.2334) |
| HD-111 | corner | (+0.9142, -0.6889, +16.6904) | (+0.7338, -0.6380, +0.2334) |
| HD-111 | rear | (+0.4600, -1.0761, +16.6904) | (+0.0000, -0.9724, +0.2334) |
| HD-211 | side | (+0.7750, +0.3550, +17.0408) | (+0.9724, -0.0000, +0.2334) |
| HD-211 | rear | (+0.5939, -0.6825, +17.0408) | (+0.6505, -0.7228, +0.2334) |
| HD-211 | front | (+0.3000, +0.7013, +17.0407) | (+0.0000, +0.9724, +0.2334) |
| HD-212 | side | (0.3969, 0.08, 17.5083) | (0.4695, -0.0, 0.8829) |
| HD-212 | rear | (0.065, -0.5433, 17.5142) | (0.0, -0.4695, 0.8829) |
| HD-212 | front | (0.15, 0.3016, 17.5089) | (0.0, 0.4695, 0.8829) |

Before the HM10 lift, checked: against their own screws (nearest 46 mm, HD-111 front), the posts of the brief, all guards and bowl plates, and each hoop sliding in from the side. Every hoop and lower ring lies on a ledge 50 wide at these places: keep rims and lips 30 mm off each side of a place.

## Roof plate and lids

Fixed on the same day, in the armour's file as `bowl.ROOFS` and `bowl.LIDS`. All straight down from above, way out (0, 0, 1); the place is the head's top, level with the outside at Z 17.550.

- **Roof plate HD-206: 12 screws L-08020** (M8 x 20, low head) into the ledge HD-592 on the frame's top. They stand 30 inside the edge of the top, like the row of rivets in the picture. Hole: clearance 9.2 right through, counterbore 15 wide, 4.4 deep; 5.1 stay under the head. In code `shell.hole(place, (0, 0, 1), 8)`. Right side, the left gets the mirror image: (0.1000, 0.2204), (0.2501, 0.1733), (0.3090, 0.0400), (0.3090, -0.2000), (0.2369, -0.4328), (0.1500, -0.4977).
- **Lids HD-207: 2 studs HD-208 each,** flat slotted head 17 wide, shut by a quarter turn. Hole: clearance 11.2, counterbore 18 wide, 5.5 deep, `shell.hole(place, (0, 0, 1), 10)`. Places (+-0.075, +0.020) and (+-0.075, -0.420), so 75 to both sides of each lid's middle.
- **Keep free under the roof plate:** the ledge, Z 17.528 to 17.540, 18 to 44 inside the edge of the top; the lifting blocks, |X| 0.095, Y+0.020 and -0.420 +-0.045. The plate's two cross ribs (Y-0.130 and -0.270, |X| up to 0.27) need checking against the new ledge.
