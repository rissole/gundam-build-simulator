# Head wiring: neck plug and socket, signal box, fan, cables

[wiring.py](wiring.py), [wiring.csv](wiring.csv). Pictures: [apart](wiring-apart.jpg), [together](wiring-together.jpg). 163 pieces, 61 own numbers (HD-731..796), 15 pages, about 18 minutes of handling, 31 kg.

## How it works

- **Neck plug and socket.** Five lines come up from the neck: two for power, two for the picture, one to earth. A flat key lets the plug in one way only. Three studs in the coupling ring run in three bent tracks on the socket: push, turn 40 degrees to the right, and a wave spring throws the ring back 2 mm into the end of the tracks. That is the click, and it keeps the rubber face seal squeezed. Behind the contacts a nut drives two brass halves into a cone, so a pull on the cable stops at its jacket.
- **Signal box.** Three signals go in and one comes out. Two alike picture boards clean up one camera each; the joining board lays both pictures and the distance over each other. They meet on the backplane. The power module turns the neck's power into what boards and fan need, and gives its heat to a finned sink. In front a floating socket waits for the bridge: it sits on two springs with 2 mm of play all round, and its two guide pins pull it into line before a contact touches.
- **Fan.** Six coils stand still, eight magnets run round them in a cup, five blades sit on the cup. It draws air in through the slots in front, along the boards and fins, and blows it out behind. Two ball bearings: one flick and it runs on.
- **Head cable.** From the neck socket back along the baseplate, up the left rear post, into the box's left wall. Six snap clips. A spring clicks behind the plug at the box.

## Pages

Follow `build.csv` for the order across benches and stand. Each stack lights one piece at a time, then the matching seat. The power try uses the stand's cable. The robot connection remains parked.

| Page | Fetch in order | Control | Place | Green pose |
| --- | --- | --- | --- | --- |
| Signal box | Tub, guides, backplane | Snap | Posts and grooves | Three lanes open |
| Floating socket | Nose, springs, pins, frame, screws | Bolt | Front opening | Nose springs back |
| Power inlet | Insert, contacts and retaining rings | Push | Side bore | Ring in groove |
| Boards | Boards, chips, coolers, power module | Slide | Three guides and power bay | Edges seated in backplane |
| Fan coils | Housing, bearings, iron, coils, cable | Press | Bore then teeth | Copper star lies flat |
| Fan rotor | Shaft, cup, magnets, blades and retainer | Spin | Bearing, cup and blade grooves | Ring seated, rotor runs free |
| Fan on the box | Fan, grille, four rubber pins | Pull through | Rear wall and backplane socket | Four tails through, cable plugged in |
| Box lid | Seal, lid and knobs | Quarter turn | Rim and slots | Cross pins across slots |
| Box on the shelf | Box, washers, bolts, earth strap | Bolt | Shelf feet and rear post | Feet flat and strap secured |
| Head cable | HD-747, cable nut, ring nut, bracket, body, far nut and shell, then contacts | Thread, press on | Jacket ends then bare cores | Socket hardware captured before contacts |
| Neck socket | Inserts, rings and clamp halves | Screw in | Socket bracket and shell grooves | Ring nut tight, both jackets gripped |
| Cable run | Bracket, screws, clips, cable, box plug | Clip | Baseplate holes, left rear post, box inlet | Cable under both lips, plug latched |
| Coupling ring | Shell, wave spring, ring, studs and grip | Press | Shell shoulder and stud holes | Ring springs back |
| Neck plug | HD-731, boot, nut, shell assembly, pins, seals and clamp halves | Thread, press on, wind | Stand cable end, plug insert, groove and cone | Five pins seated, nut grips jacket |
| Power | Finished plug | Push and turn | Keyed neck socket | Ring clicks back after 40° |

**Air outlet.** Most horizontal rays hit the rear armour. Keep the plenum open down behind the shelf. The 20 mm empty-cell survey also finds a straight path at X0 Z16.38 from Y−0.64 back to −1.18. A path says nothing about flow rate or heat rejection.

## What moves

All as functions of 0..1 in `wiring.py`, each checked on its whole way: `couple` (the ring: on, 40 degrees, 2 mm back), `push` (the plug, 50 mm), box plug, boards and power module sliding in, rotor into its housing, fan turning, fan to the box, box down on its shelf.

## Ready-made

All smaller than a fist: **sprung contact** (button, spring and sleeve riveted shut), **picture chip** and **joining chip** (nobody opens one), **power module** (cast in resin), **fan bearing** (ground and sealed), **lamp** (a chip cast in glass). Boards arrive printed, with their tiny parts on; chip and cooler are fitted by the player.

## What others need

**Frame** (`HOLES` in wiring.py; place, way out, thread, depth):

| Part | Holes |
| --- | --- |
| Baseplate, top Z15.430 | M10, 18 deep: (−0.450, +0.170), (−0.510, +0.170). M6, 10 deep: (−0.506, −0.090), (−0.522, −0.266), (−0.544, −0.416) |
| Left rear post, inner face X−0.560 | M6, 10 deep: Y−0.554 at Z15.680, 15.880, 16.080. M8, 16 deep: (Y−0.580, Z16.345) |
| Shelf, top Z16.140 | M8, 10 deep or through: (±0.240, −0.140), (±0.240, −0.460) |

**Bridge** (`BRIDGE` in wiring.py). The guide pins are the box's: two of 8 mm at X±0.0435, Z16.170, 25 mm out of the face at Y+0.010. The bridge's plug needs two holes with wide mouths for them, and ten pins of 2 mm, no more than 18 long, at X−0.030, −0.015, 0, +0.015, +0.030, Z16.164 and 16.176. Round them it needs a pocket 0.130 wide up to Y+0.045.

**Neck.** The cable is 24 mm thick and needs about 1.45 m above the hub.

## Fit

- **Neck's cable:** up out of the hub's bore, forward at Z15.92, round to the left and back into the plug. Bends 140 mm, 5.8 times its thickness. It stays clear of the neck screws' tubes and heads by about 0.16, and 0.21 under the bridge. Its foremost point is Y+0.677.
- **Head cable:** bends 125 mm, 5.2 times its thickness; 0.468 from the middle, so hands and wrench at the neck screws keep their room.
- **The plug's widest part is 90 mm.** Its boot ends at Y+0.465.
- The README lets the socket's foot begin at Y+0.08 and reach X−0.42, but that corner is 0.43 from the middle, inside the 0.45 kept free for hands. The bracket's foot therefore begins at Y+0.13 and ends at X−0.432.

## Not proven

- The neck's cable stands by itself over 1.45 m. How far it sags isn't worked out; a clip on the bridge's underside would help.
- The chest's dock already pulls one cut length of neck cable to the top of the shoulder beam. Whether HD-731 is that same length, or is joined to it, is for the user to settle; its lower end isn't drawn.
- The tubes round the neck screws are stand-ins.
- Cooling, spring forces, seal pressure, crimps. The cores are drawn spread, and cables bend in no check. Snap parts are checked at rest only.
- Whether the lamps on the box's left wall can be seen past the cameras from in front.
- The drawings show no holes, slots or tracks: the air slots in the front, the holes in the insert and the windows in the guide frame exist only in `wiring.py`. The neck's cable (HD-731) is named only here; the picture "apart" leaves it out.
