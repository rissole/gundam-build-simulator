# The mast: the arm's rig

**Status:** design, 2026-12-25. Not modelled, not in the game. The user chose it: "mast is great design!" ([direction](../../arms/direction.md), choice 2A). It serves both arms and replaces the arm
cassette, its rails and the right arm's stand. The arm's own numbers are in its [parts README](../../arms/parts/README.md); where the two differ, that file wins for the arm and this one for the rig.

**In short:** a bone lies on a cart. You close a head round its ball, haul a chain, and it swings up and hangs. From there everything is done close to the floor. At the end you haul it 7.8 m up, let the oil
down, and it sinks straight.

**Numbers:** [mast.py](mast.py) holds every solid and checks stands, reach, sight and moves with the player's real body (Ø0.52 × 1.7, eye 1.63, reach 2.35). Metres: **x** right as you look out along the forearm,
**f** forward from the column, **h** up, 0 on the floor under the ball; **B** is the ball's height, **t** a distance down the arm from the ball. The mast is the same on both sides but for its controls, so nothing
is turned over for the right arm.

![The mast, machine and controls](mast-machine.jpg)

## The machine

Slate `#5D6A78` stands still, yellow moves, black is held or touches the arm. It should look like the portal in the [painted hall](../workshop-look/README.md): thick box columns, a bolted crown.

| Part | Solid | Moves | Fixed to |
| --- | --- | --- | --- |
| **Foundation plate** | x −1.60..1.95, f −2.55..1.20, 0.02 proud, no step to trip on | – | Floor |
| **Two uprights** | Boxes 0.36 × 0.40, x ±0.34..0.70, f −1.80..−1.40, h 0.06..8.50 (1:23). Feet 0.74 × 0.76 × 0.04, six anchors each, two gussets outside. **None in front:** the cart runs there | – | Plate |
| **Rakers** | 0.20 × 0.18, from h 2.85 behind each upright to the floor at f −2.36 | – | Uprights, plate |
| **Five cross beams, crown** | Beams 0.26 deep behind the uprights at h 0.55, 2.25, 3.95, 5.65, 7.35, with end plates. Crown 1.60 × 0.64, h 8.50..8.68, two sheaves Ø0.40 on top. Top of all 8.86 | Sheaves turn | Uprights |
| **Rails and notches** | Steel rail 0.10 wide on each upright's front, h 0.45..8.36; beside it an ochre strip with a notch every 0.25 | – | Uprights |
| **Carriage** | Plate 1.32 × 1.30 × 0.12, four roller blocks, two safety dogs that click past the notches. Two fork arms, x ±0.54..0.70, 1.2 long, 0.86 deep at the plate and 0.25 at the head | B 0.99..7.80 | Rails |
| **Counterweight** | 0.52 × 0.26 × 1.50, between the uprights. It comes down as the arm goes up: that is why one person can lift it | Opposite to the carriage | Two leaf chains over the sheaves |
| **Head** | Yellow bell Ø0.92 over the ball, black liner, on two steel stubs Ø0.20 in the fork's ends, their axis through the ball's middle. A sprung pin locks it when it hangs upright | Tips 0..90° | Fork |
| **Jaws** | Two half rings, r 0.25..0.48, t 0.15..0.32, with black tongues that squeeze the neck at t 0.32..0.42. Hinged behind at (±0.16, −0.50), geared to each other, so they open like a book, 80° each. The same shape as the split ring that will hold the ball in the chest | 80° | Bell |
| **Jaw handle** | Kit `throw_handle`, bar 0.35 out, at (0.60, 0.30), 0.30 above the ball | 90° | Bell, right side |
| **Hoist** | Kit `chain_wheel` on a bevel box at (1.30, −1.24, 2.52), carried by a knee-braced arm from the right upright; its shaft goes through the upright to the leaf chains. The hand chain hangs to h 0.85 | – | Right upright |
| **Oil** | Tank and pump between the rakers; hoses in a floor duct to the buttons' post, and up a drag chain between the uprights to the fork, where two hoses with couplings hang on clips | – | Plate, carriage |
| **Oil buttons** | Kit `lift_buttons`, tipped 25° to you, on a post at (1.80, −1.15), h 0.95 | – | Plate |
| **Low step** | Deck 0.82 × 1.10, h 0.51, left of the column, two treads over a hidden ramp (kit rules), ochre rail outside | – | Plate |
| **Arm cart** | 0.88 × 2.25. Eleven rubber rollers, tops at h 0.74; a black pad at h 0.90 for the forearm; a neck prop that falls flat when the bone leaves it; push bar at h 1.02. Four castors | Rolls freely, brakes when let go | Floor |
| **Two gloves** | On kit posts at (±1.30, 4.05), h 0.92. The left arm uses the left glove, on its palm's side. Each has a hose loom to a floor duct | Fingers | Own feet |
| **On hooks on the uprights' sides** | Capstan bar Ø0.06 × 1.3; draw screw (kit hand wheel on a screw 1.5 long, back plate); tie bar | Carried | – |

