# The mast: the arm's rig

**Status** Updated design of 27 December 2026, working place of 29 December ([below](#where-you-work-it)). [Twenty-nine models are built](../../../models/rigs/arm-mast/README.md); nothing is in the game. The user chose it: "mast is great design!" ([direction](../../arms/direction.md), choice 2A). It serves both arms and replaces the arm
cassette, its rails and the right arm's stand. The arm's own numbers are in its [parts README](../../arms/parts/README.md); where the two differ, that file wins for the arm and this one for the rig.

**In short:** a bone lies on a cart. You close a head round its ball, haul a chain, and it swings up and hangs. From there everything is done close to the floor. At the end you haul it 7.8 m up, let the oil
down, and it sinks straight.

**Numbers:** [mast.py](mast.py) uses early blocks to check stands, reach, sight and moves with the player's real body (Ø0.52 × 1.7, eye 1.63, reach 2.35). Metres: **x** right as you look out along the forearm,
**f** forward from the column, **h** up, 0 on the floor under the ball; **B** is the ball's height, **t** a distance down the arm from the ball. The mast is fixed for both arms. Mirror the limb and the lifting tools in x. The chain, step, buttons, side yoke and rider stay on the same sides. Use the glove on the palm side.

See the [assembled machine](../../../models/rigs/arm-mast/output/machine-sheet.jpg) and [motion views](../../../models/rigs/arm-mast/output/motion-sheet.jpg). The early machine and sequence sketches predate the revised cart, jaw and glove geometry. Use the dimensions below for construction.

![Early study of mast and controls](mast-machine.jpg)

## The machine

Slate `#5D6A78` stands still, yellow moves, black is held or touches the arm. It should look like the portal in the [painted hall](../workshop-look/README.md): thick box columns, a bolted crown.

| Part | Solid | Moves | Fixed to |
| --- | --- | --- | --- |
| **Foundation plate** | x −1.66..1.95, f −1.80..1.20 and x ±1.02, f −2.55..−1.80, 0.02 proud, no step to trip on | – | Floor |
| **Two uprights** | Boxes 0.36 × 0.40, x ±0.34..0.70, f −1.80..−1.40, h 0.06..8.50 (1:23). Feet 0.70 × 0.76 × 0.04, six anchors each, two gussets outside. **None in front:** the cart runs there | – | Plate |
| **Rakers** | 0.20 × 0.18, from h 2.85 behind each upright to the floor at f −2.36 | – | Uprights, plate |
| **Five cross beams, crown** | Beams 0.26 deep behind the uprights at h 0.55, 3.15, 4.55, 5.95, 7.35, with end plates; the rakers meet the uprights between the first two. Crown 1.60 × 0.64, h 8.50..8.68, two sheaves Ø0.40 on top. Top of all 8.86 | Sheaves turn | Uprights |
| **Rails and notches** | Steel T-rail 0.10 wide on each upright's front, its head standing off so that the carriage's shoes hold behind it, h 0.45..8.36; beside it an ochre strip with a notch every 0.25 | – | Uprights |
| **Carriage** | Plate 1.32 × 1.30 × 0.12, four roller blocks, two safety dogs that click past the notches. Two fork arms, x ±0.54..0.70, 1.2 long, 0.86 deep at the plate and 0.25 at the head | B 0.99..7.80 | Rails |
| **Counterweight** | 0.52 × 0.26 × 1.50, centred at h = 8.60 − B between the uprights. It comes down as the arm goes up: that is why one person can lift it | Opposite to the carriage | Two leaf chains over the sheaves |
| **Head** | Yellow bell Ø0.92 over the ball, black liner, on two steel stubs Ø0.16 in the fork's ends, their axis through the ball's middle. A round hydraulic turner on the left stub tips it as the carriage climbs, then a sprung pin locks it upright; the player only works the chain | Tips 0..90° | Fork |
| **Jaws** | Two sectors to r 0.48, t 0.17..0.32. At t 0.17 the inner flats touch the Ø0.676 ball on a radius of 0.2921. At t 0.32..0.42 black tongues touch the Ø0.220 neck. Each sector runs from −60° to +90° off its outward axis towards the front. Relief behind the neck leaves room to open. Hinged behind at (±0.16, −0.50), geared to each other, so they open like a book, 80° each. | 80° | Bell |
| **Jaw handle** | Kit `throw_handle`, grip centre 0.33 from the pivot, at (0.60, 0.30), mount 0.65 above the ball, pivot 0.73 above | 90° | Bell, right side |
| **Hoist** | Kit `chain_wheel`, on the outer end of a bevel box, its back at (1.446, −1.655, 2.52), axis along x, its hand chain in the plane x 1.746, carried by a knee-braced arm from the right upright; its shaft goes up inside the upright to the sheaves. The hand chain hangs to h 0.85 | – | Right upright |
| **Oil** | Tank and pump between the rakers; hoses in a floor duct to the buttons' post, and up a drag chain between the uprights to the fork, where two hoses with couplings hang on clips | – | Plate, carriage |
| **Oil buttons** | Kit `lift_buttons`, tipped 25° to you, on a post at (1.25, −0.92), joined to the right foot, h 0.885, turned to face (2.45, −2.00) | – | Plate |
| **Low step** | Deck 0.82 × 1.15, h 0.51, left of the column. At x −1.66..−0.84, including the braces, the inner edge leaves room for the left fist, two treads over a hidden ramp (kit rules), ochre rail outside | – | Plate |
| **Arm cart** | 0.88 across the wheels, 0.936 across the fittings. Low bed to h 0.22 with two removable trestles or linked V and heel posts. The bar pumps the lift and folds 0.77 beyond the bed. Leave the catcher off for the bone. Four castors | Rolls freely, brakes when let go | Floor |
| **Two gloves** | On stands at (±1.7075, 4.25), cradle 1.02 up. The left arm uses the left glove, on its palm's side. Sizes, motion and steps: [mast_glove.md](mast_glove.md) | Fingers, thumb | Own feet |
| **On hooks on the right upright** | From the front: tie bar, capstan bar Ø0.06 × 1.1 with its grip up, its foot at h 0.40 so that it lifts out under the wheel beside it, draw screw (kit hand wheel on a screw 1.29 long, nut plate) with its wheel up. [Brief](../../../models/rigs/arm-mast/brief-hooks.md) | Carried | – |

**Support changes.** The rig and cart are workshop equipment, with reusable inserts in the cart bay. Every piece of the arm still comes from the arm builds. The rear AR-169 lifting lug and AR-171 pauldron ear would cut through a full roller bed. A3 keeps its flat rear plate and flange. Use these seats from the end of the cart nearest the mast.

| Load | Cart end f | Contact along cart | x | Pad height |
| --- | --- | --- | --- | --- |
| AR-153 rear plate | +0.05 | 0.50..0.65 | ±0.060 | 0.84 |
| AR-159 foot flange | +0.05 | 1.49..1.54 | ±0.055 | 0.74 |
| Forearm spine, elbow at 90° | −0.446447 | 1.65..1.95 | ±0.140 | 0.89645 |

The foot pad extends 10 mm either side of the flange in t. The turner keeps the bone horizontal to B 1.90. From there to B 2.95 the head follows 90° × (1 − 3u² + 2u³), u = (B − 1.90) / 1.05, then pins vertical. The lowest corner stays above the trestles. Releasing the chain brakes the turner with the carriage. On the second trip, the spine bears on its rear flat. After the shoes take the drums at 90°, lower the posts and walk the cart out after the hand trial and caps.

**Floor** The [approved direction](../../arms/direction.md) allowed 3.55 × 7.25. Reserve 3.75 × 7.25 with both glove bases, 8.86 tall. The split plate ends at x −1.66. The two glove stands stand outside it since 29 December, 3.60 across the two feet, with the hand bench rolling between them.

## Working heights

| B | For | Lands at |
| --- | --- | --- |
| **0.99** | The bone lying on the cart, head tipped forward | Ball at waist height |
| **3.00** | Motors, roll ring | Ring 1.26..1.42 |
| **4.50** | Lower bone to shells | Elbow axles 1.75 and 1.40, forearm and hand 1.20, shells 0.27 off the floor, tie bar ends 0.10 clear, upper shells 2.0..2.7 |
| **7.80** | Sinking straight, crane | Closed fist about 0.8 off the floor |

At 4.50 complete the bare trial and powered bend first. Keep the elbow level through the hand build.

## The steps

![Eight moments](mast-steps.jpg)

Both arms alike. "Lit" is amber; "green" is the pose or thing that turns green. Bold controls are new.

| | Step | Control | Stand (x, f) | Lit | Green |
| --- | --- | --- | --- | --- | --- |
| 1 | Build the bone on its two cart trestles in the bay | Individual joints from the bone manual | Round it | Every part bin, then its own seat | Each ready slot |
| 2 | Roll the cart in: the ball goes into the open head | **Cart** | (0, 3.45), behind it | Push bar; ghost of the cart under the mast | Ball in the bell |
| 3 | Close and lock the jaws | Two-handed handle, down | (1.50, 0.50) | Handle | Hasp across, pin home, red hidden |
| 4 | Haul the bone up. Both pads clear, then the head swings upright and the pin locks | Hand chain | (2.45, −2.00) | Chain; ghost of the head at 3.00 | Head at the ghost |
| 5 | Pull the cart away, exchange the trestles for the V, heel and axle catcher in the bay | **Cart**, then grab each insert | (0, 2.85) | Push bar; its bay's floor marks, then insert and socket | Cart parked and each insert seated |
| 6 | Pin the motors, bolt the ring on | By hand | Floor right and left; step for the rear | Part, then its place | Each part |
| 7 | **Walk the ring in:** 80° to its stop, 60° back to the middle, where a pin clicks | **Capstan bar** | (1.35, 0.85) to (−0.72, 1.55) | Bar on its hook on the right upright; the ring's socket; then an arrow-shaped notch on the ring and its mark | Notch on the mark |
| 8 | Return bar, fit roll drive, then haul to 4.50 | Grab, hand tools, chain | Either side, then as 4 | Hook, drive and seats, then chain and head ghost | Bar parked, drive retained, head home |
| 9 | Lower bone: eight bolts from below | By hand | (±1.25, 0.60) | As 6 | As 6 |
| 10 | Walk the geared frame to the stop and pump 60 mm up the slope | Cart bar, six strokes | Behind the bar, then (0.45, 2.75) | Both gear marks | Marks aligned |
| 11 | Fit the catcher and draw each axle home. Fit washers, drums and nuts | Guided carry, wheel, pin spanner | (−1.20, 1.00), then (2.25, 0.38) | Catcher and draw screw | Threads even |
| 12 | Load both drum shoes. Lower posts, try 90°–70°–90°, fit caps, walk the cart out and lower to straight | [Hold and cart controls d–i](mast_cart.md) | Release at (1.30, 1.95), wheel at (1.65, 0.35) | Pins, wheel and forearm | Both shoes pinned straight |
| 13 | Pin both rams and connect oil. Once full and bearing, park both shoes. Test 100° and return to 90°. Return the empty cart and lift the heel | [Steps j–k](mast_cart.md) | Oil at (2.45, −2.00) | Pins, oil buttons, heel | Heel loaded |
| 14 | Upper shells before the tray closes access | Bolts | (±1.45, 0.50), front, step | Shells and fasteners, then seats | Each part |
| 15 | Pull the valve tray down into the forearm | Lean down | (±1.20, 1.60) | Tray, guides, then side bar and final seat | Tray flush, five clicks |
| 16 | Cooler, wrist, shell 12, both ram collars, cart out, then [hand bench](hand_cart.md) | By hand | Either side | As 6 | As 6 |
| 17 | Swing the forearm shells shut, then pull the runner towards the wrist | Latch runner | (±1.65, 1.60) | Shells, seats, then runner and catches | Each latch |
| 18 | Ready the thumb. Take the bar from the right hook and both holders from the left peg, outer first. Close each jaw and catch on its land. Pin each eye to the cuff with the matching ledge pin, long one forward. **Close the fist round it** | By hand, then **glove** | (∓2.18, 4.90) for the right and left arm, outside the stand | The glove first, to set the thumb ready ([its three uses](mast_glove.md)); tie bar on its hook, pins and cuff holes, then glove and fist | Fist round the pinned bar |
| 19 | Return both ram collars to their rests, then haul to the top | Collar grips, hand chain | As in [A8 m](mast_cart.md), then as 4 | Chain; ghost of the head at 7.80 | As 4 |
| 20 | Let the oil down: it sinks straight, the elbow's pin clicks | Oil Down | As 13 | Down | Arm straight |
| 20b | Push an end seat on to each end of the tie bar, now level at hip height | **Carry, then push it on** | Beside each end | Seat on its stub over the low step; then the bar's end | Pin up, no red |
| 21 | Take the arm with the crane and open the jaws | Crane ride, grip switch, then two-handed handle to unlock and open | West deck at (2.70, 0), h 5.68 | Pickup ghost, grip switch and four seats, then handle | Four seats loaded, red exposed, hasp folded, jaws open |

**Check the locks before lifting.** At each stop show the seated dogs or the brake on the chain lamp. At 3.00 also require the upright pin. Follow [A8](mast_cart.md) for cart hooks and shoe pins. At the cuff show the catch over each closed jaw and the pin heads against the eyes. Keep the grip switch blocked until both end-seat rings have snapped up. Never straighten a closed empty fist past the parked shoe. Require the bar and both cuff pins before hauling.

**What is new against the approved list:** the cart brings the bone too, so nobody carries it; the lower bone goes on after the second haul, because its bolts are seen from below; the shells go on before the fist
closes, because the tie bar pins into their cuff; the jaws are opened from the crane's deck, 5.68 m up, with the handle you closed at the start.

## Where you work it

**You work chain and oil buttons from one place, (2.45, −2.00), behind and right of the mast, facing the arm.** The first layout put the player between the arm and the controls: hauling, the head was 93° to the side; pressing Up, the forearm was behind the back. **Chosen by the user, 29 December.** Pictures: [first layout](mast-layout-today.jpg), [this one](mast-layout-proposed.jpg). `LAYOUTS` in [mast.py](mast.py) holds all three; `MAST_LAYOUT=front` or `behind` tests the others.

| | First layout | From behind, f −2.75 | **From the side: chosen** |
| --- | --- | --- | --- |
| Eye on the control, the moving joint is | 92 to 167° to the side | In the picture, but for the left arm's two button steps at its very edge | In the picture at every step, at most two thirds of the way to its edge |
| Hidden by the mast | Nothing | One upright and the fork stand before the arm in step 19 | Nothing |
| The elbow and the swing | – | End on | **From the side, where they show most** |
| Models | As built | The hoist arm mirrored, a new model | Finished models moved: the wheel goes on the outer end of its box, the post is turned |
| Room | Tightest stand 0.32 | Buttons 0.18 from the chain | Post at (1.25, −0.92), joined to the mast's right foot so that no gap is left between them |

- One chain strand hangs in front of the elbow's rams while you press; the forearm stays clear of it.
- In step 20 the fist starts overhead. It comes into the picture for the last 20° of the elbow. The button runs by itself, so you can look up.
- The buttons are 1.6 away on the floor, just right of the chain's front strand and behind it, lower and dark where the chain is bright. Straight ahead of the player, at f −2.00, they would be clearer of the chain, but then the elbow leaves the picture while you press (refused by `mast.py`). The capstan bar no longer stands beside them.
- A blank flange stays on the front of the hoist's box where the wheel was. The lamp moves to the upright's outer face at (0.70, −1.60, 2.80).

## The controls

| | Cart | Two-handed handle | Hand chain | **Capstan bar** (`capstan`) | Hand wheel | Oil buttons | Lean | Latch runner | **Glove** (`glove`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Hands** | Hold E, walk. As the parts trolley | Hold E, pull the mouse down | Hold E, S hauls, W runs back | Hold E and walk: W pushes on, S draws back. Mouse looks | Circle the mouse | Press, watch | Hold E, W puts your weight on it | Hold E, pull towards the wrist | Hold E: your hand goes in. Mouse down closes, up opens, sideways swings the thumb ([mast_glove.md](mast_glove.md)) |
| **You see** | The load on the cart, the head ahead | The jaws, half a metre away | The arm rise, the counterweight sink past it | The ring turning under your bar | The axle's shiny end go in | The whole forearm | The tray sink between the forearm's cheeks | Latch by latch | The robot's hand, 1.4 away, copying each finger |
| **Speed** | Walking, 1.4 m/s loaded | Snaps over at half throw | 0.5 m/s, eased at the ends: 4, 3 and 7 s | 0.5 m/s gritty, up to 0.9 as it frees | 4 turns an axle | Up 2 s; sinking straight 8 s | 0.35 quick, 0.20 stiff, last 0.05 snaps | As the kit | Follows your hand; fingers one after another, little finger first, thumb last |
| **Why it feels good** | A ton rolls because you push | It kicks over by itself | Clack, clack past the notches; the weight comes to meet you | Your legs do it. Grinding turns to a silky hum | It gets tighter and rings home | Hydraulic: you gave an order to a giant | Your weight does it | Four snaps rise in pitch | Your fist is his fist |
| **Let go half way** | Stands, braked | Springs back | Brake holds, dogs catch at notches | Stays. Take it again from either side | Stays | Runs to its stop; either button halts it | Stays | Closed latches stay shut | The robot's fingers stay as they are |
| **Walk off** | Stands where it is; a step that needs its place says so | – | As let go | As let go | As let go | Halts when you are 8 m away | As let go | – | As let go |
| **Saved** | Place | Open or shut | Height | Angle | Depth | Angle, halted | Depth | Which are over | How far each finger is shut |

- **The chain’s stops** it stops by itself at each working height; the next pull goes on. It won't pass a height whose work isn't done (see the refusals).
- **The cart is caught** by two flared strips on the foundation. They guide the final 1.3 m of the first trip and 1.8 m of the second. The stops engage only when the correct end is leading. Save the cart pose, fitted supports and detent. Exchange the trestles for the two posts in the bay. The transfer blocks travel until the inserts are secured or clear.
- **Capstan:** the ring arrives against its outward stop. Turned to the middle it is the only way its eight lower holes face the lower bone, so the step can't be skipped. Remove the bar after the centre pin engages. Cue the roll drive at the open cap and secure it before the next lift.
- **Latch runner** When the elbow is bent 90°, the four latches sit level at h 1.95 on the front outer bevel. Run the grip horizontally from elbow to wrist, 0.30 between catches.
- **Wrist** The approved direction calls for exercising the wrist on the mast. The current design tests access with the wrist straight. Its trial control and movement still need design and verification after wrist assembly, before the tie bar pins the hand.
- **Glove:** it works as soon as the fingers are plugged in and the oil is on, with nothing to hold: playing with it is welcome. The step is done when the fist has the bar. Once the crane has the arm it does nothing.
- **Jaws under load:** the arm's weight holds them shut. Only when the tongs carry it does the handle move. Use the same handle from the deck. Its opening stroke first draws the lock pin and folds the hasp before spreading the jaws. Closing reverses that order. Keep the handle lamp off until the pin seats. The player never has to reach across the bell to the far pin. Save the actual lock phase and block the chain on a partial closure.
- **Lamps:** one on the jaw handle, one on the buttons, one at the chain; green when home, red when held up.
- **Machine returns** preserve every fitted arm part. Before handoff a straight arm must bend with Up before descending to 4.50. Load limits prevent lowering the elbow below its work height. After the tongs engage, lock the hoist until the arm is away. Reset the empty mast for the opposite arm.

## What it says when it won't

Use the aimed control’s prompt or one short error toast if the control has lost focus. The following lines are design examples.

| Tried | Told |
| --- | --- |
| Chain up, jaws open | "Close the jaw handle first." |
| Chain up past 3.00 | "Bolt the roll ring on first.", or "Walk the roll ring to its mark first." |
| Chain up past 4.50 | "Close the fist round the tie bar first.", or "Bolt the upper arm shells on first." |
| Chain down with the arm straight | "Press Up to bend the elbow first." |
| Chain down onto the cart | "Pull the arm cart away first." |
| Cart in, mast at the wrong height | "Haul the chain to the lit height first." |
| Cart away with the forearm on it | "Release the cart posts." |
| Up before the oil is on | "Plug both oil hoses in first." |
| Down past level, low | "Haul the arm to the top first." |
| Capstan bar, cart in the way | "Pull the arm cart away first." |
| Jaw handle, no weight on the crane | "Take the arm with the crane first." |
| Jaw handle shut, no ball | "Roll the bone in first." |
| Latch runner, a shell missing | "Hang both forearm shells first." |
| Crane called, elbow bent | "Press Down to straighten the arm first." |
| Something in the way of the oil, chain or cart | Names it: "Move the parts trolley away from the mast." |

## How the arm leaves

**Pickup geometry.** A rigid C-shaped yoke hangs on the east side for both arms. The rear tong and the rear tie line must end below the jaw bracket. A line straight to the overhead beam would catch the bracket as the arm leaves. Dimensions below are relative to the ball. See `yoke()` in [mast.py](mast.py) for both hands.

| Member | Position and job |
| --- | --- |
| Beam and upright | Beam centreline f 0, h +1.50..+1.68. A rigid upright at x −1.35, 0.16 × 0.20, carries the low rail at h −0.60. A keyed connection at the hook resists roll. |
| Four crossarms | Three nested sections each. Stowed x −1.75..−0.88, t 0.56..0.66. The inner sections reach across under the forks after the crane stops. The shoulder arms are at f ±0.68 and the stays at f −1.05 and +1.13. Each member is 80 mm deep along f. |
| Tongs | Short legs e +0.115..+0.150, absolute f 0.64..0.72. The toes enter at t 0.87..0.93, travelling from absolute f 0.62 to 0.24. Take up the last 10 mm against the undersides of AR-169 for two 35 × 90 mm seats. The toes clear both AR-171 ears. |
| Stays | Pay down two Ø40 mm lines at e −0.24. Each ends in an 80 × 80 × 60 mm magnetic shoe. Its underside lands flat at t 6.76 on a 200 × 100 mm steel seat. De-energise the magnets and wind both lines in before the crossarms retract. |
| Tie bar | The Ø100 mm ends shoulder against the inner seat faces at f +1.08 and −1.00. Each Ø70 mm spigot enters a matching blind socket 40 mm deep. Each end seat [clicks on](#the-end-seats-lock). The two holders at f +0.95 and −0.80 connect to the cuff through individual Ø40 mm pins. |
| Ride | West of the shoulder for both pickups. Use world side [−1, 0, 0] with offset 2.70. The beam origin is 1.68 above the ball, so `deck_y` is −3.80. At pickup the deck centre is (21.00, 5.68, −4.78) in world x, height, z. |

1. Ride down with the crossarms stowed. At the pickup ghost, the grip switch extends the four arms with the toes retracted. Only when aligned do the toes slide under the lugs and the stays lower onto the bar. Energise the shoes at contact. Light each seat green under load. Load the yoke and lock the telescoping sections. Keep the jaw handle blocked until all four seats carry the arm.
2. Open the mast jaws from the deck. Hold the lift control for the guided departure. Lower the arm 0.50 straight down. The couplings part and return to the carriage clips. Go 1.85 forward to z −2.93 while still low, then rise upright to ball height 15. A shorter run would bring the tie bar up through the bell.
3. Travel west first to x 14.10 to clear the east crane column. Then travel to z 9.90, still upright. Keep both stays and both tongs loaded. Make the release and travel stops resumable at each completed transition and save the exact pose while halted. If interrupted, the crane retains the load.
4. The old upend point at (14.10, 9.90) ends the verified route. The right ride needs to change sides here before approaching the chest. Check the deck swing, 15° tilt, attachment to the existing approach and the four load paths through the chest bridge before accepting delivery.
5. At the robot follow the [direction](../../arms/direction.md), steps 16 to 20. After docking, secure the half rings and all four bolts before releasing the tongs. Use the motor buttons and pins. Release the two end seats and remove both cuff pins and holders before withdrawing the bare tie bar along its axis. Return the tools on the crane before the pauldron lift.

Closed round the bar the arm is 0.35 shorter than with an open hand, which helps over the bay towers.

## The end seats' lock

Two equal seats, one part number, for either end of the bar and either arm. **You push a seat on to the bar's end, and a spring pin clicks into it.**

- **When:** after step 20, before the crane. The arm hangs straight, so the bar lies level at h 0.94 and both ends stand at hip height. Before that nothing pulls on the seats, and the fist closes round a bare bar.
- **Seat:** its landing plate for the magnet on top, 200 × 100 × 20; under it a hub round the blind bore, Ø70 × 40, on two webs. A key 12 wide along the top of the spigot fits a slot in the bore, so the seat goes on one way up only.
- **Lock:** a spring pin Ø16 up through the underside of the hub, into a hole 10 deep near the middle of the spigot. The underside is the one face that is free at all four places: the magnet comes from above, the tools at the robot from the outer side and the end.
- **What you see:** the spigot's sloped end pushes the pin out by 10 mm, so its yellow ring drops and shows a red band. Fully home it snaps up, the red is gone, and the seat's lamp in the game turns green. One moving node, `Pin`: 0 shut, 0.010 down.
- **Off again at the robot:** pull the ring down, draw the seat 90 mm along the bar ([A6](mast_retention.md#recover-the-bar-under-support)).
- **Load:** the magnets pull upwards through the spigot, so the pin only stops the seat from sliding off.
- **Refused:** pin still showing red when the crane's grip closes: "Push the end seat on."

**Kept** on the left upright's outer face, over the low step: seats clicked on to two copies of the spigot, holders hung by their eyes, pins in a ledge above. Places: [brief](../../../models/rigs/arm-mast/brief-fix-3.md).

## Where it stands

Workshop owns the final site. This proposal replaces the early sketches. Hall x = 23.29 − x and z = −4.78 + f (29 December site). The base, fixtures and bent arm span hall x 21.34..25.09 (plate to opposite glove foot), z −7.33..−0.08. Reserve 8.86 high at the mast. The step ends at z −6.58, 20 mm clear of the crane column. Keep the rail and fasteners inside this edge. Check the actual column and floor lip before fabrication.

Reserve the loaded cart at (17.74, −1.465), bar towards the gantry. The cart control follows the parts trolley. Approach square to the mast. Flared guides take out at most 60 mm sideways as the cart advances. Two detents key the cart end to the fitted support set. Hand the measured aisle and cart paths to Workshop before allocating the remaining wall space.

**Replacement boundary** Retire the arm cassette and its rails, pedestals and six clamps, the right arm stand and both old pickup trips only after the two new loads fly. Keep the crane’s last approach, 15° lock and elbow restraints.

## Checks and next review

Run these two numerical design checks from the repository root.

- `python3 -B design/game/rig-redesign/mast.py` measures 27 representative positions per side, both load and control sight lines, the moving joint's place in the picture while the eye rests on chain or button (it refuses the first layout at all ten), standing room on the floor and step, capstan walk, contact and motion. The 54 sampled stands gave maximum reach 2.17 m and minimum free room 0.13 m. The tipping sweep at 10 mm lift increments leaves 113 mm above the highest cart pad. The counterweight leaves 30 mm at the floor. Opening the jaws one degree at a time clears the sphere and neck with tangent contact closed. The swept toe box clears both the motor envelopes and the ears by at least 22 mm. The two spigots share the socket rims and floors. The grip check follows each toe, line and magnetic shoe through 21 positions on both hands. `mast.py` still draws the rails, beams and hoist as plain blocks at their first places; the finished models and their numbers are in [models/rigs/arm-mast](../../../models/rigs/arm-mast/README.md). Socket locks and magnetic holding force still require engineering checks. Surface distances are estimates, capped at 100 mm.
- `python3 -B design/game/rig-redesign/mast_place.py` substitutes the mast, two gloves and loaded cart in the workshop zone check. At the revised bay the loaded cart clears the pallet rest by 0.90 m. Including the overhanging ball, the elbow width and the operator, the trip to the first detent takes 7.3 m of travel and 165° of turning. Both end stops were checked. The three planned openings at aisles 7, 8 and 9 gave routes 2.73, 2.72 and 1.39 m wide in the grid study. The swept load, deck and yoke check uses zone footprints and the workshop solids through the old upend point. At departure the fist clears the floor by 318 mm, the ball clears the head by 52 mm on the forward stroke and the tie clears it by 290 mm on the rise. The eastmost stowed section stays 400 mm off the wall.

Use [the A3 interfaces](../../arms/parts/README.md#for-the-mast-packet-a4) on main. Recheck against actual arm pieces as they arrive. In particular, seat the motor at its real twist, test the forearm latch swing and confirm the front tie rod at f +0.95 against the finished thumb. Check the tongs past the chest bridge, both final flights, rider sight and input on the real deck, the right foot’s trip, flexible oil lines and collision while the load is moving. Strength and feel remain open.

For integration, use real aimed input for each handoff. Check the cue for the insert recesses, each prepared build, every loose fastener and each working control from both sides. A part or machine target glows amber and turns green only when the press will work. Test a stop and reload during each guided move, blocked slots and recovery, and an unfastened machine return followed by refusal after retention. Verify that the second arm starts with the correct empty cart and mast. No game, render or player check was run for this design.
