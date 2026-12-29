# Lifting head on the hand bench

Takes the finished thumb (138 kg) from the player's hands behind the fingers, lifts it over them and sets it down on the palm. It hangs on the bench's bridge. Solids and checks: [lifting_head.py](lifting_head.py), used by [hand_cart.py](hand_cart.py). One head serves both hands; nothing on it changes over.

**How it works.** It is a small air hoist with a grab.
1. Four upright rods and two hollow legs slide up and down through a gearbox on the bridge. One plate ties their tops.
2. Two of the rods are screws. An air motor turns their nuts, so the screws climb and take everything with them.
3. Each rod ends in a pilot, two jaws on a wedge. Two pilots click into the thumb's flange and hang on: the weight pulls the jaws down the wedge and tighter.
4. Each leg ends in a shoe. Both shoes carry the fingertip side, because the thumb's weight sits far in front of its flange.
5. One grip handle turns both legs a quarter, which swings the shoes away, and draws all jaws in on the second half of the turn.

Places are mast metres (x, height); `b` is f from the middle of the bridge's beam, in mm. Beam at f 3.304 over the palm, 4.330 at the rear stop. **Heights are for the thumb seated on the palm.** Low is 626 less, high is 350 more, empty top 450 more. Sizes in mm. Both sides are alike unless said.

## Pieces that rise

| Piece | Colour | Section and place | Moves on, driven by, stopped by | Held to its neighbour |
| --- | --- | --- | --- | --- |
| Screws, 2 | Bright | Tr24 × 5, bored Ø7, at x -0.205, b ±105, height 1.707–3.500 | Up and down in two nuts. They don't turn | Shoulder and M20 nut in the head plate |
| Guide rods, 2 | Bright, smooth | Ø24, bored Ø7, at x +0.205, b ±105, same height | In two long bushes | Same |
| Pilots, 4 | Bronze jaws, bright wedge | Two jaws 25.5 long, foot at height 1.680. Outside ground to Ø13.2, a flat 8.8 apart on each side, so an idle one clears the flange by 0.6 | Each jaw moves 0.6, along f only. Its wedge slopes 1 in 30: 18 of height shuts it | Hang on the pull rod in a T-slot |
| Pull rods, 4 | Bright | Ø6 through the rod, cap Ø22 × 8 at height 3.512 | A 60 N spring in the rod's top pushes it down, jaws out. A ramp lifts the cap 18, jaws in | Cap on an M6 thread and pin |
| Legs, 2 | Bright | Tube Ø76 × 8 at x ±0.285, b +650, height 1.774–3.530 | Up and down in long bushes, and a quarter turn | Collar Ø86 × 12 on the head plate, ring under it |
| Shoes, 2 | Amber, nylon top | Arm 56 wide from the leg in to x ±0.012, top at height 1.794. 20 thick under the thumb, 50 thick from the leg to x ±0.195, all of the step on top. Don't bring the step further in: a wide part of the thumb passes there | Turn with the legs, back away from the palm | Welded to the leg |
| Leg levers, 2 | Bright | 66 long, 18 × 12, on the leg over the head plate, a slot in the end | The slide's tongue turns them | Key and clamp screw |
| Head plate | Amber | Welded box 80 deep, height 3.420–3.500. Two bars x ±0.203 to ±0.288 from b -140 to +610, two cross bars at b ±80 to ±140, bosses Ø116 round the legs | – | Welded |
| Slide | Bright | One flat frame 12 thick on the plate. Side bars 30 wide at x ±0.205, a cross bar at b +300, a tongue beside each lever. Four ramps on it, 20 high | 85 along f on bronze strips. The right leg's lever pushes it, it turns the left leg and the trip rod | Four shoulder screws in slots |
| Foot bar | Amber | 34 to 37 wide, 30 deep, height 1.742–1.772. A U round the four rods' feet, open at the back | – | Clamped on the rods, one M8 each |
| Grip handle | Amber, black nylon grip | On the **right** leg for both hands. Hub Ø106 × 60 at height 1.984, bar 30 × 20, upright grip Ø36 × 170 hanging 300 from the leg, height 1.824–1.994. Points away from the palm when shut, out to the player when open | A quarter turn by hand, 156 N at most | Hub keyed and clamped on the leg |
| Squeeze lever | Black | Like the bridge's trigger: a flat lever 16 × 8 × 130 on the leg's side of the grip, 24 from it, leaning 9 degrees away | Squeezed 20 by the fingers, own spring back | Ø8 pin in a fork under the bar, 254 from the leg |
| Handle pin | Bright | Ø10 × 40 at 52 from the leg's middle, on a flat arm 20 × 8 over the leg's top. Drops 8 into one of two holes in the head plate, 90 degrees apart | Lifted 10. Squeeze lever → flat link 16 × 6 under the bar, 4.5 of way → crank inside the leg, arms 9 and 20 → Ø8 rod up the leg | Arm screwed on the rod's end |
| Trip rod | Bright | 16 square, x 0.150, b -105, from 1200 under the head plate's underside to its top | Rises with the plate. A 66 crank on top turns it a quarter with the handle | Ball ring in the head plate |

