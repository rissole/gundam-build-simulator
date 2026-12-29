# A27 • What holds the palm, for either hand

Part of the [hand bench](hand_cart.md). Solids and checks: `hand_cart.py` and `hand_cart_frame.py`. Sizes in mm, places in mast metres (x, f, height). "Left" is the first hand, "right" its mirror image.

**Nothing of the palm's changes over.** The bench that waits for the left hand is the bench that waits for the right, solid for solid (`same_bench`). Three things make that work:

1. A shoe under a plain edge stands where both hands have that edge.
2. A holder only one hand needs has a twin for the other, which stays sunk or drawn back.
3. A peg or block with a twin close by stands on a soft air cylinder. The one that finds its hole or window stays up. The part itself pushes the other down.

So the palm needs **no change-over drive** at all. The front post does stand at x −0.06 instead of 0.06, and the player pushes it there.

## Under the table

Dark bars, bright cylinders, amber shoes with nylon faces.

| Holder | Stems at (x, f) | Left hand | Right hand |
| --- | --- | --- | --- |
| Wrist plate AR-621, two slotted shoes 50 wide | ±0.200, 3.116. Ride out to f 3.366 and back | Both | Both |
| Heel post AR-622, four pins Ø16 | ±0.335, 3.214 and 3.424 | All | All |
| Its four blocks, 25 × 335 × 37 | ±0.1175 and ±0.2875, 3.474 | −0.1175 and 0.2875 hold. 0.1175 stands free in the window. −0.2875 is pushed down 28 | Mirrored |
| Thumb post AR-623, the lift | One square tube set at (0, 3.360) | All | All |
| On its spider: four pins Ø16 | ±0.090, 3.279 and 3.404 | All | All |
| Two pegs Ø33, sprung 28 in the spider | ±0.040, 3.304 | −0.040 holds | 0.040 holds |
| One lip 190 × 12, 37 high | x ±0.095, f 3.436–3.448 | Holds | Holds |
| Rail AR-626, slotted shoe 70 wide | 0, 3.684. Rides out to f 3.884 | Holds | Holds |
| Rail AR-627, slotted shoe 100 wide | ±0.365, 3.684. Rides the same | 0.365 | −0.365 |
| Back plate AR-638, two shoes each side | ±0.580, 3.364 and 3.684, through the shelves | x 0.580 | x −0.580 |

- **Each stem is the Ø16 rod of its own air cylinder:** tube Ø32 × 290, height 0.035–0.325, stroke 245 (150 under the shelves). A flat along the rod runs in a key in the gland, so a shoe can't turn. All sink 245, so the heel post can come in over them.
- **Cross bars,** flat 30 high, height 0.265–0.295, on end lugs with two M12 into the keels' row: f 3.087 (18 deep), 3.474 (60, bored for the four blocks), 3.645 and 3.950 (30). The heel post's pins stand in 50 deep brackets off the keels at f 3.214 and 3.424. Under each shelf, two 50 deep bars from keel to sill at f 3.364 and 3.684.
- **The five that ride** (AR-621 two, AR-626 one, AR-627 two) each sit on a slide between two cross bars: a Ø20 rodless cylinder 35 on the inner side, a Ø12 rod 33 on the outer. Stroke 250 for the wrist plate, 200 for the rails. A stop at each end.
- **Soft cylinders** push 25 N at a block and 15 N at a peg. `palm_holds` takes that off the part's weight.
- **The lift:** foot 160 × 160, tubes 136, 120, 102, 85 and 68 square, spider arms Ø16. It drops 930.

### How it is held together

Settled for the models: `models/rigs/hand-bench/spec_palm.py` holds every place, `loads()` in it does the sums.