**Floor:** 3.55 × 7.25 with the bent arm, 8.86 tall. The direction said about 3 × 6: the hand reaches 4.7 in front once it is on.

## Working heights

| B | For | Lands at |
| --- | --- | --- |
| **0.99** | The bone lying on the cart, head tipped forward | Ball at waist height |
| **3.00** | Motors, roll ring | Ring 1.26..1.42 |
| **4.50** | Lower bone to shells | Elbow axles 1.75 and 1.40, forearm and hand 1.20, shells 0.27 off the floor, upper shells 2.0..2.7 |
| **7.80** | Sinking straight, crane | Fist about 0.8 off the floor |

The direction's 4.2 is too low: the closed forearm shells would be 0.03 under the floor.

## The steps

![Eight moments](mast-steps.jpg)

Both arms alike. "Lit" is amber; "green" is the pose or thing that turns green. Bold controls are new.

| | Step | Control | Stand (x, f) | Lit | Green |
| --- | --- | --- | --- | --- | --- |
| 1 | Build the bone on the cart, in the cart's bay | Bolts | Round it | The page's parts | – |
| 2 | Roll the cart in: the ball goes into the open head | **Cart** | (0, 3.45), behind it | Push bar; ghost of the cart under the mast | Ball in the bell |
| 3 | Close the jaws | Two-handed handle, down | (1.45, 0.55) | Handle | Neck held, lamp on the handle |
| 4 | Haul the bone up. Its foot rolls in along the cart, slips off the last roller, and the bone swings upright: the head's pin clunks | Hand chain | (1.35, −0.40) | Chain; ghost of the head at 3.00 | Head at the ghost |
| 5 | Pull the cart away | **Cart** | (0, 2.85) | Push bar; its bay's floor marks | Cart in its bay |
| 6 | Pin the motors, bolt the ring on | By hand | Floor right and left; step for the rear | Part, then its place | Each part |
| 7 | **Walk the ring in:** 80° to its stop, 60° back to the middle, where a pin clicks | **Capstan bar** | (1.35, 0.85) to (−0.70, 1.45) | Bar on its hook; the ring's socket; then an arrow-shaped notch on the ring and its mark | Notch on the mark |
| 8 | Haul up to 4.50 | Hand chain | As 4 | As 4 | As 4 |
| 9 | Lower bone: eight bolts from below | By hand | (±1.25, 0.60) | As 6 | As 6 |
| 10 | Roll the forearm frame in, level, under the elbow | **Cart** | (0, 2.45) | Push bar; the elbow's two bores | Bores in line |
| 11 | Draw both axles home | Hand wheel, on the draw screw | (1.55, 0.40) | Axle, screw on its hook, axle's end | Each axle |
| 12 | Both rams, two oil couplings | By hand | (1.30, −0.15); step for the rear | As 6 | As 6 |
| 13 | **Up: the elbow moves for the first time** and lifts the forearm off the cart. Pull the cart away. Down: level again | Oil buttons, cart, oil buttons | (1.55, −0.35) | Up; push bar; Down | Forearm off its pad; cart in its bay; forearm level |
| 14 | Pull the valve tray down into the forearm | Lean, downwards | (1.20, 1.60), or (−1.20, 1.60) | Tray's side bar | Tray flush, five clicks |
| 15 | Cooler, wrist, palm, fingers, thumb | By hand | Either side | As 6 | As 6 |
| 16 | Forearm shells, then run the latches down | Latch runner | (±1.85, 1.60) | Shells; runner's grip | Each latch |
| 17 | Pin the tie bar to the cuff. **Close the fist round it** | By hand, then **glove** | (∓1.75, 4.85) | Tie bar on its hook, two holes; then the glove | Fist round the bar |
| 18 | Upper shells | Bolts | (±1.45, 0.35), front, step | As 6 | As 6 |
| 19 | Haul the arm to the top | Hand chain | As 4 | Chain; ghost of the head at 7.80 | As 4 |
| 20 | Let the oil down: it sinks straight, the elbow's pin clicks | Oil Down | As 13 | Down | Arm straight |
| 21 | Ride the crane up, take the arm with the tongs, open the jaws | Crane ride, then the two-handed handle, up | Crane's deck, 2.7 from the ball | As the crane does today; then the handle | Jaws open |

