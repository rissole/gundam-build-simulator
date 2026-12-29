# Top: the head's skull and every armour seat

[top.py](top.py), [top.csv](top.csv). Pictures: [apart](top-apart.jpg), [together](top-together.jpg). 212 pieces, 23 own numbers (HD-570..592), 13 pages, about 30 minutes of handling, about 367 kg. Nothing ready-made.

**How it works.** Two holed **beams**, each two plates with a **lifting block** between them, carry the head from two eyes. Their ends sit in four bent **ribs**, like the ribs under a samurai helmet; the ribs stand on two **side beams**, and the side beams tie the four posts together. A **crest beam** in front takes the crest's M48 stud. The armour lies on one kind of **seat**: a ledge below, a round nose against the inside, one screw from outside. The nose is round because no two hoops lean alike. The seat's square shank slides in a socket until it touches, then one screw pinches it.

## Pages

Glow to fetch is the first piece named; the green pose is that piece at the place named, seated.

| Page | Where | Control | What goes on, and its joint | Held until then by | Glows as the place | What you see |
| --- | --- | --- | --- | --- | --- | --- |
| 1 Hoop arms, right | Bench | Slide, then pinch | Nine seats into the sockets of four arms, one pinch screw each | The square socket | Next empty socket | Small ledges, all looking out |
| 2 Right arms | Stand | Hang, then torque | Front arms by their round lips, rear arms round the corner, two M10 per arm | Lip or corner, then first screw | Two front holes and rear corners | Plates flush, eight screws seated |
| 3 Hoop arms, left | Bench | Slide, then pinch | The same arms turned over | The square socket | Next empty socket | The same again, faster |
| 4 Left arms | Stand | Hang, then torque | Front arms by their round lips, rear arms round the corner, two M10 per arm | Lip or corner, then first screw | Two front holes and rear corners | Plates flush, eight screws seated |
| 5 Two lifting beams | Bench | Bolts, then quarter turn | Cheek, lifting block, cheek; two M16 with nuts; two bronze seats pressed in for the lid's studs, then try and return one HD-208 | The block's shoulders lie on the cheeks | Slot between the cheeks | Click after a quarter turn |
| 6 Arches | Bench | Mallet | Four ribs, tongue between the cheeks, two taper pins each; four brackets for the roof seats on the cheeks | The tongue in its slot | Open beam ends | Two arches: the inside of a helmet |
| 7 Crest beam | Bench | Drive pins | Arms into crest block, spring pin each | Spigot | Block bores | Pins flush |
| 8 Side beams | Bench | Push in, then driver | Rear tie; then a side beam from each side, two M10 to every cross member, two M12 down through each rib's foot | Spigot in its bore; the bench | Ends of the tie and crest beam, then the ribs' feet | A square frame closes under the arches |
| 9 Front ribs and roof seats | Bench | Spanner | Two front ribs from crest arm to beam, four screws each; six round seats, stem through the shelf, nut below | The shelf | Pads on the crest arms, then the slots | Two ribs over the forehead, six noses on top |
| 10 Roof ledge | Bench | Hang, then driver | HD-592 and its screws | Beam cheeks | Outer cheek holes | Ledges level under the roof |
| 11 Set the top down | Stand, mobile platform | Pins, hoist, torque | The top as one thing; two locating pins, front right and rear left, eight M12 | The hoist, then the pins | Four post caps | The head has its skull |
| 12 Ring posts | Stand, mobile platform | Wind in by hand | A lock nut over each thread, a post wound down through it, seat, pinch screw | The thread | Threads in side beams, ears and tie | You turn each until it looks out |
| 13 Brow arms | Stand | Hang, then driver | Three arms a side, two M10 each | First screw | Front of the posts, ear of the crest arm | Six short arms reach forward |

## Order of the armour

Hoops and rings before any plate; the bowl before the upper guard, whose folded lip (|X| 0.817, Z16.96) would stop the bowl's wider foot (|X| 0.835) coming down. The stand's floor is Z14.65. Heights are above it; your eye is at 1.63. "Platform" is the mobile one.