- **One welded frame between the keels.** A lug plate 12 × 60 lies on each keel, f 3.078 to 3.655, with M12 at f 3.15, 3.30, 3.35, 3.55 and 3.60. The holes behind a bar's end can't be reached, so the bars at 3.087, 3.474 and 3.645 and the four heel brackets share these five. The bar at 3.950 has its own lugs, M12 at f 4.00 and 4.05. Under each shelf a frame of its own: two bars and two lug plates, M12 at f 3.30, 3.40, 3.60 and 3.75, into keel and sill.
- **The front bar is 60 high,** not 30: z 0.235 to 0.295. At 30 the lift's top would give more than 2 when leant on.
- **Fixed cylinders** stand through their bar, a collar on top and a ring nut Ø42 below. The heel pins' cylinders are beside their brackets, each in a split clamp with one M8.
- **Slides.** A cast carriage clamps the cylinder and runs on the Ø20 tube and the Ø12 rod with long bushes: 90 for the wrist plate, 68 for the rails. It reaches out ahead of the shoe, as the bar behind leaves 20 only. Stops: a rubber washer at each end of the bush, against the bars.
- **Hoses don't move.** The Ø12 rods are hollow and feed the slides between two seals. Fixed cylinders have a hose Ø8 to the foot, clipped to the bars, from one valve block at f 3.57.
- **The lift** hangs in two flat bars 12 × 60 welded to its widest tube, from the front bar to the bored bar. Its tubes are 418 long, not 430: at 430 the spider's arms would sit 9 deep in the widest tube when it is down.
- **The two pegs' pins are Ø13,** not Ø16: the spider's front arms pass 15 from their middle.
- **Down, not under.** Shoes wait 24 to 66 above the table, the lift 187. Cylinders, slides and frames stay below it.

### Slots

For the modeller of the covers. The same for both hands (`slots_fit` moves every stem of both hands through them). 12 thick, top at 0.365.

| Plate | Slot, x × f | Middle x | f from – to |
| --- | --- | --- | --- |
| Near cover | 20 × 275 | ±0.200 | 3.105–3.380 |
| Near cover | 20 × 225 | 0, ±0.365 | 3.670–3.895 |
| Near cover | 20 × 30 | ±0.335 | 3.200–3.230 and 3.410–3.440 |
| Near cover | 25 × 25 | ±0.1175, ±0.2875 | 3.460–3.485 |
| Near cover | 150 × 150 | 0 | 3.285–3.435 |
| Each shelf | 20 × 30 | ±0.580 | 3.350–3.380 and 3.670–3.700 |
| Far cover | None | – | – |

## Side arms

Two, mirror images, both with all seven heads. A head this hand doesn't need stays drawn back to x ±0.845.

| Piece | Section, place |
| --- | --- |
| Arm, amber | Box 60 × 100 × 6, x 0.845–0.905, f 2.98–3.90 |
| Bosses, amber | Cast blocks 60 × 50 on the arm's top or underside, one round each stem that isn't on the middle |
| Carriage, amber | Cast ring round the leg, x 0.755–0.857, f 2.96–3.10, 280 high |
| Stems, bright | Ø32, three-stage air cylinder in a sleeve through the boss |
| Upright bar for the guard | 25 × 40 × 550 at f 3.834, both guard clamps on it. A foot 25 × 50, welded to its middle, carries the stem 34 nearer the mast: the bridge's push handle comes to f 3.844 |

| Head | Stem f | Off the arm's middle | Arm height at work | Left hand | Right hand |
| --- | --- | --- | --- | --- | --- |
| Wrist plate AR-621 | 3.116 | −190 | 1.486 | Right arm | Left arm |
| Socket bar AR-629 | 3.204, slides out 80 | 0 | 1.036 | Right | Left |
| Bracket AR-640, tray | 3.229, 3.414 | +90 | 1.300 | Left | Right |
| Liner AR-624, two jaws and peg | 3.193, 3.475, 3.269 | −100 | 1.176 | Left | Right |
| Rail AR-627 | 3.704, slides out 80 | +160 | 1.036 | Right | Left |
| Back plate AR-638 | 3.534 | 0 | 1.801 | Right | Left |
| Guard AR-639 | 3.800 | −150 | 1.346 | Right | Left |

"Slides out 80": the boss runs on two Ø12 rods along the arm, so the clamp clears its part forward before it draws back.

**A stem drawn back needs room behind it.** The arm is 60 wide and the stems come 208 to 537 out, which two stages in a boss can't do. Each stem is now three stages in a steel sleeve Ø46: Ø41.5, Ø36.5 and the Ø32 rod. The sleeve stands out on the arm's far side, 72 for the back plate to 170 for the socket bar. The guard's stem is one Ø32 rod that slides out behind by 208: a sleeve there would touch the bridge's handle.

**No stem may turn.** Each three-stage stem has a splined rod inside its tubes; it doesn't show. The guard's rod has a flat along its top, 14 from the axis, and a key 14 wide in its bush. 200 N at one clamp press the key with 27 MPa.

