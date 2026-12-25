# The boosters' models: groups for the briefs

Which part numbers are modelled together, and in what order. One group is one modelling run. `python3 design/torso/backpack/parts/models.py` makes both tables from the parts themselves; run it again after any change there.

- [groups.csv](groups.csv): every part number of ours, its group, count, size, material and colour, and whether it comes in a right and a left one.
- [contacts.csv](contacts.csv): every face where a group meets another group or a bearing, seal or big screw, with its place and size in millimetres.
- **The exact shape of each piece** is its code in [the parts folder](../parts/README.md): solids and holes with sizes, in place. A brief copies those numbers; pictures only decide the surface.

## Order

Start with what others are fitted to. A group needs only the ones named after it finished first; without that they can go in any order.

| Group | What | Needs | Why there |
| --- | --- | --- | --- |
| **01, 02** | Thrust frame | – | The engine's middle: axles, joint flange, barrel, sockets. Four other groups rest on it |
| 03, 04 | Chamber | 02 | Mounting ring on the barrel's flange; wedge and screw ring set the bell |
| 05, 06 | Pump | 02 | Its three feet, fuel flange and gas flange |
| 07 | Bell | 04 | Four rollers in the screw ring's tracks |
| **08, 09** | Top's frame | 01 | The other half of the joint; carries fan, nose and top armour |
| 10 | Clamp band | 01, 08 | Its shoes grip both flanges |
| **11, 12** | Spine and cross pieces | – | Everything on the hinge frame rests on it. 12 has the chest's hooks |
| 13, 14 | Swing arms | 01, 11 | Hinge posts in the eyes, cups round the axles |
| 15 | Swivel drive | 01, 14 | Slot round the axle's tongue |
| 16, 17 | Hand wheel and gears | 11, 14 | Shafts through the spine, teeth on the arms' sleeves |
| 18, 19 | Drop beam | 12, 14 | Guide rods in the spine, hooks on the arms |
| 20, 21 | Power lines | 02, 11, 15 | Plugs and sockets; the pattern is in the README's interfaces |
| 22 | Latch rails | – | One rail, used eight times |
| 23, 24, 25, 26 | Armour shells: lower front, lower back, top front, top back | 02, 04, 09, 22 | Claws over the armour rings and rims |
| 27, 28 | Nose | 09 | Sleeves over the four tenons |
| 29, 30 | Intake fan | 09 | Seat ring, power socket |
| 31 | Fins | 23, 24 | Hooks over the shells' studs |
| 32 | Neck plate and brow | 11, 12 | Under and on top of the spine |

**First look check:** 01, 02 and 11. They show scale, metal and level of detail before the rest is made.

## Rules for every brief

- **One number, one shape.** `models.py twins` compares every piece with every other of its number, holes and pockets included (differences under 0.8 mm it can't see), and painted panels with their outside out. A piece whose mirror image is truly another part has two numbers, -R and -L: model the right one, make the left by mirroring the finished file and applying the mirror, and keep both files. Nothing in the game may be mirrored.
- **Contact faces are exact.** Copy a group's rows of contacts.csv into its brief, with the finished neighbour's file to test against. If a number clashes, keep the contact and change the form.
- **Shared hardware** (screws, washers, nuts, pins, dowels, spring rings, seals, bearings) isn't modelled here: leave its holes.
- **Axes** are the parts': *Booster* and *Bell* axes for what swings, *Robot* axes for the frame. The column `axes` says which.
- **Bought pieces** (sealed connectors, sensors, motors) are modelled too, as one closed piece each.
- **Colours** follow the approved look: gunmetal structure, ivory armour, ochre only where the parts say so, yellow only for what the player works. The port caps and the frame round the core's door carry no colour or light.