## Pieces that stay on the bridge

| Piece | Colour | Section and place | Moves on, driven by, stopped by | Held to its neighbour |
| --- | --- | --- | --- | --- |
| Gearbox | Amber, cast | Two halves round the beam, x ±0.295, b ±150, height 2.500–2.690 | – | Four M12 T-bolts in the beam's slots, six M10 through both halves |
| Nuts, 2 | Not seen | Bronze, 110 of thread, on two ball rings each | One roller chain runs round both, 19 teeth on each | In the gearbox |
| Gear case | Dark slate | x -0.315 to -0.135, b -240 to -150, height 2.625–2.690. Inside, 25 and 55 teeth, module 2.5 | – | Six M6 |
| Air motor | Dark slate | Vane motor Ø84 × 175 upright at x -0.263, b -187, height 2.690–2.865. 1,800 W at 6 bar | A spring brake inside shuts without air. The threads hold by themselves too | **Two M12 screws** through its flange |
| Guide bushes, 2 | Bright | Ø44, up to height 2.780, over the guide rods | – | Pressed in |
| Leg arms and tie | Amber | Boxes 60 × 80 × 6, height 2.510–2.590, from b +150 to +690; a tie the same across at b +650 | – | Cast flange, six M10 to the gearbox; tie welded |
| Leg bushes, 2 | Amber, bronze lined | Ø106 × 280, height 2.500–2.780 | – | Welded into the arms |
| Valve block | Dark slate | x 0.080–0.136, b -145 to -65, height 2.690–2.775. Under its lid a plate 4 thick with a square hole round the trip rod, at height 2.770. Three rollers 4 wide side by side press on the rod's flat at height 2.740 | – | Four M6 |

**Cords and air, all on the right handle's arm, x > 0.** The cords hang behind the push handle, so they never come as far forward as the side arms' stems.

| Piece | Colour | Section and place | Moves on, driven by, stopped by | Held to its neighbour |
| --- | --- | --- | --- | --- |
| Air block | Dark slate | Two halves round the arm, x 0.913–0.982, b +280 to +400, height 2.505–2.630. Holds the coil's end, the feeler and its valve | – | Four M6 pull the halves onto the arm. No hole in it |
| Cord bar | Dark slate | Aluminium 45 × 20, x 0.925–0.970, height 2.610–2.630, lying on the arm from b +280 to +910, 310 out behind the push handle | – | Two M8 down into the air block |
| Valve box | Dark slate | x 0.920–0.982, b +790 to +910, height 2.505–2.610, under the bar's end. Two lugs 24 × 8 hang 30 under it | – | Four M6 up into the bar |
| Rocker | Amber | Bar 112 × 15 × 14 on a Ø12 axle, height 2.487, b +850 | 15 degrees either way. Its rising end pushes one of two plungers up into the box; their springs level it again, which stops the head | Axle in the two lugs, a ring each end |
| Up cord | Black, Ø4 | From the rocker at b +900 | Pull 13, about 30 N | Knot plug in the rocker and in the grip |
| **Up grip** | Black nylon shaft, amber cone | Height 1.600–1.750. Shaft Ø28 × 80, disc Ø40 × 8 at its foot so a hand can't slip off. On top a **cone Ø64 at its base, 70 tall, point up** | – | On the cord |
| Down cord | Black, Ø4 | From the rocker at b +800 | Same | Same |
| **Down grip** | Same | Height 1.200–1.350. The up grip turned over: disc on top, shaft, then the **cone with its point down** | – | On the cord |
| Spacer | Bright | Rod Ø6 × 94 from the up grip's foot, eye Ø18 × 8, bored Ø9, round the down cord | The down cord slides through it | Screwed into the disc |
| Feeler | Bright, nylon nose | Rod Ø10 along f at x 0.832, height 2.575. An arm 20 × 20 carries it out of the air block at b +370. Nose Ø16. In its free state it reaches 8 past where the rear leg stands at the rear stop | The rear leg's front face pushes it in 8, against a spring | Slide rod Ø8 in the air block |
| Leg clamp | Dark slate | Round the right rear leg at height 2.400–2.460: 8 thick in front and behind, 20 at the sides for the screws. A tab on its front, x 0.845–0.905, up to 2.600, carries the hose's end. Outer side at x 0.865, 80 from the cords as they pass | – | Four M8. No hole in the leg |
| Coiled hose | Black | Hose Ø12, bore 8, 19 turns, Ø56 over all, x 0.847–0.903, middle at height 2.571. 250 long at the rear stop, 1,290 over the palm, where it may sag 100 | Stretched by the bridge | Screw fitting each end |
| Two hoses to the head, one to the valve box | Black | Ø14, one over the other: from the valve box along the arm's outer side (x 0.970–0.984) into the air block, on along its inner side, back along the beam at b +53, into the gearbox | – | P-clip every 200 |

