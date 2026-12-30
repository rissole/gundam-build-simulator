# Chest: how it is built

**Status:** the order, the lift that sinks into the floor, the pit, riding the cockpit in, the second row of front ropes and the outside look were approved by the user on 2026-12-25 ("Chest build 1A, 2A"). The two screens in each side window were chosen the same day ("Chest screens A"). Laying
the chest on its back and winding the cockpit in with a crank were turned down. The detail below follows the user's standard the same day: "building a mecha from a single nut and bolt where possible". Not modelled or played yet.

**In short:** you start with an empty lift and one beam. The base grows on the lift at bench height, sinks into the floor, and the skeleton grows round you until it stands 2.7 m above the floor. It rises
once, bare, so you can build the core's dock inside it. The cockpit is built on its track in front, from its wheels up. **The moment:** you fit the seat and sticks you made, sit down, pull the sticks back, and
ride the cockpit into the chest. When the armour is on, the finished chest comes up out of the floor, 5.3 m tall.

**Nothing arrives finished.** The frame, the cockpit, every mechanism and every armour plate's frame are built from single pieces. What does come ready-made is no bigger than a fist or is a made-up lead, and is [listed below](#what-comes-ready-made).

![The skeleton grows](parts/skeleton-grows.jpg)

![The cockpit grows](parts/cockpit-grows.jpg)

## The whole chest

Each sub-assembly has its own page with every piece, how it is held and the pictures. The [interfaces between them](parts/README.md) are one page, and [whole.csv](parts/whole.csv) lists every page in the default order.

