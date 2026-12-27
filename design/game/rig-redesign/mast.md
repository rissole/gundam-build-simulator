# The mast: the arm's rig

**Status** Updated design of 27 December 2026. Not modelled, not in the game. The user chose it: "mast is great design!" ([direction](../../arms/direction.md), choice 2A). It serves both arms and replaces the arm
cassette, its rails and the right arm's stand. The arm's own numbers are in its [parts README](../../arms/parts/README.md); where the two differ, that file wins for the arm and this one for the rig.

**In short:** a bone lies on a cart. You close a head round its ball, haul a chain, and it swings up and hangs. From there everything is done close to the floor. At the end you haul it 7.8 m up, let the oil
down, and it sinks straight.

**Numbers:** [mast.py](mast.py) holds every solid and checks stands, reach, sight and moves with the player's real body (Ø0.52 × 1.7, eye 1.63, reach 2.35). Metres: **x** right as you look out along the forearm,
**f** forward from the column, **h** up, 0 on the floor under the ball; **B** is the ball's height, **t** a distance down the arm from the ball. The mast is fixed for both arms. Mirror the limb and the lifting tools in x. The chain, step, buttons, side yoke and rider stay on the same sides. Use the glove on the palm side.

The machine and sequence sketches predate the revised cart, jaw and glove geometry. Use the dimensions below for construction.

![Early study of mast and controls](mast-machine.jpg)

## The machine

Slate `#5D6A78` stands still, yellow moves, black is held or touches the arm. It should look like the portal in the [painted hall](../workshop-look/README.md): thick box columns, a bolted crown.

| Part | Solid | Moves | Fixed to |
| --- | --- | --- | --- |
| **Foundation plate** | x −1.66..1.95, f −1.80..1.20 and x ±1.02, f −2.55..−1.80, 0.02 proud, no step to trip on | – | Floor |
| **Two uprights** | Boxes 0.36 × 0.40, x ±0.34..0.70, f −1.80..−1.40, h 0.06..8.50 (1:23). Feet 0.74 × 0.76 × 0.04, six anchors each, two gussets outside. **None in front:** the cart runs there | – | Plate |
| **Rakers** | 0.20 × 0.18, from h 2.85 behind each upright to the floor at f −2.36 | – | Uprights, plate |
| **Five cross beams, crown** | Beams 0.26 deep behind the uprights at h 0.55, 2.25, 3.95, 5.65, 7.35, with end plates. Crown 1.60 × 0.64, h 8.50..8.68, two sheaves Ø0.40 on top. Top of all 8.86 | Sheaves turn | Uprights |
| **Rails and notches** | Steel rail 0.10 wide on each upright's front, h 0.45..8.36; beside it an ochre strip with a notch every 0.25 | – | Uprights |
| **Carriage** | Plate 1.32 × 1.30 × 0.12, four roller blocks, two safety dogs that click past the notches. Two fork arms, x ±0.54..0.70, 1.2 long, 0.86 deep at the plate and 0.25 at the head | B 0.99..7.80 | Rails |
| **Counterweight** | 0.52 × 0.26 × 1.50, centred at h = 8.60 − B between the uprights. It comes down as the arm goes up: that is why one person can lift it | Opposite to the carriage | Two leaf chains over the sheaves |
| **Head** | Yellow bell Ø0.92 over the ball, black liner, on two steel stubs Ø0.16 in the fork's ends, their axis through the ball's middle. A hoist cam meters the tip, then a sprung pin locks it upright | Tips 0..90° | Fork |
| **Jaws** | Two sectors to r 0.48, t 0.17..0.32. At t 0.17 the inner flats touch the Ø0.676 ball on a radius of 0.2921. At t 0.32..0.42 black tongues touch the Ø0.220 neck. Each sector runs from −60° to +90° off its outward axis towards the front. Relief behind the neck leaves room to open. Hinged behind at (±0.16, −0.50), geared to each other, so they open like a book, 80° each. | 80° | Bell |
| **Jaw handle** | Kit `throw_handle`, grip centre 0.33 from the pivot, at (0.60, 0.30), 0.30 above the ball | 90° | Bell, right side |
| **Hoist** | Kit `chain_wheel` on a bevel box at (1.30, −1.24, 2.52), carried by a knee-braced arm from the right upright; its shaft goes through the upright to the leaf chains. The hand chain hangs to h 0.85 | – | Right upright |
| **Oil** | Tank and pump between the rakers; hoses in a floor duct to the buttons' post, and up a drag chain between the uprights to the fork, where two hoses with couplings hang on clips | – | Plate, carriage |
| **Oil buttons** | Kit `lift_buttons`, tipped 25° to you, on a post at (1.80, −1.15), h 0.95 | – | Plate |
| **Low step** | Deck 0.82 × 1.15, h 0.51, left of the column. At x −1.66..−0.84, including the braces, the inner edge leaves room for the left fist, two treads over a hidden ramp (kit rules), ochre rail outside | – | Plate |
| **Arm cart** | 0.88 × 2.25. Low bed to h 0.22 with two removable trestles or one spine saddle, push bar at h 1.02. Four castors | Rolls freely, brakes when let go | Floor |
| **Two gloves** | On kit posts at (±1.55, 4.25), h 0.92. The left arm uses the left glove, on its palm's side. Each has a hose loom to a floor duct | Fingers | Own feet |
| **On hooks on the uprights' sides** | Capstan bar Ø0.06 × 1.1; draw screw (kit hand wheel on a screw 1.5 long, back plate); tie bar | Carried | – |