## Which cord is which

As on an air hoist: **the grip is an arrow and points the way the head goes.** The upper one points up and hangs at eye height, the lower one points down and hangs at the waist. From 1.5 m each is 6 degrees tall, and one is wide on top where the other is narrow. No sign and no pointer; the drafted pointer is dropped, since the head's own movement already says it. The game lights only the grip that is wanted.

**They can't knock into each other.** The spacer holds the down cord 100 from the up grip. The down grip hangs 250 under the spacer's eye and can't come up to the upper one. So they swing as a pair. When the bridge runs into its front stop they swing on towards the hand on the push handle: the lower cord stops 33 short of it.

**Nothing near the hand.** With both side arms waiting, over the bridge's whole way, the head at any height and either hand on the bench, there are at least 40 mm free round everything held and 15 mm round everything else that moves. `beside_stems` in [lifting_head.py](lifting_head.py) reads the arms' rooms from `models/rigs/hand-bench/spec_palm.json`. It refuses the cords at b +340 and the guard's stem on the middle of its bar.

## The stops

The head knows its height and whether the shoes are shut from the trip rod alone. Shut, one flat of the rod faces the rollers; open, the next one does: the flat that faced the palm. Each flat has three grooves 4 wide and 3 deep, 5 apart. **A roller in its groove lets the head move; where the groove ends, the roller is pushed out and the head stops.** Measured down from the head plate's underside:

| Groove | Handle shut | Handle open | Stops the head |
| --- | --- | --- | --- |
| 1, up | 30 to 1,030 | 30 to 1,130 | High with the thumb; empty top |
| 2, down to the seat | 680 to 1,170 | 680 to 1,170 | On the palm. The pushed-in feeler passes it by, so only at the rear stop may the head go on down |
| 3, down to the low place | 54 to 1,170 | 680 to 1,170 | Low, behind the fingers |

**The handle turns only on the palm and at the empty top.** There the rod has a round neck Ø16, 12 long, in the square hole: middles at 650 and 1,100 under the plate. Anywhere else its corners block the turn. Refusal: "Set the thumb down first", or "Raise the head to the top".

On the palm the head runs on 0.8 after the flange touches. That takes the load off the jaws, so the ramps only lift four springs.

## Steps

**One stand does most of it: beside the bench, x 1.30, f 4.65.** From there the player pushes the bridge its whole way without walking, and the cords pass 60 in front of him. For the grip handle he steps in to x 1.24, with the bridge standing still. The glove post stands between that place and the mat; he walks round its outer side. Everything is at x > 0 or behind the bench, for either hand. Outer side of the thumb: x -0.205 for the left hand, +0.205 for the right.

| Step | Glows to be fetched | Glows as place or control | Hand | Turns green | Stands (x, f) |
| --- | --- | --- | --- | --- | --- |
| 1 Head down | – | Down grip | Pull and hold; it stops by itself | Head at the low place | Beside |
| 2 Hang the thumb | Finished thumb on the workbench | Its ghost on the shoes and two pilots | Bring it over the push bar base first, base hanging a little; lay the tip on the shoes, lift the base | Two pilots click, both shoes carry | Via (0, 5.95), then behind at f 5.66 |
| 3 Up | – | Up grip; ghost of the thumb, high | Pull and hold | Thumb on the ghost | Beside |
| 4 Open the four fingers | Crank | Each finger's root | Turn each root back seven turns and remove the crank | Finger straight | Outside the swing, see step 4 below |
| 5 Over the palm | – | Push handle; ghost of the thumb over the palm | Squeeze the trigger, push 1.03 | Track pins drop | Beside |
| 6 Down | – | Down grip; the pocket in the palm | Pull and hold | Flange on the palm | Beside |
| 7 Plug | Plug | Its socket, through the palm's open back | Push in | Plug in | Left 1.24, 2.85–3.00. Right 1.30, 4.30 until 250 mm out, then 1.30, 4.60 |
| 8 Two screws | Two M12 | The two free holes, inner side | Torque | Each screw tight | Mat side, 1.24, 2.8–3.6 |
| 9 Let go | – | Grip handle | Squeeze, pull round a quarter towards yourself | Shoes and pilots clear | Close: 1.24, 4.63 |
| 10 Empty head up | – | Up grip | Pull and hold | Head at the top | Beside |
| 11 Bridge back | – | Push handle | Squeeze, pull | Track pins drop at the rear stop | Beside |
| 12 Shoes ready again | – | Grip handle, 2.27–2.44 high | Squeeze, push round | Shoes shut | Behind, 0.50, 5.65 |
| 13 Last two screws | Two M12 | The outer two holes | Torque | Each screw tight | Mat side, 1.24, 2.8–3.6 |