<!-- whole: written by parts/whole.py -->
| Sub-assembly | What it is | Built | Pages | Pieces | Part numbers | Minutes |
| --- | --- | --- | --- | --- | --- | --- |
| [Base](parts/base.md) | Waist flange, feet, legs, track and deck, from an empty lift | Lift, up | 36 | 215 | 60 | 48 |
| [Rubber mounts](parts/mounts.md) | Four; each catches and holds a corner of the cockpit | Bench | 15 | 132 | 19 | 22 |
| [Skeleton](parts/skeleton.md) | Ribs, spine, shoulder beam, rails, front ties | Lift, down | 29 | 274 | 67 | 69 |
| [Neck mount](parts/neck.md) | The fixed seat of the head | Bench | 17 | 92 | 36 | 21 |
| [Core dock and power](parts/dock.md) | The core's cradle, breakers and cables | Lift, up | 37 | 333 | 82 | 44 |
| [Core frame](parts/coreframe.md) | Gunmetal frame, ivory side plates and sill round the core's door; two corner covers | Stand, then lift, up | 23 | 210 | 62 | 30 |
| [Shoulder hub motors](parts/hubmotor.md) | Motor and brake in the middle of each turning joint | Bench | 11 | 144 | 31 | 22 |
| [Shoulders' turning joints](parts/turn.md) | Ball ring, planet gears, stops and tongue: the whole arm turns on them | Socket stand | 16 | 228 | 30 | 36 |
| [Shoulder sockets](parts/sockets.md) | The bearings the arms hang from | Socket stand | 41 | 280 | 56 | 72 |
| [Cockpit wheels](parts/hull.md) | Two geared drives with brakes, two plain wheels | Bench | 12 | 140 | 43 | 15 |
| [Cockpit floor](parts/hull.md) | Frame, battery, cables; drops onto its wheels | Track | 14 | 107 | 33 | 15 |
| [Cockpit cage](parts/hull.md) | Posts, roof, wiring, panels, padding | Track | 15 | 173 | 61 | 24 |
| [Pilot's seat](parts/seat.md) | Slide, crash struts, harness, belt reel | Bench | 36 | 171 | 66 | 25 |
| [Pilot's sticks](parts/sticks.md) | Two; they drive the ride | Bench | 28 | 150 | 44 | 23 |
| [Pedals](parts/pedals.md) | Two on one shaft, with dampers | Bench | 19 | 69 | 28 | 10 |
| [Cockpit door](parts/door.md) | Hinges, gas springs, latch, seal | Bench | 30 | 199 | 54 | 29 |
| [Screens](parts/screens.md) | Four side panels and the main screen | Bench | 21 | 413 | 36 | 52 |
| [Intakes](parts/intake.md) | Ochre grille, vanes, filter, fan | Bench | 28 | 300 | 73 | 40 |
| [Hatch](parts/hatch.md) | Armoured door, opener, catch | Bench | 29 | 176 | 65 | 26 |
| [Chest front](parts/armour.md) | Two armour boxes and the way in | Stand | 28 | 221 | 72 | 39 |
| [Top and collar](parts/armour.md) | Closes the chest round the neck | Stand | 18 | 114 | 37 | 22 |
| [Back plates](parts/armour.md) | Two, hooked on the shoulder beam | Stand | 14 | 92 | 29 | 15 |
| [Belly](parts/belly.md) | Sliding plates, panel, side covers | Bench | 29 | 242 | 81 | 38 |
| **All** | | | **546** | **4475** | **1034** | **737** |
<!-- /whole -->

- **Minutes** count handling the pieces, not walking to the shelves or looking. Length is not a limit. The second of a pair is counted in full.
- **In any order:** all bench work, any time before the step that needs it; the cockpit, alongside the skeleton.
- **What breaks up the long work:** in the default order bench builds sit between the lift steps, and a pair is built one at a time. No stretch of small work runs past 20 minutes without a carry, a test, a lift or a first
  movement, and none keeps the player at the bench longer than about 50 minutes. [whole.py](parts/whole.py) prints the longest ones, and fails if the lift stands wrong for a page or a page comes before one it needs.
- **Bolting** ends about three pages in ten, and in 24 places two neighbouring pages both end with a screw or bolt. Most of those pairs differ in the hand: a wrench, then a screwdriver, or a screw wound in by hand.

**The default order,** minutes in brackets, chest steps in bold:

<!-- order: written by parts/whole.py -->
Base: First beam to Spine nuts (25) → Rubber mounts: Base to Test stud, 1 of 4 (5) → Base: Ledge brackets to Rail screws and stops (13) → Rubber mounts: Base to Test stud, 3 of 4 (14) → Base: Plank bearers to Gap strips (11) → Neck mount: Nest of webs to Foot and key (17) → Rubber mounts: Onto the deck to Deck screws (4) → Skeleton: Rib feet to Rib caps (26) → Cockpit wheels (15) → Skeleton: Front ribs to Spine covers (37) → Neck mount: Over to the lift to Earth strap (4) → Core dock and power: Neck cable to Cockpit coils (10) → **Bring the skeleton up** → Core dock and power: Shoes to Switch, lamp and earth (26) → Cockpit floor: Ends of the floor to Side rails (3) → Cockpit floor: Ears (2) → Cockpit floor: Cross beams (1) → Cockpit floor: Ears on to Floor hatch (9) → Core frame: Side skins to Corner buffer (8) → Core dock and power: Junction box to First light (8) → Core frame: Hook rods to Side plates (18) → **Send it down again** → Shoulder hub motors: Motor housing to Bench power, 1 of 2 (10) → Shoulders' turning joints: Web on the stand to Shut, 1 of 2 (17) → Shoulder hub motors: Onto the shoulder, 1 of 2 (1) → Shoulders' turning joints: The brake holds, 1 of 2 (1) → Shoulder sockets, 1 of 2 (36) → Screens: Frame and corner keys to First light, 1 of 4 (10) → Cockpit cage (24) → Shoulder hub motors: Motor housing to Bench power, 1 of 2 (10) → Shoulders' turning joints: Web on the stand to Shut, 1 of 2 (17) → Shoulder hub motors: Onto the shoulder, 1 of 2 (1) → Shoulders' turning joints: The brake holds, 1 of 2 (1) → Shoulder sockets, 1 of 2 (36) → Back plates (15) → Pedals (10) → Pilot's sticks: First bearing to Grip, 1 of 2 (10) → Pilot's seat: Back hoop and guide blocks to Tug test (6) → Screens: Frame and corner keys to First light, 1 of 4 (10) → Pilot's seat: Reel on the back to Strut feet (8) → Cockpit door: Rod and piston to Fill with gas (4) → Pilot's seat: Seat onto its guides to Floor screws (11) → Pilot's sticks: Second stick (0) → Pilot's sticks: First bearing to Grip, 1 of 2 (10) → Pilot's sticks: Rail screws to Plug in (3) → Cockpit door: Posts and keys to Throw the bolts (14) → Screens: Frame and corner keys to First light, 1 of 4 (10) → Cockpit door: Latch cover to Shut the door (11) → Screens: Frame and corner keys to First light, 1 of 4 (10) → Screens: Main screen's frame to Sheet, seal and glass (7) → **Ride the cockpit in** → **Plug in the cockpit's two cables** → Screens: Lower panel to Upper panel (4) → Screens: Onto the door (1) → **Shut the cockpit door** → Skeleton: Front ties to Wind the ties (5) → Chest front: Egg-crate frame to Shoulder and brow (15) → Intakes, 1 of 2 (20) → Chest front: Left frame to Bolts behind the intakes (24) → Intakes, 1 of 2 (20) → **Stand the intakes on the front's stands** → **Press the intakes in** → Hatch (26) → Belly: Inner slide to First pull (17) → Core frame: Cover plates to Cover key (4) → Top and collar (22) → Belly: Top plate to Pull bar (7) → Belly: Cover ribs to Cover sheets (4) → **Bring the chest up** → **Try the intakes and the hatch** → Belly: Hang the rails to Cover hangers (4) → Belly: Side covers on to Hang the top plate (4) → **Fly the chest to the waist** → **Four waist bolts** → **Two service plugs** → Core frame: Corner covers (1) → Belly: Pull the belly down (0).
<!-- /order -->

## What comes ready-made

<!-- ready: written by parts/whole.py -->
| Ready-made | In | Count | Longest side | Why |
| --- | --- | --- | --- | --- |
| Click ball | Rubber mounts | 4 | 7 mm | a bearing ball, bought ground |
| Magnet clip | Core dock and power, Chest front | 24 | 43 mm | Sealed magnet, 45 mm |
| Start switch | Core dock and power | 1 | 122 mm | Sealed switch, 122 mm |
| Status lamp | Core dock and power | 1 | 122 mm | Sealed lamp, 122 mm |
| Breaker | Core dock and power | 3 | 111 mm | Sealed breaker, 112 mm |
| Round magnet | Core dock and power | 4 | 28 mm | Sealed magnet, 28 mm |
| Cable comb | Core dock and power | 4 | 110 mm | Moulded comb, 110 mm |
| Power socket | Core dock and power | 2 | 99 mm | Sealed socket, 99 mm |
| Bearing 65×100 | Shoulder hub motors | 4 | 100 mm | Sealed bearing, 100 mm |
| Copper coil | Shoulder hub motors | 24 | 51 mm | Wound on a machine and baked in lacquer, 51 mm |
| Magnet | Shoulder hub motors | 20 | 34 mm | One pressed and magnetised block, 34 mm |
| Brake coil | Shoulder hub motors | 2 | 114 mm | Wound on a machine and baked in lacquer, 114 mm |
| Angle sensor | Shoulder hub motors | 2 | 108 mm | Sealed sensor, 108 mm |
| Plug socket | Shoulder hub motors | 2 | 86 mm | Sealed socket with its leads, 94 mm |
| Angle sensor | Shoulder sockets | 2 | 109 mm | sealed electronics |
| Leads | Shoulder sockets, Cockpit floor, Cockpit cage, Pilot's seat, Pilot's sticks, Pedals, Screens, Intakes, Hatch | 40 | coiled | Soft cables with their plugs on |
| Motor plug | Shoulder sockets | 2 | 89 mm | sealed contacts |
| Junction box | Shoulder sockets | 2 | 120 mm | sealed contacts |
| Arm plug | Shoulder sockets | 2 | 76 mm | sealed contacts |
| Bearing 20×42 | Cockpit wheels, Intakes | 8 | 42 mm | Sealed bearing, 42 mm |
| Shaft bearing 12×24 | Cockpit wheels | 8 | 24 mm | Sealed bearing, 24 mm |
| Motor | Cockpit wheels | 2 | 121 mm | Sealed electric motor, 75 mm, with a shaft at both ends |
| Brake magnet | Cockpit wheels | 2 | 69 mm | Sealed coil, 69 mm |
| Wheel bearing 25×47 | Cockpit wheels | 4 | 47 mm | Sealed bearing, 47 mm |
| Battery block | Cockpit floor | 4 | 120 mm | Sealed battery, 120 mm |
| Drive box | Cockpit floor | 2 | 105 mm | Sealed electronics, 105 mm |
| Pedal socket | Cockpit floor | 1 | 75 mm | Sealed socket, 75 mm |
| Side connector | Cockpit cage | 2 | 88 mm | Sealed connector, 88 mm |
| Suit socket | Cockpit cage | 1 | 60 mm | Sealed socket, 60 mm |
| Window socket | Cockpit cage | 2 | 90 mm | Sealed socket, 90 mm |
| Fan motor | Cockpit cage | 1 | 51 mm | Sealed motor, 51 mm |
| Door socket | Cockpit cage | 1 | 49 mm | Sealed socket, 50 mm |
| Light | Cockpit cage | 1 | 44 mm | Sealed light, 44 mm |
| Stick socket | Cockpit cage | 2 | 40 mm | Sealed socket, 40 mm |
| Suit socket | Pilot's seat | 1 | 50 mm | a sealed connector, bought tested |
| Ball bearing | Pilot's sticks | 4 | 37 mm | A bearing: balls and rings are ground to a hair, 37 mm |
| Click ball | Pilot's sticks | 2 | 8 mm | A bearing ball, bought ground, 8 mm |
| Angle sensor | Pilot's sticks, Pedals | 4 | 62 mm | A sealed sensor, 62 mm |
| Button switch | Pilot's sticks | 4 | 16 mm | A sealed switch, 16 mm |
| Gas valve | Cockpit door | 2 | 20 mm | A sealed valve, 20 mm long; bought like a tyre valve |
| Driver board | Screens | 5 | 120 mm | A circuit board 0.12 long; nobody solders one in a hangar |
| Fan | Screens | 5 | 80 mm | A sealed 80 mm fan with its own motor |
| Screen socket | Screens | 9 | 45 mm | A sealed connector 45 mm long |
| Display tile | Screens | 46 | 116 mm | A sealed display 0.12 square |
| Link plug | Screens | 2 | 82 mm | A sealed plug 82 mm long |
| Vane motor | Intakes | 2 | 69 mm | A sealed gear motor the size of a matchbox; the fan's big motor is the one you build |
| Plug | Intakes | 2 | 40 mm | A sealed connector, 40 mm across |
| Opener motor | Hatch | 1 | 124 mm | A sealed electric motor with its brake inside, 124 mm; the fan's motor is the one you wind yourself |
| Shut switch | Hatch | 1 | 51 mm | A sealed switch, 50 mm |
| Shut lamp | Hatch | 1 | 34 mm | A sealed lamp, 33 mm |
| Hatch plug | Hatch | 1 | 35 mm | A sealed connector, 35 mm |
| Intake socket | Chest front | 2 | 52 mm | a sealed electrical connector, 52 mm |
| Hatch socket | Chest front | 1 | 35 mm | a sealed electrical connector, 28 mm |
<!-- /ready -->

## How it goes together

This is the approved order, with the new steps in it. Each numbered step mounts what the pages above built.

![The chest pulled apart](chest-apart.jpg)

![Building it on the lift](chest-build.jpg)

| | Step | Control | Last used |
| --- | --- | --- | --- |
| A | Build the base on the empty lift, send it down, then its treads and the four rubber mounts | By hand and bolts | – |
| B | Grow the skeleton round you; bolt on the neck mount; run the cables down | By hand, crane, bolts | – |
| C | Bring the bare skeleton up, build the core dock inside it from behind | Pendant: hold Up, then by hand | – |
| D | From behind, fit the core frame round the opening: clamps, two gunmetal halves, ivory sill, then the side plates by crane | By hand, bolts, crane | C |
| 1 | Send the frame down into the floor | Pendant: hold Down | A |
| 2 | Slide the two shoulder sockets in from the sides; bolt them from behind | Bolts, 8 | Hip |
| 3 | Fly both back plates in as a pair, straight down; their hooks catch in the top of the shoulder beam | Crane | Hip |
| 4 | Build the cockpit on its track, wheels, floor, cage; hang its door; fit seat, two sticks, pedals | By hand and bolts | — |
| 5 | **Ride it in.** At the very end it drops 5 cm onto four rubber mounts, which latch | Pilot's sticks: pull both back | New |
| 6 | Plug in the cockpit's two cables. From inside, two panels in each side window, then the main screen on the inner door. Climb out and shut the door | By hand | 4 |
| 7 | Fly the two ties in across the front, a bolt at each end, then wind their turnbuckles tight | Crane, bolts, 4, then wind | 2 |
| 8 | Fly the chest front in, one big piece; four hooks drop over the front rail | Crane | 3 |
| 9 | Reach in through each intake for two bolts, then roll the intake with its ochre grille up on a stand and push it in over them | Bolts, 4, crane to the stand, then a push | 7 |
| 10 | Hang the hatch and pull it shut by its ochre handle | Grab and pull | New |
| 11 | Lower the top and its collar over the neck; four side bolts | Crane, then bolts, 4 | 8 |
| 12 | **Bring the chest up** | Pendant: hold Up | 1 |
| – | Push the round gauge in again: both intakes breathe and the hatch's lamp turns green. Then pull it out again. A test, any time the chest is up | Push, then pull | C |
| 13 | Two side covers, the under-chest panel, three belly plates, tucked up out of the way | Covers by crane and a push; the rest by hand, clicks in | 6 |
| 14 | Fly it to the waist and land it | Crane, hold C, as today | 11 |
| 15 | Four big waist bolts and the two service plugs, from the ropes | Bolts, 4 | 11 |
| – | From the rear ropes, close the core frame's two lower corners over the rear bolts | Hook in, quarter turns | New |
| 16 | **Pull the belly down:** one 0.8 m pull, three plates, clack, clack, clack | Grab and pull | 10 |

Then the [core](../core/direction.md): carry its bottom shell. No two neighbouring steps share a control, and there are no levers.
Steps A to 13 are at the lift and 14 to 16 at the gantry. Small sub-assemblies are made on the workbench and carried over.

## The lift

![The lift, down and up](chest-lift.jpg)

- **One mechanism:** straight up and down, 2.1 m, like a garage lift. Four bright rams carry a yellow head that copies the waist: four
  pads and four keys, so the chest always stands the way it will on the robot.
- **Down,** the narrow waist is under the floor and the wide upper chest stands on your level. Every fastener is 0.2 to 2.7 m
  above the floor, in plain sight, with no decks and no stairs.
- **Up,** a steel floor plate rises with it and stops flush, so there is no hole.
- **Nobody underneath.** The chest front hangs 1.0 m out over the floor and comes down to 0.15 m above it. A yellow line on the floor marks everything the chest overhangs, and
  the lift stops while anyone is inside it. The pendant reaches well past the line.
- **Between the ribs** the bare frame brings its own deck, level with the workshop floor when it is down. The widest hole left is 0.38 m, too small to fall into.
- **Why not the heavy module rig?** It holds the hip, then the core. The chest top would be 5 m up there and need decks.
  It isn't used or touched, so the hip build on it doesn't change.

**Two new controls for the tool library**

- **Pendant:** a yellow two-button box hanging on a cable, as on a real workshop hoist. Take it with E and walk up to 5 m with it. Hold the left
  mouse button for Up, the right for Down; let go and it stops. You choose where to stand and watch the chest.
- **Pilot's sticks:** the pair you have just fitted. Pull both back and you roll in; push both forward and you roll out, until it
  latches. You look around freely.

![The ride, from the pilot's seat](chest-ride.jpg)

**How the cockpit gets in:** you go in backwards, and the frame closes round you for the last half of the way. You feel the mounts take the weight but don't see them: here you are the load.
The cockpit has four small wheels of its own, two of them driven, on a flush track that carries on through the
chest's deck. The front and rear wheels run in separate lanes, and each lane has one dip, at the very end. The wheels roll into
them together and the cockpit sits down on its mounts. So it is all one pull, and nothing has to be taken away afterwards.

## Onto the robot

![Landing, bolting and closing the belly](chest-waist.jpg)

The crane needs the gantry's upper leaves open; the ropes need them closed. **So no armour is fitted at the gantry,** with one small exception: the core frame's two corner covers. A wrench can't pass the round windows, so the frame's lower corners stay open until the rear waist bolts are in; then each gets an 11 kg cover from the rear rope: both hands hook it on, one hand turns its key, no loose pieces. The big pieces of the frame go on at the lift. The chest arrives
wearing everything but the last pull of the belly. The leaves close once, after it lands, as today.

![The back with the core frame: at the lift, finished, and from the rear rope](parts/finished-back.jpg)

- **New: a second line of front ropes,** 1.7 m further out, for the two front waist bolts and the belly. All eight ropes there now stay.
- From that line the player swings about 0.6 m, in and toward the middle, and reaches the front bolts at 1.9 m, under the raised belly plates.
- The service plugs are worked from today's outer front ropes with a 0.6 m swing; the rear bolts from today's rear ropes.

## What stops a mistake

**One rule, the same as the core's: name the first thing you can do now.** Each step waits for the ones listed, checked in that order. If the missing one is itself
waiting, the prompt follows its own list instead, and so on down. `chest_checks.py` holds this table and walks all 3,380 states the player can reach: every refusal can be
obeyed, and obeying them always gets the step done.

| Step | Waits for | What the player is told while this step is missing |
| --- | --- | --- |
| Base up to its deck; treads and rubber mounts | Lift up (it starts up and empty); base, lift down | "Build the base on the lift first." "Bolt down all four rubber mounts first." |
| Skeleton; neck mount | Mounts, lift down; skeleton | "Finish the skeleton first." "Bolt on the neck mount first." |
| Cables down the skeleton | Neck mount, lift down | "Run the cables down the skeleton first." |
| Lift up, the first time | Cables, nobody on it or under the chest | "Bring the chest up first." |
| Core dock | Cables, lift up | "Build the core dock first." |
| **Round gauge out**, whenever it is in | – | "Pull the round gauge out first." |
| Lift down | Base, so its deck covers the pit; round gauge out; crane unhooked, belly plates, under-chest panel and belly rails off, nobody on it or under the chest | "Send the chest down first." |
| Core frame | Core dock, lift up | "Fit the core frame first." |
| Shoulder sockets; their bolts | Core frame, lift down; sockets | "Slide in both shoulder sockets first." "Bolt the shoulder sockets first." |
| Back plates | Socket bolts, which they would hide | "Hook on both back plates first." |
| Cockpit's cage | Its wheels and floor | "Finish the cockpit's cage first." |
| Seat, sticks, pedals, inner door | Cage | "Hang the cockpit door first." "Fit the pilot's seat first." "Fit both sticks first." "Fit the pedals first." |
| Ride in | Core frame, lift down, inner door, seat, sticks, pedals | "Ride the cockpit in first." |
| Cockpit cables | Cockpit in, lift down | "Plug in both cockpit cables first." |
| Side screens; main screen | Cockpit in | "Fit both side screens first." "Fit the main screen first." |
| Cockpit door shut | All three screens, nobody inside | "Shut the cockpit door first." |
| Front ties; winding them | Cockpit in; both ties bolted, crane off | "Bolt the front ties first." "Wind both front ties tight first." |
| Chest front; its bolts | Cockpit cables, ties wound, door shut; chest front | "Hook on the chest front first." "Tighten the bolts in both intakes first." |
| Intakes onto the rolling stands | Chest front, so its stands are empty; both intakes built | "Lift both intakes onto the rolling stands first." |
| Grilles | Intake bolts, intakes on the stands | "Press in both intake grilles first." |
| Hatch | Intake bolts, nobody in the hatchway | "Hang the hatch and pull it shut first." |
| Top; its bolts | Back plates, hatch; top | "Lower the top on first." "Bolt the top down first." |
| **Lift up**, once the core frame is on | Grilles, the top's bolts, nobody on it or under the chest | "Bring the chest up first." |
| Side covers; under-chest panel | The top's bolts, lift up; the panel also the belly rails | "Fit both side covers first." "Fit the under-chest panel first." |
| Belly rails | The top's bolts, lift up | "Fit both belly rails first." |
| Belly plates, inside one first | Belly rails, lift up; then each other in turn | "Fit the bottom belly plate first." "Fit the middle belly plate first." "Fit the top belly plate first." |
| Crane on the chest | Side covers, under-chest panel, belly plates | "Hook the crane onto the chest first." |
| Lifted off; landed on the waist | Crane on the chest, round gauge out; to land, upper leaves open | "Land the chest on the waist first." |
| Waist bolts; service plugs | Landed, upper leaves closed | "Bolt the chest to the waist first." |
| Corner covers | Waist bolts, upper leaves closed | "Hook on both corner covers first." |
| Crane let go; belly pulled down | All four waist bolts | – |

- **Anyone on the lift,** in the frame or in the cockpit: "Step off the lift." **Anyone inside the yellow line:** "Step out from under the chest." Both also stop it while it moves.
- **You can't shut yourself in.** Pulling the inner door to from the pilot's seat: "Climb out of the cockpit first." Pulling the hatch down on yourself: "Step out of the hatchway first."
- **The round gauge comes out before the lift moves or the chest flies.** It stands behind the lift on its own stand, with its nose in the core's way in. It goes in only while the chest is up on the lift, for the dock's tests and to try the intakes and the hatch.
- **Neck mount and shoulder sockets stay on the crane until their bolts are tight:** their weight hangs out past their seat. So does each front tie, which rests on nothing. The crane lets go only then: "Bolt the neck to the shoulder beam first." "Bolt the shoulder socket to the beam first." "Bolt the front ties first."
- **While the chest hangs on the crane** nothing comes off it and the lift stays up: "Set the chest down first." Once it stands on the robot, the pendant's lamp is out and it offers nothing: the deck left
  with the chest, so the floor plate stays up over the pit. Belly plates and panel come off only at the lift.
- **To undo:** "Unhook the crane first." "Take the under-chest panel off first." The belly plates come off outside one first: "Take the top belly plate off first."
  "Take the middle belly plate off first." "Take the bottom belly plate off first." Last: "Take both belly rails off first." The gantry: "Open the upper leaves first." "Close the upper leaves first."
- **At the very start the lift is up and empty.** Low armour waits for the finished top, so the first answer to anything is always "Build the base on the lift first."
- **Inside a sub-assembly** the same rule holds page by page: each page waits for the pages it needs and has one line of its own. [whole.py](parts/whole.py) walks every order those pages allow. A finished
  sub-assembly made on the bench is waited for only by the step that mounts it, so bench work can be done at any time.
- **The top must wait for the back plates:** its rear edge closes the way down for their hooks.
- **Crane loads are refused when you pick them up,** so none hangs over a moving lift. Once shut, the cockpit door and hatch stay latched until the chest is on the robot.
- If one of a pair is missing, the line names that one: "Fit the right side cover first." Grilles and back plates each fit only their own side; the two side covers are the same.

## What it replaces

- **Goes:** the chest that arrives finished, its stand, its trip to the heavy module rig and that rig's chest insert.
- **Stays:** the lift to the waist, the four waist bolts, the two service plugs.
- **Suggested slices:** the resized chest on the new lift with its flight to the waist; then armour (steps 7 to 13); then the cockpit.

## Settled here

| Point | Decision |
| --- | --- |
| Front rail against the lifting space | Rail is Y+0.96..1.12, Z14.96..15.12, \|X\| to 1.58. The side lifting shoes go (next row), so nothing crosses it; 0.11 over the cockpit's way in |
| Lifting points | Same four places, (±1.15, ±0.65), 0.58 higher: posts Ø0.16 stand on the frame and end level with the top, Z15.43, in Ø0.20 holes, on brackets Z14.76..14.90. The crane lands on them from above, armour on |
| Top | Side edge \|X\| 1.50..1.56 bolts to four lugs on the frame, \|X\| 1.41..1.49, Y±(0.66..0.84), Z14.85..15.12. Plate Y−1.00..+1.10 from Z15.20 up, notched from the back for the neck: \|X\| 0.50, forward to Y+0.50 |
| Front ties | Y+1.05..1.12, flush with the frame's front, flush bolt heads. One bolt per end: (±1.15, 12.60) and (±0.64, 15.04), the upper one into the rail |
| Chest front | One piece: both intake boxes, both plates and the entry tunnel. One bolt pair through each intake. Hooks \|X\| 0.80..0.94 and 1.42..1.56; their lips hang behind the rail, Y+0.89..+0.94, down to Z15.02. It comes in 0.15 high from 0.30 in front, then drops |
| Side screens | **Two each side, one above the other,** fitted from inside after the ride (user, 2026-12-25: "Chest screens A"). You look out through the open sides while you ride in. Where the two meet, a dark bar about 11 cm high stays in the side view for good |
| Deck and track | Deck Z12.36..12.40 between the ribs, Z12.45..12.47 over the core dock. Track \|X\| 0.58..0.69, Y−0.50..+1.25 |
| Ribs | \|X\| 1.02..1.18 below Z12.45, outside the waist bolts' line of sight; then 0.26 × 0.22, out to \|X\| 1.41..1.67. The rear one is cut back to \|X\| 1.53 at Z14.10..14.72 for the shoulder root |
| Back | Vents gone. Two **plain** plates, \|X\| 1.04..2.40, Z12.60..15.14, 0.10 thick, stay each side of the backpack. Rear face Y−1.50 up to Z14.50, then leaning forward with the approved side view to −1.14 at the top |
| Back plate feet | Two rubber feet a plate: one on a steel arm against the base's spine leg, (±1.20, −1.10, 12.64), 5 mm clear; one against the side of the backpack's lower pad, \|X\| 1.00, Z12.80..12.90, 2 mm clear. Each plate hangs from its inner end and would swing without them |
| Back plate hooks | \|X\| 1.10..1.35, on the beam's top at Z14.62, ending at Y−0.76, behind the lifting posts. A catch 0.08 deep drops into a slot in the beam, Y−0.86..−0.80. Straight down all the way |
| Backpack pads | As they were, each with a 60 mm lip to hook on: a slot behind its top edge, Y−1.42..−1.36. Two M24 threads a pad, \|X\| 0.82 and 0.94, Z12.80 and 14.35 |
| Backpack power | Two sockets, (±0.35, −1.12, 12.82), Ø0.12, facing back from the bar over the core's door, each with five blind holes for the plug's pins and a slot for its key: [the pattern](parts/README.md#the-backpacks-power-plugs) |
| Middle of the back | **Core frame A** (user, 2026-12-25): a gunmetal heart frame round the core's door, ivory side plates and sill, [built here](parts/coreframe.md). The brow and the port caps belong to the backpack. The back plates' inner post and foot rib are ivory, with a 15 mm chamfer on the skins beside them |
| Belly plates | Z12.20..11.70, 11.80..11.30 and 11.40..10.90 when down. 25 mm thick, each 30 mm further in than the one above, so the last clears the waist band by 0.03 |
| Under-chest panel | Z12.22..12.53, Y+1.30 at the bottom to +2.00 at the top. At floor level it reaches Y+1.75 and the opening ends at +1.30 |
| Side covers (new) | Dark panels, \|X\| 1.18..2.02, Y−0.80..+1.08, Z11.45..13.25. They end above the service plugs |

## What others need

**Workshop**
- About 8.4 × 7.7 m of clear floor. It fits where the finished chest stands today (x −11.2..−2.8, z 23.5..31.2), with a 3.3 × 2.6 m opening, and
  a flush 3.6 m track in front. Today's core stand reaches 0.4 m into the back of it; it goes with the core build, and until then 0.8 m of standing room is left there. Nearer aisles 3 and 4 is better: each metre saves 11 s of walking.
- One armour stand for the pair of back plates, the chest front and the top. Sockets and side covers stand beside the lift. Hand parts go
  in aisles 3 and 4; a tie is 2.64 m long, longer than a 2.4 m bay.
- Gantry: front rope line at world Z23.05, at x 11.9 and 14.1.
- **Backpack ride platform:** on the robot's left, world x 7.4..9.8, z 26..30.3. Nothing fixed is in the way; the robot's right has 15 things.

**Backpack (BP2)**
- **Pads, lips, threads and power sockets:** [settled here](#settled-here), as asked. A hook's finger may be 50 mm thick and 60 mm deep.
- **Y−1.50 stays clear** across \|X\| 2.60: the back plates end on it and nothing passes it.
- **The power sockets** are in reach and sight from where you bolt the core, before the backpack's frame hangs and from under it afterwards.
- The backpack brings the middle back cover, which shows between the boosters. It goes on after the core.
- Nothing may join the two rails before the core is in: its lifting line rises between them.

**Look**
- The grilles come off, with two bolts behind each. Four round steel lifting pads show in the top. Belly plates slide. Side covers are new. No vents; plain back plates.

**Modelling** (Build Sequence writes the Astra brief): the lift with its head, rams, floor plate and pit; the pendant on its boom; the
floor track; the armour stand. The cockpit's wheels belong to the cockpit.

## Checks

[chest_checks.py](chest_checks.py) (sizes, reach, sight, the big parts' ways in, crane path, refusals; about 10 s) and [chest_pictures.py](chest_pictures.py) (these pictures). All pass.
Tightest: the side covers, the front rail and the top's bolt heads end exactly at the edge of the moving arm's space (no spare); back plates 0.01 m from it;
chest front hooks 0.02 m under the top and behind the rail; back plate hooks 0.02 m behind the lifting posts' brackets; under-chest panel 0.02 m from the belly plates and the chest front; the top 0.02 m from the chest front; back plates 0.04 m from the top and the backpack pads; tucked belly plates 5 mm apart; cockpit 0.05 m over its mounts and the dock's deck.

**Not proven:** the ways in use plain boxes, and of the hand parts only the seat and side screens were checked, by size; how any of it feels, above all the ride; what you see from the seat in the game; strength and balance on the crane; walked
stands and rope swings; a moving floor plate and pit in the game; the wheels' motors and dips; the inside of the intake as a real space for a tool.