**Support changes.** The rig and cart are workshop equipment, with reusable inserts in the cart bay. Every piece of the arm still comes from the arm builds. The rear AR-169 lifting lug and AR-171 pauldron ear would cut through a full roller bed. A3 keeps its flat rear plate and flange. Use these seats from the end of the cart nearest the mast.

| Load | Cart end f | Contact along cart | x | Pad height |
| --- | --- | --- | --- | --- |
| AR-153 rear plate | +0.05 | 0.50..0.65 | ±0.060 | 0.84 |
| AR-159 foot flange | +0.05 | 1.49..1.54 | ±0.055 | 0.74 |
| Forearm spine, elbow at 90° | −0.45 | 1.65..1.95 | ±0.160 | 0.89645 |

The foot pad extends 10 mm either side of the flange in t. The cam keeps the bone horizontal to B 1.90. From there to B 2.95 the head follows 90° × (1 − 3u² + 2u³), u = (B − 1.90) / 1.05, then pins vertical. The lowest corner stays above the trestles. Releasing the chain brakes the cam with the carriage. On the second trip, the spine bears on its rear flat. At 100° the bottom of the spine flange clears the pad by 60 mm for withdrawal.

**Floor** The [approved direction](../../arms/direction.md) allowed 3.55 × 7.25. Reserve 3.65 × 7.25 for the revised design with the bent arm and both glove bases, 8.86 tall. The extra 100 mm accommodates the outer glove. The split plate ends at x −1.66. The outer glove base reaches −1.70.

## Working heights

| B | For | Lands at |
| --- | --- | --- |
| **0.99** | The bone lying on the cart, head tipped forward | Ball at waist height |
| **3.00** | Motors, roll ring | Ring 1.26..1.42 |
| **4.50** | Lower bone to shells | Elbow axles 1.75 and 1.40, forearm and hand 1.20, shells 0.27 off the floor, tie bar ends 0.10 clear, upper shells 2.0..2.7 |
| **7.80** | Sinking straight, crane | Closed fist about 0.8 off the floor |

Keep the elbow bent at 4.50 until all hand work is complete.

## The steps

![Eight moments](mast-steps.jpg)

Both arms alike. "Lit" is amber; "green" is the pose or thing that turns green. Bold controls are new.

