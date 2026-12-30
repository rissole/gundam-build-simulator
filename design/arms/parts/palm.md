# Palm

[Design and checks](palm.py) · [Parts](palm.csv) · [Exploded](palm-apart.jpg) · [Assembled](palm-together.jpg)

**112 pieces, 34 part numbers including AR-621 through AR-645, 19 pages, about 16 minutes and 432 kg.** Build the frame on the locked wrist, with the forearm horizontal and the ball at 4.50 m on the mast. The cart holds the heavy parts through their last screws. The heaviest loose plate weighs about 47 kg. The [fingers](finger.md) and [thumb](thumb.md) own their mounting screws and plugs.

Two posts carry the load from a pair of rails to the wrist. Each finger fits a separate block across both rails. Each square pocket takes the pull across the finger and four screws keep the foot seated. The thumb drive drops into the front post. A bevel under the thumb gives the tip room to sweep across the three heel pads.

## Build

**One control a page.** Fetched parts glow, then the place each goes to, then the control. Every part turns green in its seat. Screws use the driver as anywhere else.

| Page | Pieces | Control and what it does | Place that glows, and which way the part goes |
| --- | ---: | --- | --- |
| 1 Wrist plate | 9 | **Push bar.** Lean on it to slide the plate home over the feed. Eight M16 screws | Two slotted shoes and a side clamp. Corner cut off at the top rear |
| 2 Heel post | 5 | **Hand chain.** Lifts the post to the lip. Crouch: turn four driver rings underneath | Two blocks fill the post's window, a corner post fills its cut corner |
| 3 Thumb post | 8 | **Hand wheel.** Lowers the post onto the front lip. Push the bracket into its tray by hand | A peg in the round hole, a corner stop. Tray behind the post, open side out |
| 4 Grip liner | 7 | **Clamp handle.** Closes on both long edges. Six screws | Two clamps between the posts |
| 5 Palm pads | 3 | **Rubber mallet.** One knock seats each pad | Three pairs of stud holes |
| 6 Knuckle rails | 2 | **Push bar.** Slides both rails to the posts | A narrow shoe on the grip side, a wide one on the back |
| 7 Rail screws | 8 | **Long wrench** | Eight recessed holes |
| 8 Knuckle blocks | 4 | **T-handle,** one a block. Turn it to hook the block, push it home. Any order | A square plug with a small nose beside it for the wire hole |
| 9 Block screws | 16 | **Crank driver.** Winds each screw in | Four holes round each pocket |
| 10 Socket bar | 3 | **Slide handle.** Brings the bar in through the open back | One clamp with the bar's short leg above it |
| 11 Copper strips | 6 | **Your hands.** Drop in five strips, click on the end cap | Five grooves, open at the top |
| 12 Wrist wire | 7 | **Push tool.** Seats six sockets, then both ends of the wire | Six round holes |
| 13 Fingers and thumb | — | **Hand chain.** Sets each finger's height. [Their own pages](../../game/rig-redesign/hand_cart.md) hold the rest | The four square pockets and the thumb's pocket |
| 14 Finger wires | 5 | **Your hands.** Click a collar over each plug and push in the other end | One plug and its socket at a time |
| 15 First grip | — | **Control glove.** Close and open the unloaded hand | The glove |
| 16 Palm covers | 13 | **Short wrench.** Fit the heel cover from below, slide the thumb cover in from the open back, then seat the fold against the inner rail | Four, three and three M10×30 screws. Start one in each skin before letting go |
| 17 Knuckle guard | 7 | **Clamp handle.** Six screws into the back rail | Two clamps. Three legs point at the rail |
| 18 Spacer tubes | 4 | **Your hands.** Click each tube past the ball on its rod | Four guide rods |
| 19 Palm back plate | 5 | **Hand wheel.** Winds the plate down the rods, hard onto the tubes. Swap each rod for its screw | Four rods through the four holes. The cut corners face the wrist |

Only the six identical finger sockets come sealed. Each carries five spring contacts cast into an insulating sleeve. The player installs each strip, wire and terminal connection. On the second hand fit the four identical blocks in any order and use the first hand's wires as a guide.

## Interfaces and checks

The wrist supplies the Ø440 mm flange at t 5.80 with a Ø60 mm central passage and eight 30 mm deep M16 threads on radius 180 mm starting at 22.5°. Fit the 24 mm plate from the finger end before the posts. The supplied flange receives 26 mm of thread. The thumb uses the [four M12 centres and pocket](thumb.md#palm-and-mast). Keep the back open for the plug at f +0.155, then push it straight towards the base.

Bring each finger in with its root curled 90° and both other joints straight. Advance the supported digit 250 mm along the forearm. Insert the plug from the open back, passing the forward plug through the side window 55 mm below its wire line, then push towards the foot. The screws enter through the exposed back half of the foot. Open the fingers before lowering the thumb on its diagonal mandrels. Feed the socket bar in order from heel to thumb. The inner wire ends stay fixed when the knuckles turn.

The [hand cart](../../game/rig-redesign/hand_cart.md#what-the-cart-holds-the-hand-by) holds every part by plain faces and the blocks by the finger pockets. Add no pilot, foot or recess for it. With the four fingers and the thumb in place, all five leads and plugs pass the thumb's pocket through the open back.

Run `python3 design/arms/parts/palm.py draw`. Checks cover assembly order, all 70 screw seat and thread locations, driver access, 30 strip contacts, the four real fingers and thumb during insertion, socket access and sampled movement against the frame. The short rear finger needs the relieved heel post. The tie bar clears the palm. The wrist flange is a reserved mating shape.

**Still to check** with finished neighbours and equipment are wrist travel, flexible wire bends during connection, the cart letting go under load, moving palm supports and clearance to the glove controls. Verify both hands with real input, including refusal of an early back plate, visibility of the forward plug, first grip, bar engagement and reload before cover closure. No strength or electrical rating is implied.

The underside of AR-639 folds back to 326 mm. Its orange end walls stop just short of the plate. Fit the guard straight over the open fingers before the spacers. AR-638 now carries its own top and side returns. Slide the 146 mm shell over the wiring on the same four guides. The 23 mm face bevel fades to 2 mm at three seats. Two lower notches at t 6060 and 6380 let the shoes drop. The upper notch at 6230 lets the clamp lift. The four M12 heads still bear at e 575.

The [form study](hand-form.jpg) uses a solid 890 × 1130 × 700 palm and 170 mm plate. The finished plate gives up 24 mm to clear the post faces. Leave all five connections exposed through First grip. Remove the covers in reverse order for service.

## Left hand loads

Run `python3 -B models/arms/src/hand_bench.py` from the root with the local A11 branch available. Its bench calculation uses the A11 post and clamp definitions, the indexed volumes of the hand exports, kit densities, sampled weights for the remaining parts and sampled drawing centres. The 432 kg above is the kit's palm estimate before model hollowing.

The updated hand weighs about 1,092.8 kg. The A11 frame gives 9.1 times the tipping moment, 8.46 kN at the busiest foot and 52 MPa on the rail against 120. Leg movement rounds to 2.0 mm at a 2 mm limit. Peak clamp loads on AR-638 and AR-639 are 306 and 891 N respectively.

**Only load the closed fist.** Remove the load before opening the hand. The straight hand fails the wrist check. The closed fist at 0.824 m from the wrist ball needs 24.54 kN, 92.7 MPa at the lip and 22.1 kN per front screw. The straight hand at 1.102 m needs 32.83 kN, 124.0 MPa and 29.5 kN. See [jaw clearance](wram.md#straight-hand-load-for-am26) before any loaded trial. These are static estimates.