**Ribs and air:** two ribs above and two below tie each arm to its carriage. A valve block sits on the arm's outer face, f 3.085–3.145, and one hose above and one below the windows feed the stems that stand still. The two that slide are fed through their rods.

**How each clamp opens.** Wrist plate, socket bar, rail, back plate and guard: one jaw is fixed, the other opens 4 by a short cylinder in the clamp's body. Wrist plate: the jaw away from the mast. Socket bar, rail and back plate: the jaw towards the hand's middle. Guard: the jaw towards the mast, on both clamps. On the wrist plate's and the guard's clamps the open jaw stands free of the body, on two Ø8 guide pins. The liner's two jaws open 35 each, on crossheads at the ends of their stems, so the stems stay in their bosses. The tray's outer wall is 147 wide, not 234: it turns 90° down between its two stems, about a pin at x 0.371 and 6 below the tray's floor.

**The chain** is one loop inside the leg, over the motor's wheel on top and a small one at the foot, with the weight in its back run. A lug 12 thick on the carriage reaches through the slot and holds both its ends with two M5. The arm's hoses and wires run beside the chain.

**What moves it:** a worm gear motor turns the chain wheel at the top of the front leg. The weight in the leg balances the arm. **What locks it:** the worm can't be driven backwards. Both arms wait at 2.255, above the back plate's way in and below the bridge's trucks.

**The rail's clamp moved from the front post to the side arm.** With all four rail clamps on the post, its head was 720 wide. Pushed aside, it stood in the way of the fingers.

## Front post

| Piece | Section, place |
| --- | --- |
| Post, dark | Box 100 × 80 × 6, f 4.25–4.33, up to 1.72 |
| Saddle, dark | 160 × 120 × 20. Bears on the casting from f 4.23 to 4.31 |
| T-bolts | Four M12 at f 4.262, 40 apart, heads 23 × 36 × 10. Disc springs squeeze each with 8.2 kN, 1.32 times the 6.2 it needs. Shank 97 MPa; the slot's two cast lips are pressed with 26 and bent with 20, of 120 |
| Crossbar, amber | 320 × 40 × 100 at 1.146–1.246 |
| Two rail clamps AR-626 | Stems Ø40 at ±0.080 off the post's middle, height 1.196. One holds, its twin stays back |
| Four plugs AR-628 | Stems Ø40 on the post's middle, 0.776, 1.056, 1.336, 1.616 |
| Two noses in each plug | Ø10 rods 15 either side of the middle, 45 up. The wire hole takes one. The block pushes the other 52 back into the plug |

It works at x 0.06 for the left hand and −0.06 for the right, and stands aside at 0.68 or −0.68, the end of its slot. At 0.49 it hid the finger's foot from the player and struck AR-563 as the bench rolled out.

| Operation | Hand action | Target and release |
| --- | --- | --- |
| After palm 10, before the socket bar | Hold the grip on the front post and push it aside. Holding the grip eases the springs and lifts the pin | The grip glows, and a ghost of the post at 0.68 (−0.68). Let go there: the pin drops in and the ghost turns green. Between places it springs shut and stays put |
| Hand finished, bench back at its place | Same grip, push it to the palm's place for the next hand | The same, ghost at −0.06 (0.06) |

## What moves by itself, and when

Page numbers are the palm's. "Sits" means the part is in its shoes. Lets go: when the page's last screw is tight, the clamp opens first, then the shoes sink.

| Page | Holder | Comes | Holds | Lets go |
| --- | --- | --- | --- | --- |
| 1 Wrist plate | Two shoes rise and ride out | Page opens | From the hand to home | Last wrist screw |
| | Side clamp | Plate sits | | First |
| 2 Heel post | Pins and blocks rise | Page opens | From 200 below | Last heel screw |
| 3 Thumb post | Lift rises through the window | Page opens | From 240 above its seat, through page 4's first two screws | Fourth post screw, page 4 |
| 4 Bracket | Tray comes in, catch springs shut | Fourth post screw | At once | Last bracket screw |
| 5 Liner | Jaws and peg | Page opens | From the hand to home | Last liner screw |
| 7 Rails | Middle and outer shoe rise and ride out | Page opens | Through page 8 | Last rail screw, page 8 |
| | Clamps: front post and side arm | Each rail sits | Through page 8 | First |
| 9 Knuckle blocks | Four plugs come out, noses turn behind | Page opens | Through page 10 | Last block screw, page 10 |
| 12 Socket bar | Clamp | Page opens | From the hand to home | Its screws |
| 17 Guard | Upright bar with two clamps | Page opens | From the hand to home | Last guard screw |
| 19 Back plate | Two shoes rise | Page opens | On the four guide rods | Last back screw |
| | Top clamp | Plate sits | | First |