| | Step | Control | Stand (x, f) | Lit | Green |
| --- | --- | --- | --- | --- | --- |
| 1 | Build the bone on its two cart trestles in the bay | Individual joints from the bone manual | Round it | Every part bin, then its own seat | Each ready slot |
| 2 | Roll the cart in: the ball goes into the open head | **Cart** | (0, 3.45), behind it | Push bar; ghost of the cart under the mast | Ball in the bell |
| 3 | Close the jaws | Two-handed handle, down | (1.50, 0.50) | Handle | Neck held, lamp on the handle |
| 4 | Haul the bone up. Both pads clear, then the head swings upright and the pin locks | Hand chain | (1.35, −0.40) | Chain; ghost of the head at 3.00 | Head at the ghost |
| 5 | Pull the cart away, exchange the trestles for the spine saddle in the bay | **Cart**, then grab each insert | (0, 2.85) | Push bar; its bay's floor marks, then insert and socket | Cart parked and each insert seated |
| 6 | Pin the motors, bolt the ring on | By hand | Floor right and left; step for the rear | Part, then its place | Each part |
| 7 | **Walk the ring in:** 80° to its stop, 60° back to the middle, where a pin clicks | **Capstan bar** | (1.35, 0.85) to (−0.72, 1.55) | Bar on its hook; the ring's socket; then an arrow-shaped notch on the ring and its mark | Notch on the mark |
| 8 | Return bar, fit roll drive, then haul to 4.50 | Grab, hand tools, chain | Either side, then as 4 | Hook, drive and seats, then chain and head ghost | Bar parked, drive retained, head home |
| 9 | Lower bone: eight bolts from below | By hand | (±1.25, 0.60) | As 6 | As 6 |
| 10 | Roll the forearm frame in, level, under the elbow | **Cart** | (0, 2.45) | Push bar; the elbow's two bores | Bores in line |
| 11 | Draw both axles home | Hand wheel, on the draw screw | (1.55, 0.40) | Axle, screw on its hook, axle's end | Each axle |
| 12 | Both rams, two oil couplings | By hand | (1.30, −0.15); step for the rear | As 6 | As 6 |
| 13 | **Up: the elbow moves for the first time** and lifts the forearm off the cart. Pull the cart away. Down: level again | Oil buttons, cart, oil buttons | (1.55, −0.35) | Up; push bar; Down | Forearm off its pad; cart in its bay; forearm level |
| 14 | Upper shells before the tray closes access | Bolts | (±1.45, 0.50), front, step | Shells and fasteners, then seats | Each part |
| 15 | Pull the valve tray down into the forearm | Lean down | (±1.20, 1.60) | Tray, guides, then side bar and final seat | Tray flush, five clicks |
| 16 | Cooler, wrist, palm, fingers, thumb | By hand | Either side | As 6 | As 6 |
| 17 | Swing the forearm shells shut, then pull the runner towards the wrist | Latch runner | (±1.65, 1.60) | Shells, seats, then runner and catches | Each latch |
| 18 | Pin the tie bar to the cuff. **Close the fist round it** | By hand, then **glove** | (∓1.72, 4.95) | Tie bar on its hook, pins and cuff holes, then glove and fist | Fist round the pinned bar |
| 19 | Haul the arm to the top | Hand chain | As 4 | Chain; ghost of the head at 7.80 | As 4 |
| 20 | Let the oil down: it sinks straight, the elbow's pin clicks | Oil Down | As 13 | Down | Arm straight |
| 21 | Take the arm with the crane and open the jaws | Crane ride, grip switch, then two-handed handle | West deck at (2.70, 0), h 5.68 | Pickup ghost, grip switch and four seats, then handle | Four seats loaded, then jaws open |

**Rhythm:** no two neighbours share a control and there is no lever. Most used: chain and cart, three trips each, never next to each other. 7, 13 and 18 are the moments to remember; 4 and 20 are the big moves.

**What is new against the approved list:** the cart brings the bone too, so nobody carries it; the lower bone goes on after the second haul, because its bolts are seen from below; the shells go on before the fist
closes, because the tie bar pins into their cuff; the jaws are opened from the crane's deck, 8 m up, with the handle you closed at the start.

## The controls

