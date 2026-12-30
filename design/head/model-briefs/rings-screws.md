# Screw places in the hoops and bowl rings (HD-212 revised for HM10, from ASKS in design/head/parts/top.py; drawn since as `SEATS` in guards.py and bowl.py)

15 holes a side, all alike. Right side, robot axes, metres; the left half gets the mirror image. No tabs, no flats, no other change of shape.

- **Screw:** L-10030 (M10 x 30, low head), from outside, before guards and plates go on. Right through; the thread is in the frame's seat behind it, not in the hoop or ring.
- **Hole:** clearance 11.2 mm right through along the way out. Counterbore 18 mm wide, 5.5 deep from the place; the place is where the head's top lies, about 1.5 mm under the outer face. In code: `shell.hole(place, way, 10)`.
- The way out is the same everywhere on hoops and lower ring: straight out from the side, 13.5 degrees up. So it is up to 6 degrees off square to the metal, and the metal under a head is thinner at one edge than at its middle: the last column has both, measured on the drawn holes. The earlier acceptance of 5.99 on HD-212 predates the raised ring. HM10 estimates below project the rounded screw coordinates onto the inner plane at centre and at the 9 mm counterbore radius. Confirm the thinner side seat with the new support. On the upper ring it is 62 degrees up.

| Part | Seat | Place | Way out | Metal under the head, middle / thinnest edge, mm |
| --- | --- | --- | --- | --- |
| HD-113 | front | (+1.0383, +0.2700, +16.1453) | (+0.9724, -0.0000, +0.2334) | 6.33 / 5.58 |
| HD-113 | corner | (+0.9082, -0.6837, +16.1453) | (+0.7338, -0.6380, +0.2334) | 6.35 / 5.77 |
| HD-113 | rear | (+0.4600, -1.0531, +16.1453) | (+0.0000, -0.9724, +0.2334) | 6.37 / 5.87 |
| HD-112 | front | (+0.9748, +0.2700, +16.5453) | (+0.9724, -0.0000, +0.2334) | 6.55 / 6.34 |
| HD-112 | corner | (+0.8670, -0.6479, +16.5453) | (+0.7338, -0.6380, +0.2334) | 6.52 / 6.29 |
| HD-112 | rear | (+0.4600, -1.0273, +16.5454) | (+0.0000, -0.9724, +0.2334) | 6.73 / 6.40 |
| HD-111 | front | (+1.0235, +0.2700, +16.6904) | (+0.9724, -0.0000, +0.2334) | 6.94 / 6.18 |
| HD-111 | corner | (+0.9142, -0.6889, +16.6904) | (+0.7338, -0.6380, +0.2334) | 6.85 / 6.20 |
| HD-111 | rear | (+0.4600, -1.0761, +16.6904) | (+0.0000, -0.9724, +0.2334) | 6.93 / 6.06 |
| HD-211 | side | (+0.7750, +0.3550, +17.0408) | (+0.9724, -0.0000, +0.2334) | 8.57 / 8.45 |
| HD-211 | rear | (+0.5939, -0.6825, +17.0408) | (+0.6505, -0.7228, +0.2334) | 8.56 / 8.55 |
| HD-211 | front | (+0.3000, +0.7013, +17.0407) | (+0.0000, +0.9724, +0.2334) | 8.24 / 7.49 |
| HD-212 | side | (+0.3969, +0.0800, +17.5083) | (+0.4695, 0, +0.8829) | 5.89 / 5.50 |
| HD-212 | rear | (+0.0650, -0.5433, +17.5142) | (0, -0.4695, +0.8829) | 12.27 / 10.49 |
| HD-212 | front | (+0.1500, +0.3016, +17.5089) | (0, +0.4695, +0.8829) | 6.56 / 6.40 |

Before HM10, checked: against their own screws (nearest 46 mm, HD-111 front), the posts of the brief, all guards and bowl plates, and each hoop sliding in from the side. Every hoop and lower ring lies on a ledge 50 wide at these places: keep rims and lips 30 mm off each side of a place.