**Where the player stands at each control.** Body 0.26 all round, both side arms waiting at 2.255.

| Control | Bridge | Stand (x, f) | From the shoulder, at most | From the eye |
| --- | --- | --- | --- | --- |
| Up grip | Rear stop, over the palm | Beside, 1.30, 4.65 | 0.72 | 0.68 |
| Down grip | Same | Beside | 0.66 | 0.72 |
| Push handle | Its whole way | Beside | 0.88 | 0.85 |
| Trigger | Its whole way | Beside | 0.83 | 0.80 |
| Grip handle | Over the palm | Close, 1.24, 4.63 | 1.14 | 1.06 |
| Squeeze lever | Over the palm | Close | 1.16 | 1.08 |
| Grip handle, shoes ready again | Rear stop | Behind, 0.50, 5.65 | 1.165 | 1.00 |

Over the palm the cords, push handle and trigger are also in view and in reach from the mat's place, 1.30, 3.75, with the mat there or not. The grip handle isn't.

**Step 4, right hand:** the opening fingers swing out to x 1.13 on the player's side, f 4.2–4.6. Mark the opposite side at (−1.30, 4.85) for the right hand and (+1.30, 4.85) for the left. Return behind the parked post at f 5.65 before working the bridge.

**Finger post first:** parked at x +0.62 for the left hand, -0.62 for the right. On the other side the right hand's fingers would hit its bar as they open.

## Checked, both hands

- **Sag:** head and beam's twist together, 1.86 of 2 for the left hand (1.27 + 0.59), 1.51 for the right (0.92 + 0.59), at the high place, where it is most. The sum is in the check. Swaying a tenth of the weight: 1.69 and 1.83 sideways.
- **Stress:** 46 of 120 MPa at most, in the right hand's shoe.
- **Hold:** 50 N at any corner, any way, with the sway: 2,228 N at most on one jaw or shoe, 4,000 allowed. One pilot with the shoes fails, and so do two pilots without shoes.
- **Drive:** 1,230 W of 1,800 at most, 976 in 12 s. The threads don't run back even with grease that rubs only 0.08.
- **Bench:** `prove` in [hand_cart_frame.py](hand_cart_frame.py) counts the head at its highest: 85 kg stay on the beam, 126 rise. The whole bench stands 9.1 times over at least, busiest wheel 8.6 kN, legs 1.9 of 2.
- **Ways:** hanging on (90 places), up, over the open fingers with 43 to spare, down, plug, drivers with 5 mm round the free pair, letting go, head up and back, last screws. Past arm, palm, fingers, frames, front post, side arms and the finger post. Tried with the plain post of `hand_cart_frame.py` and with the new, taller one, 2.22 high with its chain wheels.
- **Reach:** a hand is counted as there up to 1.17 from the shoulder (1.40 high), the most the finger post uses, and up to 1.20 from the eye, where [language.md](language.md) A2 holds a control. The arm itself isn't measured anywhere in the project. Figures under [Steps](#steps). Each control is seen from its stand, bridge at either end, with the arms' stems in the way.
- **Place:** nothing on the head needs a stand at x < 0.
- **Cords:** the bridge runs into its front stop at 0.31 m/s. The up grip swings 89 and stays 113 off a hand on the trigger; the down cord stays 33 off. The right hand's opening fingers reach f 4.6; the cords hang at 5.13 and 5.23 then.

## Not checked

- **The two far screws are seen, not reached.** From x 1.24 they are 1.4 away, past an arm's length: the last two for the left hand, the first two for the right. The game's tools work at 2.35. The hall gives no closer place.
- For the right plug, step back along the inside of the glove stand after the first 300 mm. The down cord cuts the sightline at (1.30, 4.35) with 250 mm left. Its way in starts on the hall's side, x -0.55, again seen and not reached.
- At the empty top the grip handle hangs 2.27 to 2.44 high. That is inside the figures above, but high for a real person. It can't hang lower: the left hand's finger post stands under it.
- Friction is assumed: 0.15 for grip, 0.10 for grease. Try on a sample.
- The sag sum ties the thumb sideways to the shoes. On the palm and high, that needs more than friction gives, so real sway may be larger.
- The jaws' click: the way in is checked with the jaws in, the hold with them out, nothing between.
- Slide, ramps, trip rod's grooves, crank in the leg, valve box and hose are sized by hand. The hose's sag is a guess.
- **Air.** Nothing brings it to the right rear leg yet: a Ø12 hose is needed up to height 2.4.
- Look, feel and play.