| | Cart | Two-handed handle | Hand chain | **Capstan bar** (`capstan`) | Hand wheel | Oil buttons | Lean | Latch runner | **Glove** (`glove`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Hands** | Hold E, walk. As the parts trolley | Hold E, pull the mouse down | Hold E, S hauls, W runs back | Hold E and walk: W pushes on, S draws back. Mouse looks | Circle the mouse | Press, watch | Hold E, W puts your weight on it | Hold E, pull towards the wrist | Hold E: your hand goes in. Mouse down closes, up opens |
| **You see** | The load on the cart, the head ahead | The jaws, half a metre away | The arm rise, the counterweight sink past it | The ring turning under your bar | The axle's shiny end go in | The whole forearm | The tray sink between the forearm's cheeks | Latch by latch | The robot's hand, 1.4 away, copying each finger |
| **Speed** | Walking, 1.4 m/s loaded | Snaps over at half throw | 0.5 m/s, eased at the ends: 4, 3 and 7 s | 0.5 m/s gritty, up to 0.9 as it frees | 4 turns an axle | Up 2 s; sinking straight 8 s | 0.35 quick, 0.20 stiff, last 0.05 snaps | As the kit | Follows your hand; fingers one after another, little finger first, thumb last |
| **Why it feels good** | A ton rolls because you push | It kicks over by itself | Clack, clack past the notches; the weight comes to meet you | Your legs do it. Grinding turns to a silky hum | It gets tighter and rings home | Hydraulic: you gave an order to a giant | Your weight does it | Four snaps rise in pitch | Your fist is his fist |
| **Let go half way** | Stands, braked | Springs back | Brake holds, dogs catch at notches | Stays. Take it again from either side | Stays | Runs to its stop; either button halts it | Stays | Closed latches stay shut | The robot's fingers stay as they are |
| **Walk off** | Stands where it is; a step that needs its place says so | – | As let go | As let go | As let go | Halts when you are 8 m away | As let go | – | As let go |
| **Saved** | Place | Open or shut | Height | Angle | Depth | Angle, halted | Depth | Which are over | How far each finger is shut |

- **The chain’s stops** it stops by itself at each working height; the next pull goes on. It won't pass a height whose work isn't done (see the refusals).
- **The cart is caught** by two flared strips on the foundation. They guide the final 1.3 m of the first trip and 1.8 m of the second. The stops engage only when the correct end is leading. Save the cart pose, fitted supports and detent. Fold the spare saddle or trestles into recesses inside the 0.22 m bed with flush tops. The transfer blocks travel until the inserts are secured or clear.
- **Capstan:** the ring arrives against its outward stop. Turned to the middle it is the only way its eight lower holes face the lower bone, so the step can't be skipped. Remove the bar after the centre pin engages. Cue the roll drive at the open cap and secure it before the next lift.
- **Latch runner** When the elbow is bent 90°, the four latches sit level at h 1.95 on the front outer bevel. Run the grip horizontally from elbow to wrist, 0.30 between catches.
- **Wrist** The approved direction calls for exercising the wrist on the mast. The current design tests access with the wrist straight. Its trial control and movement still need design and verification after wrist assembly, before the tie bar pins the hand.
- **Glove:** it works as soon as the fingers are plugged in and the oil is on, with nothing to hold: playing with it is welcome. The step is done when the fist has the bar. Once the crane has the arm it does nothing.
- **Jaws under load:** the arm's weight holds them shut. Only when the tongs carry it does the handle move.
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
| Cart away with the forearm on it | "Press Up to lift the forearm first." |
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
| Tie bar | The Ø100 mm ends shoulder against the inner seat faces at f +1.08 and −1.00. Each Ø70 mm spigot enters a matching blind socket 40 mm deep. Use a keyed, captive lock in each removable end seat. The two holders at f +0.95 and −0.80 connect to the cuff through individual Ø40 mm pins. |
| Ride | West of the shoulder for both pickups. Use world side [−1, 0, 0] with offset 2.70. The beam origin is 1.68 above the ball, so `deck_y` is −3.80. At pickup the deck centre is (21.00, 5.68, −4.78) in world x, height, z. |

1. Ride down with the crossarms stowed. At the pickup ghost, the grip switch extends the four arms with the toes retracted. Only when aligned do the toes slide under the lugs and the stays lower onto the bar. Energise the shoes at contact. Light each seat green under load. Load the yoke and lock the telescoping sections. Keep the jaw handle blocked until all four seats carry the arm.
2. Open the mast jaws from the deck. Hold the lift control for the guided departure. Lower the arm 0.50 straight down. The couplings part and return to the carriage clips. Go 1.85 forward to z −2.93 while still low, then rise upright to ball height 15. A shorter run would bring the tie bar up through the bell.
3. Travel west first to x 14.10 to clear the east crane column. Then travel to z 9.90, still upright. Keep both stays and both tongs loaded. Make the release and travel stops resumable at each completed transition and save the exact pose while halted. If interrupted, the crane retains the load.
4. The old upend point at (14.10, 9.90) ends the verified route. The right ride needs to change sides here before approaching the chest. Check the deck swing, 15° tilt, attachment to the existing approach and the four load paths through the chest bridge before accepting delivery.
5. At the robot follow the [direction](../../arms/direction.md), steps 16 to 20. After docking, secure the half rings and all four bolts before releasing the tongs. Use the motor buttons and pins. Release the two end seats and remove both cuff pins and holders before withdrawing the bare tie bar along its axis. Return the tools on the crane before the pauldron lift.

Closed round the bar the arm is 0.35 shorter than with an open hand, which helps over the bay towers.

## Where it stands

Workshop owns the final site. This proposal replaces the early sketches. Hall x = 23.70 − x and z = −4.78 + f. The base, fixtures and bent arm span hall x 21.75..25.40, z −7.33..−0.08. Reserve 8.86 high at the mast. The step ends at z −6.58, 20 mm clear of the crane column. Keep the rail and fasteners inside this edge. Check the actual column and floor lip before fabrication.

Reserve the loaded cart at (17.74, −1.465), bar towards the gantry. The cart control follows the parts trolley. Approach square to the mast. Flared guides take out at most 60 mm sideways as the cart advances. Two detents key the cart end to the fitted support set. Hand the measured aisle and cart paths to Workshop before allocating the remaining wall space.

**Replacement boundary** Retire the arm cassette and its rails, pedestals and six clamps, the right arm stand and both old pickup trips only after the two new loads fly. Keep the crane’s last approach, 15° lock and elbow restraints.

## Checks and next review

Run these two numerical design checks from the repository root.

- `python3 -B design/game/rig-redesign/mast.py` measures 27 representative positions per side, both load and control sight lines, standing room on the floor and step, capstan walk, contact and motion. The 54 sampled stands gave maximum reach 2.17 m and minimum free room 0.13 m. The cam sweep at 10 mm lift increments leaves 113 mm above the highest cart pad. The counterweight leaves 30 mm at the floor. Opening the jaws one degree at a time clears the sphere and neck with tangent contact closed. The swept toe box clears both the motor envelopes and the ears by at least 22 mm. The two spigots share the socket rims and floors. The grip check follows each toe, line and magnetic shoe through 21 positions on both hands. Socket locks and magnetic holding force still require engineering checks. Surface distances are estimates, capped at 100 mm.
- `python3 -B design/game/rig-redesign/mast_place.py` substitutes the mast, two gloves and loaded cart in the workshop zone check. At the revised bay the loaded cart clears the pallet rest by 0.90 m. Including the overhanging ball, the elbow width and the operator, the trip to the first detent takes 7.3 m of travel and 165° of turning. Both end stops were checked. The three planned openings at aisles 7, 8 and 9 gave routes 2.73, 2.72 and 1.39 m wide in the grid study. The swept load, deck and yoke check uses zone footprints and the workshop solids through the old upend point. At departure the fist clears the floor by 318 mm, the ball clears the head by 52 mm on the forward stroke and the tie clears it by 290 mm on the rise. The eastmost stowed section stays 400 mm off the wall.

Use [the A3 interfaces](../../arms/parts/README.md#for-the-mast-packet-a4) on main. Recheck against actual arm pieces as they arrive. In particular, seat the motor at its real twist, test the forearm latch swing and confirm the front tie rod at f +0.95 against the finished thumb. Check the tongs past the chest bridge, both final flights, rider sight and input on the real deck, the right foot’s trip, flexible oil lines and collision while the load is moving. Strength and feel remain open.

For integration, use real aimed input for each handoff. Check the cue for the insert recesses, each prepared build, every loose fastener and each working control from both sides. A part or machine target glows amber and turns green only when the press will work. Test a stop and reload during each guided move, blocked slots and recovery, and an unfastened machine return followed by refusal after retention. Verify that the second arm starts with the correct empty cart and mast. No game, render or player check was run for this design.
