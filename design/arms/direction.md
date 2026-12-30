# Left arm: how it is built (checkpoint 1)

**Status:** approved. **User, 2026-12-25: "Arm C+B, 1A, 2A / mast is great design!"** So: the great gauntlet's forearm and hand under the open shoulder ([sheets](../visual-design/arm-sheets.md)), the shoulder turns (1A), and the arm is built hanging from the mast (2A). Where a table below still compares options, the chosen one rules. The [part packets](parts/README.md) now have a [complete left build](parts/whole.md) and [sampled motion limits](parts/whole_fit.md). The mast build has yet to reach play. Mirroring waits for the left-arm playtest.

**In short:** you hang a bare arm bone from a mast and build downwards. The arm stays bent at the elbow, so the forearm, wrist and hand are built standing on the floor. You plug in the oil and watch the elbow move for the first time, put your hand in a glove and the robot's fist closes with yours. Then the crane carries the arm up into the chest.

## Two questions

### 1. Should the robot be able to raise its arms?

![Standing, hands on the head, or hauling a chain](arm-reach.jpg)

The robot fits its own head in a later set piece. With the shoulder as designed, its hands stop at chest height: the arm swings only 10 degrees forward.

| | **1A. The shoulder turns (recommended)** | **1B. It stays put** |
| --- | --- | --- |
| What you see | Both hands take the head by its sides and set it down | The head hangs from the broken crane; the robot hauls it down by a chain in front of its shoulder |
| New machine | One turning joint in each shoulder, about 110 pieces and 35 part numbers | None |
| Outline | Same as approved. From the front, only the pauldron's lower inner edge rises, by 0.3 m, over the joint | Same |
| What changes in the chest | The shoulder socket's box, below. No part already modelled | Nothing |
| What the robot can never do | – | Raise a hand above its chest or touch its face |

**Chosen: 1A.**

### 2. How is the arm held while you build it?