Pages 6, 11, 13 to 16 and 18 use no holder; 11 is at the workbench. The front post goes aside after page 10.

## What is proved, and what isn't

| Check | Says |
| --- | --- |
| `same_bench` | The waiting bench is the same for both hands, but for the front post's place |
| `palm_holds`, `one_way` | 50 N at any corner, 60 driven screws, 12 wrong ways, for each hand |
| `stages` | Every part, driver and holder in and out past the rest, for each hand |
| `slots_fit` | Every stem of both hands in a listed slot |
| `saddle` | 200 N on the post's top with four blocks on the plugs: the springs hold it down at least 1.3 times over. Bolt, its head and the slot's lips |

Both hands run through pages 1–13, their own four fingers and thumb, then 14–19. The rolling check includes the projecting ends from the side-arm specification and the lifting head's cords on both trips.

**Not proved:**

- The motors and soft cylinders are sized by hand, not checked for load.
- Walking past moving holders in play. The heel mat is at (1.40, 3.70) with both arms raised. For arms at work, see the [stem positions](#stems-in-the-players-way) and [floor check](hand_cart.md#empty-return-and-verification).

**Loads,** of 120 MPa and 2 mm:

| Piece | Load | MPa | mm |
| --- | --- | --- | --- |
| Slide, tube and rod | Half of AR-621 (24 kg) and 100 N along it at the shoe | 73 and 44 | 0.6 |
| Front bar | Half the lift and AR-623, 200 N on the lift's top, half of AR-621 | 25 | 0.2 |
| Bored bar | Half the lift and AR-623, 200 N on the lift's top | 44 | 1.0 |
| Side stems, worst AR-627 | Its whole weight and 50 N | 48 | 0.7 |
| Arm at the socket bar's window | AR-639's 30 kg and 200 N | 10 | 0.1 |
| Chain | Arm with heads, 37 kg, without its weight, and 200 N: 0.6 kN of 8.9 | – | – |

### Stems in the player's way

All that stands out past x 0.97 lower than 1.75 while an arm works on the player's side, with caps and clamp screws. Same places for both hands. `low_stems` in [lifting_head.py](lifting_head.py) finds each stand: the nearest one, body 0.26 all round, that is free at every height the arm works at. An arm works at 1.036, 1.346, 1.486 and 1.801 to 1.851 for the left hand, 1.176 and 1.240 to 1.300 for the right.

| Stem | f | Out to x | Off the arm's middle | Stand (x, f) |
| --- | --- | --- | --- | --- |
| Wrist plate | 3.083–3.149 | 1.036 | −223 to −157 | 1.29, 3.02 |
| Liner, first | 3.160–3.226 | 1.065 | −133 to −67 | 1.34, 3.12 |
| Socket bar, at work | 3.171–3.237 | 1.085 | ±33 | 1.35, 3.20 |
| Tray, first | 3.196–3.262 | 1.062 | +57 to +123 | 1.35, 3.23 |
| Liner, peg | 3.236–3.302 | 1.065 | −133 to −67 | 1.35, 3.27 |
| Socket bar, waiting | 3.251–3.317 | 1.085 | ±33 | 1.35, 3.28 |
| Tray, second | 3.381–3.447 | 1.062 | +57 to +123 | 1.33, 3.41 |
| Liner, second | 3.442–3.508 | 1.065 | −133 to −67 | 1.33, 3.47 |
| Back plate | 3.501–3.567 | 0.987 | ±33 | 1.31, 3.60 |
| Rail, at work | 3.671–3.737 | 1.036 | +127 to +193 | 1.31, 3.61 |
| Rail, waiting | 3.751–3.817 | 1.036 | +127 to +193 | 1.11, 4.08 |
| Guard's rod, waiting | 3.784–3.816 | 1.113 | −166 to −134 | 1.37, 3.74 |

**The table gives minimum body clearances only.** Place work markers at |x| 1.44 outside moving stems. Use (±1.30, 4.60) for block screws. Follow the [page routes](hand_cart.md#page-markers) around the glove stands. At 1.801 and 1.851 only the wrist plate's, the liner's and the guard's stems hang below 1.75.
