# Palm

[Design and checks](palm.py) · [Parts](palm.csv) · [Exploded](palm-apart.jpg) · [Assembled](palm-together.jpg)

**99 pieces, 30 part numbers including AR-621 through AR-642, 18 pages, about 14 minutes and 387 kg.** Build the frame on the locked wrist, with the forearm horizontal and the ball at 4.50 m on the mast. A cart cradle supports the work until tightened. The heaviest loose plate weighs about 47 kg. The [fingers](finger.md) and [thumb](thumb.md) own their mounting screws and plugs.

Two posts carry the load from a pair of rails to the wrist. Each finger fits a separate block across both rails. Each square pocket takes the pull across the finger and four screws keep the foot seated. The thumb drive drops into the front post. A bevel under the thumb gives the tip room to sweep across the three heel pads.

## Build

| Page | Pieces | Hands and joint | Support and visible result |
| --- | ---: | --- | --- |
| 1 Wrist plate | 9 | Slide the plate over the feed and tighten eight M16 screws | Cart stop against the stem. Leave the centre open |
| 2 Heel post | 5 | Hook the lower post over the lip and bolt it through | Cart jaw carries the open post |
| 3 Thumb post | 8 | Set the post on the other lip, bolt it, screw on the bevel bracket | Cart saddle under the bracket. Pocket faces up |
| 4 Grip liner | 7 | Slide the liner over both ears and fit six screws | Cart jaw holds the liner between posts |
| 5 Heel pads | 3 | Press both studs on each pad into the liner | Three separate rubber faces click home |
| 6 Knuckle rails | 2 | Seat the narrow rail on the grip side and the wide rail on the back | Cradle supports both |
| 7 Rail screws | 8 | Torque the recessed screws into the posts | All heads below the two flat faces |
| 8 Knuckle blocks | 4 | Place the blocks in any order, square pockets facing out | Cart shelf supports a row of four |
| 9 Block screws | 16 | Tighten each block across both rails | Four flush heads round each pocket |
| 10 Socket beam | 3 | Slide the beam through the open back and bolt it to the wrist plate | Cart clamp holds the beam. Six bores face the fingers |
| 11 Contact strips | 6 | Drop five copper strips down the grooves and snap in the insulator | Slots separate the strips, the cap traps them |
| 12 Wrist power | 7 | Press in six sockets, feed the wrist jumper and latch its other end in the rear socket | The bores guide the green sleeves against the copper |
| 13 Five digits | — | Dock four fingers, then lower the thumb. Bolt and plug each on its own last page | Supported on the cart until secured. Five plugs visible through the open back |
| 14 Digit leads | 5 | Clip each collar over its plug, lay the wire through the open back and push the other end into its socket | Each wire hangs from its first clip. Five leads fan out |
| 15 First grip | — | With power and oil on, close and release the glove before covering the wiring | The fingers curl and the thumb swings over them |
| 16 Knuckle guard | 7 | Seat the ochre guard and tighten six screws into the back rail | Cart clamp holds the guard clear of the fingers |
| 17 Plate spacers | 4 | Slide the four tubes onto the cart guides | The guides hold them against the posts |
| 18 Palm back plate | 5 | Present the white plate, start each screw as its guide withdraws and tighten all four | The cart supports the plate until the screws clamp the spacer tubes |

Only the six identical digit sockets come sealed. Each carries five spring contacts cast into an insulating sleeve. The player installs each strip, wire and terminal connection. On the second hand fit the four identical blocks in any order and use the first hand's wire fan as a guide.

## Interfaces and checks

The wrist supplies the Ø440 mm flange at t 5.80 with a Ø60 mm central passage and eight 30 mm deep M16 threads on radius 180 mm starting at 22.5°. Fit the 24 mm plate from the finger end before the posts. The supplied flange receives 26 mm of thread. The thumb uses the [four M12 centres and pocket](thumb.md#palm-and-mast). Keep the back open for the plug at f +0.155, then push it straight towards the base.

Dock each finger with its root curled 90° and both other joints straight. Advance the supported digit 250 mm along the forearm. Insert the plug from the open back, passing the forward plug through the side window 55 mm below its wire line, then push towards the foot. The screws enter through the exposed back half of the foot. Open the fingers before lowering the thumb on its diagonal mandrels. Feed the socket beam in order from heel to thumb. The inner wire ends stay fixed when the knuckles turn.

Run `python3 design/arms/parts/palm.py draw`. Checks cover assembly order, all 60 screw seat and thread locations, driver access, 30 strip contacts, the four real fingers and thumb during insertion, socket access and sampled movement against the frame. The short rear finger needs the relieved heel post. The tie bar clears the palm. The wrist flange is a reserved mating shape.

**Still to check** with finished neighbours and equipment are wrist travel, flexible wire bends during connection, cart restraint and release under load, moving palm supports and clearance to the glove controls. Verify both hands with real input, including refusal of an early back plate, visibility of the forward plug, first grip, bar engagement and reload before cover closure. No strength or electrical rating is implied.
