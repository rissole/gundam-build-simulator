# Power lines

[lines.py](lines.py), [lines.csv](lines.csv). Pictures: [apart](lines-apart.jpg), [together](lines-together.jpg). 90 pieces, 36 part numbers (33 our own, right and left ones counted apart, 3 shared hardware), 10 pages, about 13 minutes of handling, 0.11 t. Left is the mirror image. Drawn with the carriers home and the boosters shut.

**How it works.** As on a truck and its trailer: a coiled cable stretches when the two swing apart and pulls itself short again. Power comes from the chest through a **plug carrier** in each power tube. A quarter turn of its grip drives two bronze **lock shoes** out against the tube, like a bicycle's handlebar stem. The **inner cable** runs up to the **side can**, socket and junction box in one, held by two spring wings.
From there a **coiled line** goes to the engine. A thin **swivel lead** leaves the same plug and crosses straight over the hinge pin, where it only twists. All plugs share one **pin block** (five pins and a flat key, 7 mm past the rim), all our sockets one **socket disc** with holes for them, and both the same spring ring. The key is on top, so a plug goes in one way only.

## Pages
| Page | When | Pieces | Control | Joint | What you see |
| --- | --- | --- | --- | --- | --- |
| 1 Pin blocks | Bench | 24 | Press and snap | Spring rings | Six discs with pins and two with holes click into three kinds of shell |
| 2 Plug carriers | Bench | 20 | Fit and twist | Press fit, cam, thread | Twist the grip: the shoes come out and click |
| 3 Side sockets | Bench | 6 | Clip on | Spring wings, seal | Two springs stand out like ears |
| 4 Wiring in the spine | Rig, before the rear cover | 6 | Press into clips | Clips, spring wings | A loop of cable hangs out behind each waiting carrier |
| 5 Wind the lines | Bench | 2 | Wind | None yet | Straight cable becomes a coil; pull it and it jumps back |
| 6 Plug ends | Bench | 10 | Screw on | Rubber sleeve, ring, thread | One end gets a blind cap, the other feeds the lead |
| 7 Swivel leads | Rig, arms hung, engines not yet in | 16 | Stick on | Magnets, plug, dust plug | The lead snaps along the beam and over the hinge, into the drive's front plug; a rubber plug shuts the one behind |
| 8 Port caps | Bench | 6 | Tap through | Tight bar, rubber strip in a groove | A round cup with a bar across its open back |
| 9 Power on | Robot, frame bolted | 0 | Push and twist | Cam lock, rubber grip | Arm deep in the spine you push; the loop shrinks; click. A port cap goes over each tube's end |
| 10 Plug in the engines | Robot, before the boosters shut | 0 | Plug and turn | Quarter-turn ring | The coil opens in your hand |

The port caps are the look's ([round the core's door](../core-surround.md)): plain gunmetal, no colour.

**Tool:** a hand-turned winding bar on the bench, 80 mm less two cables thick; without it there is no coil.

## What moves (all checked)
- **All six plugs reach their sockets:** each pin and the key stand at least 5 mm deep in a hole that fits. The chest's socket is its shape in the [README](README.md), not the chest's own piece.
- **Carriers:** 0.40 through the tubes. Parked, nothing is in front of Y−1.52; home, the rim is at Y−1.120 at (±0.35, 12.82). Shoes go in 6 mm and clear the tube.
- **Coiled line,** every 6 degrees, and shut with the engine tipped 14: clear of armour, band, arm, spine and wheel, and, shut and fully open, 30 mm clear of the beam hook; shut, also of the drop beam and its catches, down to lifted. Between the ends of its sleeves 1.49 m shut and 2.57 m open (sockets: 1.71 and 2.68); 1.97 and 3.30 m along the line; 44 turns of 11 m of cable.
- **Port caps:** Ø190, Y−2.260 to −2.000, over the tubes' ends and the clips on them; a slot lets the inner cable out. They go straight on from behind, 0.30 of way. The plugs and coils beside the spine never come under Z 13.28, 0.36 above them.
- **The pinch:** beside the spine plug and coil reach |X| 0.70, the armour starts at 0.86. A straight coil would press into the armour's inner corner, so a **line ring** under each hook arm leads it round.
- **Swivel lead:** 405 mm over the hinge for at most 395 mm. The rooms for beam, worm and cross shaft stay empty.

## Ready-made
**Pin block** (6) and **socket disc** (2): sealed contact blocks, 99 mm. **Magnet clip** (8): sealed magnet, 30 mm. **Lead plug** (2): sealed connector, 111 mm. Line rings have a magnet foot.

## Not proved
Cables are stiff here: pulling in the inner cable and laying the leads aren't checked as movement, nor is the coil's sag, sideways swing or life. Nor the magnets' grip under the coil's pull, or the shoes' in flight (a screw through the hook arm would be surer).

## Clashes and things to know
- **None with the README's numbers.** They now hold the pattern of pins, key and holes.
- `whole.py fit 48` moves the engine's plugs with the arm and leaves out the coiled line and the swivel lead; this file checks those two open. `whole.py wires` checks that both ends of every lead reach their plugs, right and left.