| | What goes on | Its screws, and where you stand |
| --- | --- | --- |
| 1 | Pages 1 to 13 | Post threads 1.45 to 2.11, from the floor; caps and ring posts 2.2 to 2.4, platform |
| 2 | Hoops HD-113, 112, 111 | 1.50, 1.90, 2.04, straight in from the side; floor |
| 3 | Bowl rings HD-211, 212 | 2.39 and 2.86, from outside, no plate in the way; platform |
| 4 | Bowl: back, sides, front | 2.39 and 2.86; platform |
| 5 | Crest stud HD-231 | By hand from the front, through the front plate; platform |
| 6 | Guards, lower to upper | 1.50, 1.90, 2.03 to 2.20, from outside; floor |
| 7 | Brow HD-221 | 1.89, 2.05, 2.19, from outside and the front; floor or a step |
| 8 | Lift, if any: eyes in both blocks | From above, 2.89; platform |
| 9 | Roof HD-206, then lids HD-207 | From above; platform |

Roof cues in order — fetch the plate, each perimeter screw, lids and two studs per lid. Light the ledge, each tapped hole, opening and bronze seat in turn. Green when flush and each slot runs along its lid. Across means open.

Every one of the 36 armour screws is turned from outside, with nothing yet in front of it.

## What the others need

- **Frame, `TAPS`:** 32 threads. A side: front post 4 × M10 on the outer face, 4 × M10 on the front face, 2 × M12 in the cap; rear post 2 × M10 behind, 2 × M10 outside, 2 × M12 in the cap. Four lip holes in front posts. Two locating holes, `DOWELS`.
- **Armour, `ASKS`:** 15 holes a side, all for L-10030, `shell.hole(place, way, 10)`.
- **Roof plate and lids:** 12 holes for L-08020 and 4 for the lids' studs HD-208, `bowl.ROOFS` and `bowl.LIDS`; [places](ring-holes.md).

**Joints,** outer metal under the screw's head and length left behind it, mm (`joints()`): hoops 6.5 to 7 and 23; lower ring 8.5 and 21.5; upper ring 6 to 12 and 18 to 24; brow 8 to 8.5 and 21.5.

## Earlier strength estimate before the raised crown

Whole head 2.8 t hanging straight from two eyes: 27.5 kN, 13.7 kN a beam, 6.9 kN a rib. The arch's own help is left out.

| Part | Sum | Stress |
| --- | --- | --- |
| Beam: two plates 12 × 120, 1.36 m between the ribs' feet | 13.7 × 1.36 / 4 = 4.7 kNm on 57 cm³ | 82 MPa; S355 gives 355 |
| Two taper pins 16, 60 apart | 6.9 × 0.315 = 2.2 kNm, 36 kN a pin, cut twice | 90 MPa |
| Rib at its bend, 22 × 100 | 1.3 kNm on 37 cm³ | 35 MPa |
| Side beam 80 high, flanges 60 × 12, held 0.94 apart | 5.6 × 0.34 = 1.9 kNm on 49 cm³ | 39 MPa |
| Rear cap, two M12 | 8.2 kN | 49 MPa |

A jerk of the hoist doubles all of them and the weakest still holds twice over. Not summed: welds, wear, sideways pull on the eyes, the crest in wind, the frame below the caps.

**Rear arms, static estimate.** Allow 400 kg per side for three guards and their hoops. Even loading all 3.92 kN on one rear arm at 0.30 m gives 1.18 kNm. At a 110 mm bearing span on the tall bracket that is 10.7 kN in tension, 185 MPa on 58 mm² of M10 thread area. The short bracket at 55 mm gives 370 MPa under the same deliberately excessive load. Direct shear shared by two screws is 34 MPa. Check thread stripping in the 10 mm post wall and shock loads before relying on this estimate.