**Rhythm:** no two neighbours share a control and there is no lever. Most used: chain and cart, three trips each, never next to each other. 7, 13 and 17 are the moments to remember; 4 and 20 are the big moves.

**What is new against the approved list:** the cart brings the bone too, so nobody carries it; the lower bone goes on after the second haul, because its bolts are seen from below; the shells go on before the fist
closes, because the tie bar pins into their cuff; the jaws are opened from the crane's deck, 8 m up, with the handle you closed at the start.

## The controls

| | Cart | Two-handed handle | Hand chain | **Capstan bar** (`capstan`) | Hand wheel | Oil buttons | Lean | Latch runner | **Glove** (`glove`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Hands** | Hold E, walk. As the parts trolley | Hold E, pull the mouse down | Hold E, S hauls, W runs back | Hold E and walk: W pushes on, S draws back. Mouse looks | Circle the mouse | Press, watch | Hold E, W puts your weight on it | Hold E, pull along | Hold E: your hand goes in. Mouse down closes, up opens |
| **You see** | The load on the cart, the head ahead | The jaws, half a metre away | The arm rise, the counterweight sink past it | The ring turning under your bar | The axle's shiny end go in | The whole forearm | The tray sink between the forearm's cheeks | Latch by latch | The robot's hand, 1.4 away, copying each finger |
| **Speed** | Walking, 1.4 m/s loaded | Snaps over at half throw | 0.5 m/s, eased at the ends: 4, 3 and 7 s | 0.5 m/s gritty, up to 0.9 as it frees | 4 turns an axle | Up 2 s; sinking straight 8 s | 0.35 quick, 0.20 stiff, last 0.05 snaps | As the kit | Follows your hand; fingers one after another, little finger first, thumb last |
| **Why it feels good** | A ton rolls because you push | It kicks over by itself | Clack, clack past the notches; the weight comes to meet you | Your legs do it. Grinding turns to a silky hum | It gets tighter and rings home | Hydraulic: you gave an order to a giant | Your weight does it | Four snaps, each higher | Your fist is his fist |
| **Let go half way** | Stands, braked | Springs back | Sinks 20 mm onto the next notch, clunk | Stays. Take it again from either side | Stays | Runs to its stop; either button halts it | Stays | Latches over stay over | The robot's fingers stay as they are |
| **Walk off** | Stands where it is; a step that needs its place says so | – | As let go | As let go | As let go | Halts when you are 8 m away | As let go | – | As let go |
| **Saved** | Place | Open or shut | Height | Angle | Depth | Angle, halted | Depth | Which are over | How far each finger is shut |

- **The chain's stops:** it stops by itself at each working height; the next pull goes on. It won't pass a height whose work isn't done (see the refusals).
- **The cart is caught** by two flared strips on the foundation: from 1.2 m out it runs straight. It can't be driven in backwards.
- **Capstan:** the ring arrives against its outward stop. Turned to the middle it is the only way its eight lower holes face the lower bone, so the step can't be skipped. The roll motor goes in later: nothing else could turn it.
- **Glove:** it works as soon as the fingers are plugged in and the oil is on, with nothing to hold: playing with it is welcome. The step is done when the fist has the bar. Once the crane has the arm it does nothing.
- **Jaws under load:** the arm's weight holds them shut. Only when the tongs carry it does the handle move.
- **Lamps:** one on the jaw handle, one on the buttons, one at the chain; green when home, red when held up.
- **Taking it apart** runs the same steps backwards. Straight arm down to 4.50: Up first, then the chain.

## What it says when it won't

Only on the control you aim at. Kit rule: a control is named only while it can move.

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
| Something in the way of the oil, chain or cart | Names it: "Move the parts trolley off the mast." |

## How the arm leaves

1. The crane's **tongs** come down over the head, open; they close under two lugs on the bone (t 0.78..0.86, front and rear). Their legs hang at f ±0.68, where today's crane lines pass the chest. Two more lines take the
   tie bar's ends.
2. The crane takes the weight. You open the jaws from its deck.
3. The arm drops 0.50 out of the bell, straight down (its ball needs 0.45), the oil couplings pull apart with a hiss and spring back to their clips, then it goes 1 m forward and up.
4. At the robot everything is as in the [direction](../../arms/direction.md), steps 16 to 20: tilt to 15°, Dock button. Then two ring pins free the tie bar; you draw it out of the closed fist and hang it on the crane, which takes it home.

Closed round the bar the arm is 0.35 shorter than with an open hand, which helps over the bay towers.

## Where it stands

![Both spots from above](mast-place.jpg)

The Workshop decides. Both spots are in staging, where today's arm things leave. The mast looks at the hall's aisle (f is +z), so hall x = cx − x, z = cz + f. The crane's deck and the gaps were worked out from today's layout, not run through its zone check.

| | **East, by the benches (my pick)** | West, by the shelves |
| --- | --- | --- |
| Ball over | (23.4, −6.25), today's right arm store, so the crane reaches it | (15.2, −6.25), today's arm cassette |
| Takes | x 21.45..25.00, z −8.80..−1.55 | x 13.25..16.80, z −8.80..−1.55 |
| Gaps | 0.75 to the right foot's store, 0.85 to the east wall, 0.05 to the back wall | 1.05 to the parts hall, 2.5 to the right foot's store |
| Cart's bay | Across its front, x 22.3..24.6, z −0.75..0.15 | Beside it, x 17.6..18.6 |
| For | Benches 1 to 4 are 3 to 8 m away. Leaves x 12.6..19.2 for the arm's own shelves, joined to the parts hall ([plan](../handoff/swarm/F6-storage.md): 26 columns) | More room round it |
| Against | Tight beside the right foot's store until that goes | Takes the place meant for the shelves |
| Crane | Straight up from 7.8; its deck hangs at x 19.5..21.0, 5.7 up, over the right foot's store (1.05 tall). Today's cassette lane then takes the arm to the robot | The same lane |

**Goes:** the arm cassette with its rails, pedestals, six clamps and floor pads in the Limb Bay; the right arm store; the crane trips `cassette` and `right_arm_store`; `arm_cassette.gd` and its tests.
**Stays:** the crane's last approach, the 15° lock, the restraints on the elbow; new pickup points for `left_arm` and `right_arm`, both from the mast.

## Agreed with the arm

Taken into the [parts README](../../arms/parts/README.md): ball and neck, two lugs under the tongs, heights, the spine's flat and the bone's rear face for the cart, ring sockets at 70 and 250°, bored axles, the tray's
side bars, the tie bar with its cuff holes, breakaway couplings. **Open:** the front rod stands at f +0.95 to clear the thumb until the hand's builder has the number; the rear motor's room beside the rear lug (0.03 here).
**Asked:** the forearm shells' latches on the front **outer** corner, since the front edge itself is 2.1 up when bent; the elbow bends to 100° on the mast, not 90, to leave the cart.

## Checked, and not

`python3 design/game/rig-redesign/mast.py`: 27 stands, all within 1.7 of the eye but the crane deck's 2.17, every part and load in sight, looking up 49° at most. Tightest: tongs to the rear motor 0.03, jaws to the fork 0.03,
tongs' legs to the jaws 0.06, elbow over the cart 0.08, standing room in front of the upper shells 0.02.

**Not proven:** any control's feel; strength; hoses; the shells' own swing; the arm as really modelled (these are blocks); the tongs past the chest's bridge; the flight; the right foot's trip beside the east spot.
