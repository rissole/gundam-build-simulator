# Open shoulder

[Arm interfaces](README.md#interfaces) · [Approved C+B shoulder](../../visual-design/arm-sheets.md) · [Pieces and checks](pauldron.py) · [Parts list](pauldron.csv)

176 pieces under 40 stock numbers, 42 pages, about 48 minutes and 1.42 tonnes per arm. Nothing arrives as a sealed assembly. The pressings, cast sections, forgings, formed staves and rubber cushions are individual stock. The player fits all 106 socket screws and four loose washers. The screws with the same number come from one bin, irrespective of approach angle. The CSV dimensions are the bounding box along the arm axes, so a tilted screw can have a wider box than one in a straight row. The nominal screw diameter and length are in the name.

![Open shoulder separated by joint](pauldron-apart.jpg)
![Open shoulder on its own](pauldron-together.jpg)

## Folded armour, front and rear parts

The armour is folded, not flat. Behind each plate walls turn in: 157 mm deep on the cheeks, 230 and 290 on the outer side of the short and long skirt, 100 round their other edges, 200 on the tips. The top and sloping plates carry three fields 9 mm proud. The nine accepted models set the depths and weights in `MODEL` in [pauldron.py](pauldron.py).

**The front one is -R, the rear one -L** for the side truss AR-676, cheek AR-681 and brow AR-683. Each has its own place on the shelf, on the side of the stand it goes to. The hollow side faces the middle: channels on a truss, folded edges on a cheek or brow. Only the matching place glows. The other says "Wrong part". The two ear feet AR-675, like the two nose plates, are one part turned half round.

## What moves

Each triangular side truss transfers the nose load through one forged foot onto two M24 sleeves in [the arm bone](bone.md). The crosshead and two beams resist racking. The lower edge is open on both sides, leaving the three motors visible. The ochre strips and tips take strikes separately from the ivory panels. Tubular pillars locate the panels and carry the screw tension. A rubber ring around each pilot cushions the contact. The crown and sloping panel have deep moulded bosses with recessed screw seats.

The pauldron moves with the bone. The shoulder turns in the chest. The two steel hoops carry seven drum staves past the shoulder socket. At rest, the hoops span −15° to 195° from forward over the top. Their inner and outer radii are 883 and 1020 mm. The open 150° sector straddles the moving drives. The inner edge lies at |X| 1.95 m, the outer rim at 2.62 m. The cap reaches 4.20 m and the brow 15.42 m high. The short skirt is forward. Its face is 840 mm ahead of the arm, its tip 880 mm. The tip ends 110 mm higher than the rear one. These differences keep the forearm clear on the last part of its bend.

## Assemble on the chest armour stand

Clamp the hoops with the gap down. The stand holds the two feet separately through their four mounting holes until both trusses and crosspieces are tight. The component file gives each part's initial offset from its seat, movement along the insertion line, temporary support, driver direction and final thread. Later pages require the preceding page. Panel pins are stand tools. Withdraw one pin as its screw takes over and leave the other pins in place.

| Pages | Work | Support and target |
| --- | --- | --- |
| 1–5 | Clamp the inner hoop. Slide in the crown stave and work down alternate sides. Clamp the second hoop over the seven tabs. Drive 14 M12 screws from each end. | Stand fingers hold both ends of every stave. Turn the stand to reach the second row. All heads finish below the hoop faces. |
| 6–7 | Raise the crosshead to the outer hoop and fasten its four M16 screws. | Use the upper pair of flats on the stand. Keep the two lifting sockets upright. |
| 8–11 | Locate the two feet and bring the trusses in from opposite sides. Bolt the crosshead first, then the feet. | Hold the long webs beside the nose. Each foot gets four side screws, leaving the two outward bores clear. |
| 12–14 | Lower the crown beam, slide the nose rail in from the end and fit eight recessed cross screws. | The cross slide and nose saddles stay engaged until all heads are flush. |
| 15–18 | Fit the short leg rib from the front and the long one from the back. Secure each with four screws. | Hold each rib below the screw row. The two rows must leave the nose rail accessible. |
| 19–24 | Slip a cushion onto each of the ten cheek pillars. Hang the cheeks on the pilots. Tighten the long screws, then hook the two brow strips over the ends and fasten them separately. | Stand pins hold each pillar while the hoist supports the cheek. Five screws per cheek, three per brow. |
| 25–34 | Fit four pillars and cushions on the front rib. Hang the short skirt, bolt it down and fit its ochre tip. Repeat behind with the long skirt and longer pillars. | Support the skirt from the hoist and grip the tip at the lower edge. Each skirt takes four screws and each tip three flush screws. |
| 35–38 | Lower the top and sloping plates over the beams and fit four screws per plate. | Stand fingers support both edges. Keep all four lifting passages open. |

## Lift and fit

**Page 39, Over the shoulder.** The arm is already retained inside the socket and the three motor pins are secured. Set the turn to zero and let the arm hang at 18.5° out, straight and untwisted. The spreader uses four removable M24 stems. Lower these through the two covers into the crosshead and nose rail. The stems belong to the lifting equipment. Equalise their heights at the spreader before releasing the stand. The foot locators withdraw before the load moves.

| Pair | Robot coordinates in the seated pose, m | Support |
| --- | --- | --- |
| Inner | X 2.760, Y ±0.210, Z 15.216 | Crosshead lifting lugs |
| Outer | X 3.8645, Y ±0.210, Z 14.490 | Nose rail |

The preliminary lift estimate for the game is 1.39 tonnes excluding the washers, mount screws and nose plates. The sampled centre is near X 3.16, Y 0.02, Z 14.62. Static shares reach about 0.49 tonnes per stem before dynamic effects. Check the finished mass properties, ratings, spreader and equipment clearance before implementing the ride.

Keep the load 300 mm out along **e** while lowering vertically over the shoulder. At the last stop move 300 mm inward along the same line, about 284 mm in and 95 mm down. Hold tension while the two feet meet the ears. If the shoulder moves, stop the descent. Keep the slings until all four heads are home.

**Page 40, Ear screws.** Put each W-24 on an H-24080. Reach between the legs with a long driver. Work in diagonal pairs. The stack from the ear outwards is a 40 mm foot and a 4 mm washer under each head. The screw takes 36 mm of the AR-173 sleeve. The four axes run along **e** through f ±0.36 at t 0.80 and 1.16. AR-171 and its sleeves belong to the bone. Release the hoist and remove the four stems.

**Pages 41–42, Nose plates and screws.** Present the two identical nose plates from outside the shoulder and keep the hoist jaws on their edges. Put two M16 screws through each into the rail. The hoist can leave when the centre seam stays straight with the jaws loose.

## Checks before modelling and play

Run `python3 -B design/arms/parts/pauldron.py draw`. The kit checks fit and order, runs the tests below and writes the parts list and the two construction drawings. The arm axes are **e, f, −t**. Coordinates for the outline refer to the approved resting pose. Mirror the *complete* mounting frame for the opposite shoulder. Pool the compatible cheek, truss, shoe and fastener copies. Check the actual bores and pilot reliefs before sharing any mirrored mesh.

- Compare the nine armour parts with their accepted models, wall by wall. Check that one number is one part, and that a -L truss, cheek or brow fits no -R place. The run proves each refusal on the flat boards, an ear foot 1 mm out and the swapped parts.
- Probe the four AR-171 faces and AR-173 threads. Check all 106 screw head seats, receiving walls and straight tool lanes at the page where each screw goes in. Probe the four lift passages.
- Check 133 landing stations against the bone, ring, motors and socket, with the seated retention package bounded by a cylinder. Check the 52 shoulder motor poses against the pauldron. The crown and root move together about the chest turning axis.
- Sweep the [forearm and guard samples](../arm_fit.py) at 168 roll and elbow settings. Reach 140° at neutral and inward roll. Keep the outward stop at 125°. Repeat with the finished shells, hands and cuff. Check the full chest and backpack on the crane route and through the shoulder turn.
- The construction drawings show external surfaces. Cut data in the script governs the counterbores, contacts and socket openings. Check the completed meshes for fastener access, sling loads, stand supports, moving clearances and seam appearance.
- In play, verify the floor hoist, empty-hand stock cues, fastening order, early release refusals, save and reload on the crane and before the nose closes. Check the same placements on the opposite shoulder only after the left is accepted. No player or rendered review is implied.