![Hanging from a mast, or lying on today's rig](arm-build.jpg)

| | **2A. Hanging from a mast (recommended)** | **2B. Lying on today's arm rig** |
| --- | --- | --- |
| Feels like | Building an arm: it hangs from its shoulder and the elbow works as soon as it is pinned | Building along a long table |
| Reach | From all sides. Most jobs are between knee and head height; the elbow rams' upper ends and the upper arm shells, up to 2.5 m, need a low step | The far side and underside need a way to roll it over |
| Trying it out | Elbow, wrist and fingers all move on the rig | The elbow has no room to bend |
| To the robot | Already upright | The crane has to stand 7.4 m of arm on end |
| Floor | 3.65 × 7.25 m with the arm bent, 8.86 m tall (revised from 3.55 m wide at concept) | 2 × 9 m, and a second stand for the right arm: [25 m²](../game/handoff/swarm/F3-space.md) and [nine shelf places](../game/workshop-reorganise-plan.md) that the workshop needs |
| Work to make | New mast; today's rig, its rails and the right arm's stand go | New supports for the thicker arm, and a roll ring |

**Chosen: 2A.**

## Numbers

Robot axes, metres: X out, Y forward, Z up. Measured on the approved turnaround (53.4 px per metre). The user matched the thigh, calf and chest depth to that picture, so the arm follows it too.

| | Was | Now | Picture |
| --- | --- | --- | --- |
| Shoulder ball | X 2.45, Z 14.40 | Same | 0.23 further out |
| Lengths | 3.00, 2.60, 1.80 | Same: shoulder to elbow to wrist to fingertip. Closed fist 1.40 | Same |
| Finished arm hangs | 15° out | **18.5°**: elbow X 3.40, Z 11.56; wrist X 4.23, Z 9.09. Delivered locked at 15° | About 18.5° |
| Upper arm, wide × deep | 1.01 × 1.12 | 1.30 × 1.20 | 1.36 × 1.20 |
| Forearm at its widest | 1.45 × 1.45 | 1.85 × 1.85 | 1.88 × 1.92 |
| Palm width | 1.08 | 1.12 | 1.12 |
| Pauldron | X 1.95..3.62, Y ±0.95, Z 13.30..15.50 | X 1.95..4.20, Y ±0.95, Z 13.05..15.42. Inside X 2.60 a round neck, radius 1.02 | X 2.15..4.23 |

The hand's limit of X 4.64 holds only for delivery and the lift: nothing stands beside the finished arm.

| Joint | Range | Needed for the head |
| --- | --- | --- |
| Shoulder ball | 15..30° out, 10° forward and back, 5° twist: as the chest has it | 18 to 22° out |
| Shoulder turn (1A only) | 0..130° forward and up | 114° |
| Roll ring, under the pauldron | 60° in, 20° out | 42 to 48° in |
| Elbow | 0..140°, on **two axles** 0.50 apart | 138° |
| Wrist | 45° each way, 45° sideways, 45° twist | 41°, 40°, 38° |
| Fingers | 90° at each joint; thumb folds across the palm | Flat hands, fingertips hooked |

The outline head study allowed 0.04 to 0.08 m between forearm and helmet. The [assembled arm](parts/whole_fit.md) rules out a direct raise from 18.5° and some combined bends. Move the straight arm out to 20° before raising with roll centred. Keep the deep fold separate. The head sequence needs a revised path.

## The shoulder's turning joint (1A)

![The turning joint pulled apart, and the elbow](arm-joints.jpg)

- **What it is:** a hub gear, like the wheel hub of an excavator, inside the box that ties the socket to the chest. A motor in the middle turns three planet gears; they walk round inside a toothed ring that is bolted to the chest. The whole socket turns with them.
- **Is it a good build?** Yes: ring, planets, motor and brake go together in the open and you turn it by hand before the plate closes it.
- **What holds it:** the brake locks when the power is off. A pin holds it for delivery.
- **How the load gets to the frame:** arm, ball and socket as today, then one big ring bearing, then the root, then the same four bolts and two pins into the shoulder beam.
- **What stays:** the ball, the cup, the split ring, the motors' bridge, how the socket slides in and is bolted, and every part of the skeleton.
- **What changes, all in the [socket](../torso/chest/parts/sockets.md):**
  - Middle web CH-803 gets the ring's seat, and long plate CH-802 (right and left) loses the four screw holes for the lids.
  - The box lids CH-804, saddle CH-805 and end plates CH-806, with their 12 screws, become the turning plate and its housing. The crane takes the socket by three eyes: two in the top lid, one in the crown.
  - Cables CH-846, 847 and 824 get a loop, and the plug bracket CH-848 a new seat.
  - The spine shoe CH-831 and ring peg CH-845 keep their shape and move onto the turning part.
- **Already modelled?** None. Runs 1 to 4 (base, skeleton and neck, wheels, core dock) aren't touched. Of the changed parts only CH-805 and CH-831 are in run 6, which is on hold; the rest are script-made.
- **A hinge under the pauldron instead,** leaving the chest alone, was tried first. It runs the arm 0.4 m into the chest.

## What the arm is, as machines

![The arm pulled apart](arm-apart.jpg)

[Left-arm stock](parts/whole-stock.csv) now totals 2,447 pieces and 527 numbers. The 502 component pages take about 6 h 41 min by the kit estimate, plus rig moves. The turning joint and socket belong to the chest.

| Machine | How it works, and what is good to build | Pieces |
| --- | --- | --- |
| **Three shoulder motors** | Small pitch actuators: motor, gears, screw, brake. They hang from the chest's bridge under the socket and push on three lugs on the arm bone, **above** the roll ring; the arm needs all three to hold any pose. Each runs out once on the bench | 3 × 112 |
| **Arm bone** | Four plates round ribs, closed into a box; the ball bolts on top | 177 |
| **Roll ring** | A geared ring: everything below it turns. You walk the arm round to try it | 106 |
| **Geared elbow** | Two axles with a gear on each. The rams bend the first; the gears make the second copy it, so the arm folds almost flat | 100 |
| **Two elbow rams** | Oil cylinders: tube, piston, seals, gland, rod. They push the link between the axles | 2 × 48 |
| **Forearm frame and services** | The 85-piece beam carries the 97-piece valve tray and 93-piece oil cooler | 275 |
| **Lines** | Rolling guides, leads, branches, clips and gates for the moving runs | 79 |
| **Wrist** | A ball in a split collar. Two rams, 0.24 thick, bend it; a turning ring twists it | 195 |
| **Four fingers** | Three segments, each with its own small geared drive, bronze bushes, pins and rubber pads. Each curls with a hand crank before it goes on. | 4 × 110 |
| **Thumb** | Two segments on a base that sweeps and folds | 98 |
| **Palm** | The frame the digits bolt to; wiring; the plate on its back | 112 |
| **Pauldron** | A welded-looking frame of ribs, panels hung on it, a round steel neck | 176 |
| **Removable covers** | Clip the shells, cheeks and skirts around the elbow | 16 |
| **Arm armour** | Upper arm shells; forearm shells that hinge shut round the arm | 241 |

**Repeats:** each finger and motor is built in full. The first teaches it; the others differ in length or lean, and their order is free.

## Building it, step by step

The table gives the approved outline. Follow the [interleaved order](parts/whole.csv) for the cart changes, drum supports, wiring, hand transfer and socket tools. The [build notes](parts/whole.md) give the release conditions.

| | Step | Where | Control | Last used |
| --- | --- | --- | --- | --- |
| 1 | Build the bone, ball, three motors, rams, elbow, wrist, fingers, thumb | Workbench; the bone on trestles | By hand | – |
| 2 | Clamp the ball into the mast's head | Mast | Two-handed sprung handle | Backpack bands |
| 3 | Pull the bone up until it hangs | Mast, set low | Hand chain | Leg turnover |
| 4 | Pin the motors, fit the roll ring | Mast | By hand, bolts | 1 |
| 5 | **Walk the arm round** to run the ring in | Mast | **Capstan bar (new):** hold it and walk | Never |
| 6 | Stow the bar, fit the drive and close the cap. Chain the bone up to 4.50 m, bolt on the lower bone from below, then roll the bent forearm frame under the elbow | Mast, cart | Hand chain, then grab and push | 3 |
| 7 | Press both elbow axles home | Elbow | Hand wheel on a screw press | Backpack |
| 8 | Test the bare elbow by hand. Withdraw the cart, lower on both followers and pin straight. Fit both rams and lines. **Hold Up for the first powered bend.** Return level, pin both shoes and bring the cart back | Mast | Oil up, oil down: a pair of buttons | Core |
| 9 | Upper arm shells, while the forearm is still a bare spine and there is room to stand in front | Mast | Bolts | 4 |
| 10 | Pull the valve tray down into its place; push the oil cooler in from outside | Forearm | Your weight on a grab bar | Core |
| 11 | Test the wrist. Fit the boot and rolling lip. Clear the heel cart before the palm, four fingers and thumb | Forearm | Bolts, plugs | 9 |
| 12 | Swing the forearm shells shut and run the latches along the bent forearm | Mast | Latch runner | Backpack |
| 13 | **Close the fist round the tie bar.** Your hand goes in a glove and the robot's copies it. The fist then holds the bar that keeps the arm still in flight; the bar hangs from the forearm's cuff, so the shells go first | Mast | **Glove (new):** the mouse closes it | Never |
| 14 | Pull the arm up to full height. Let the oil down: the forearm sinks straight, and a pin clicks in the elbow | Mast | Hand chain, then oil down | 6, 8 |
| 15 | Remove the dust cap and three upper pins. Fly the arm to the robot | Crane | Crane ride, as today | Backpack |
| 16 | **Send the ball into the socket** and watch it go in, 1.13 m at 15° | Robot | Dock button, held | Hip |
| 17 | Slide the two half rings in under the ball; four bolts | Robot | Bolts | 13 |
| 18 | Raise each motor eye 20 mm to meet its fork bore. Push the pin in and refit the rings | Robot | Pair of buttons, then a push | 14 |
| 19 | Lower the pauldron over the shoulder | Crane | The crane | 15 |
| 20 | Four M24 bolts into the ears from outside, then the end panels | Robot | Bolts | 17 |

![Onto the robot](arm-fit.jpg)

- **The pauldron** is built on the armour stand the chest's plates use.
- **Of today's arm rig** the crane's last approach, the 15° lock and the restraints on elbow, wrist and fingers stay. The long cradle, its rails, its crane trip and the right arm's stand go. Its replacement serves both arms; both hang the same way.
- **The first arm movement on the robot** is left for the set piece with the head.

## What others need to know

- **Workshop:** a place for the mast (3.65 × 7.25 m with the arm bent, 8.86 m clear, a crane way out at the top); storage for 527 left-arm stock numbers; a pauldron of 2.25 × 1.90 × 2.40.
- **Look:** the forearm's front edge starts about 0.7 below the elbow's middle; the upper arm's round seam sits 1.58 to 1.74 below the ball, under the motors' lower ends, and its armour starts at 1.78; in look B the bare wrist is 0.48 thick, with ram ears 0.50 from its middle; in A and C the ears are at 0.36, under a soft boot 0.86 across.
- **Integration:** both arms now come from one loop as 22 supplied pieces each. The arm rig finds its balance from supplied pieces alone.
- **Chest:** the socket changes as listed under the turning joint.

## Checks

[arm_rams.py](arm_rams.py) gives the length, lever and room of the shoulder motors and the elbow and wrist rams. [arm_reach.py](arm_reach.py) searches the arm's poses against the chest, helmet and pauldron, and the pauldron against the backpack's own shapes. [arm_pictures.py](arm_pictures.py) draws this page.

- **Outline study.** The old shoulder could not reach the head. With 1A the outline reached the head both hanging 0.35 m up and seated. The full build still needs a clear route to both.
- **Room:** pauldron to the chest 0.03 at the ends of its travel, 0.04 while raised; to the backpack 0.37 shut and 0.18 with the boosters swung open.
- **The three looks' own shapes** were bent and raised once, before their last redraw; that check isn't kept here. All pass with the forearm's edge 0.08 lower than first drawn.
- **Open checks** include strength, loaded hose motion, the fingers round the helmet, the complete turning socket under load, both flights with working equipment and the gantry's folding decks during the raise. See the [sampled crossings and exclusions](parts/whole_fit.md).
