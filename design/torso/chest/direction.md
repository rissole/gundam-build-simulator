# Chest: how it is built (checkpoint 1)

**Status:** approved by the user on 2026-12-25 ("Chest build 1A, 2A"): the chest sinks into the floor, and you ride the cockpit in from the pilot's seat. With that the lift, its pit, the ride and
the second row of front ropes are settled. Laying the chest on its back and winding the cockpit in with a crank were turned down. No part numbers yet.

**Still to design (CH2):** the user also said "make sure the chest frame and cockpit are constructed though - too boring if those are one piece." Here the bare frame arrives whole and so does the
cockpit's shell; only what goes on or into them is built. CH2 designs how both are built from parts, and where that falls in the order; the counts below will grow.

**In short:** the chest frame sinks into the workshop floor until its shoulders are level with your head, so you build
the whole upper body standing on the ground. **The moment:** you fit the pilot's seat and sticks, sit down, pull the sticks back, and
ride the cockpit into the chest. When the armour is on, the finished chest comes up out of the floor, 5.3 m tall.
16 steps, 26 parts, 24 loose bolts, about 19 minutes (estimate).

![The chest pulled apart](chest-apart.jpg)

## The build

![Building it on the new lift](chest-build.jpg)

| | Step | Control | Last used |
| --- | --- | --- | --- |
| 1 | Send the bare frame down into the floor | Pendant: hold Down | New |
| 2 | Slide the two shoulder sockets in from the sides; bolt them from behind | Bolts, 8 | Hip |
| 3 | Fly both back plates in as a pair, straight down; their hooks catch in the top of the shoulder beam | Crane | Hip |
| 4 | Fit out the cockpit where it stands on its track: seat, two sticks, pedals | By hand, clicks in | — |
| 5 | **Ride it in.** At the very end it drops 5 cm onto four rubber mounts, which latch | Pilot's sticks: pull both back | New |
| 6 | From inside, two side screens, then the main screen on the inner door. Climb out and shut the door | By hand | 4 |
| 7 | Two ties across the front | Bolts, 4 | 2 |
| 8 | Fly the chest front in, one big piece; four hooks drop over the front rail | Crane | 3 |
| 9 | Reach in through each intake for two bolts, then press the ochre grille in over them | Bolts, 4, then a push | 7 |
| 10 | Hang the hatch and pull it shut by its ochre handle | Grab and pull | New |
| 11 | Lower the top and its collar over the neck; four side bolts | Crane, then bolts, 4 | 8 |
| 12 | **Bring the chest up** | Pendant: hold Up | 1 |
| 13 | Two side covers, the under-chest panel, three belly plates, tucked up out of the way | By hand, clicks in | 6 |
| 14 | Fly it to the waist and land it | Crane, hold C, as today | 11 |
| 15 | Four big waist bolts and the two service plugs, from the ropes | Bolts, 4 | 11 |
| 16 | **Pull the belly down:** one 0.8 m pull, three plates, clack, clack, clack | Grab and pull | 10 |

Then the [core](../core/direction.md): carry its bottom shell. No two neighbouring steps share a control, and there are no levers.
Steps 1 to 13 are at the lift and 14 to 16 at the gantry. Nothing goes on the workbench: it is 35 m away, and every
part is quicker to put straight on.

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

The crane needs the gantry's upper leaves open; the ropes need them closed. **So no armour is fitted at the gantry.** The chest arrives
wearing everything but the last pull of the belly. The leaves close once, after it lands, as today.

- **New: a second line of front ropes,** 1.7 m further out, for the two front waist bolts and the belly. All eight ropes there now stay.
- From that line the player swings about 0.6 m, in and toward the middle, and reaches the front bolts at 1.9 m, under the raised belly plates.
- The service plugs are worked from today's outer front ropes with a 0.6 m swing; the rear bolts from today's rear ropes.

## What stops a mistake

**One rule, the same as the core's: name the first thing you can do now.** Each step waits for the ones listed, checked in that order. If the missing one is itself
waiting, the prompt follows its own list instead, and so on down. `chest_checks.py` holds this table and walks all 2,188 states the player can reach: every refusal can be
obeyed, and obeying them always gets the step done.

| Step | Waits for | What the player is told while this step is missing |
| --- | --- | --- |
| Base up to its deck; treads and rubber mounts | Lift up (it starts up and empty); base, lift down | "Build the base on the lift first." "Bolt down all four rubber mounts first." |
| Skeleton; neck mount | Mounts, lift down; skeleton | "Finish the skeleton first." "Bolt on the neck mount first." |
| Lift up, the first time | Neck mount, nobody on it or under the chest | "Bring the chest up first." |
| Core dock | Neck mount, lift up | "Build the core dock first." |
| Lift down | Base, so its deck covers the pit; crane unhooked, belly plates and under-chest panel off, nobody on it or under the chest | "Send the chest down first." |
| Shoulder sockets; their bolts | Core dock, lift down; sockets | "Slide in both shoulder sockets first." "Bolt the shoulder sockets first." |
| Back plates | Socket bolts, which they would hide | "Hook on both back plates first." |
| Cockpit's cage | Its wheels and floor | "Finish the cockpit's cage first." |
| Seat, sticks, pedals, inner door | Cage | "Hang the cockpit door first." "Fit the pilot's seat first." "Fit both sticks first." "Fit the pedals first." |
| Ride in | Core dock, lift down, inner door, seat, sticks, pedals | "Ride the cockpit in first." |
| Side screens; main screen | Cockpit in | "Fit both side screens first." "Fit the main screen first." |
| Cockpit door shut | All three screens, nobody inside | "Shut the cockpit door first." |
| Front ties | Cockpit in | "Bolt the front ties first." |
| Chest front; its bolts | Ties, door shut; chest front | "Hook on the chest front first." "Tighten the bolts in both intakes first." |
| Grilles | Intake bolts | "Press in both intake grilles first." |
| Hatch | Intake bolts, nobody in the hatchway | "Hang the hatch and pull it shut first." |
| Top; its bolts | Back plates, hatch; top | "Lower the top on first." "Bolt the top down first." |
| **Lift up**, once the dock is in | Grilles, the top's bolts, nobody on it or under the chest | "Bring the chest up first." |
| Side covers; under-chest panel | The top's bolts, lift up | "Fit both side covers first." "Fit the under-chest panel first." |
| Belly plates, inside one first | The top's bolts, lift up; then each other in turn | "Fit the bottom belly plate first." "Fit the middle belly plate first." "Fit the top belly plate first." |
| Crane on the chest | Side covers, under-chest panel, belly plates | "Hook the crane onto the chest first." |
| Landed on the waist | Crane on the chest, upper leaves open | "Land the chest on the waist first." |
| Waist bolts; service plugs | Landed, upper leaves closed | "Bolt the chest to the waist first." |
| Crane let go; belly pulled down | All four waist bolts | – |

- **Anyone on the lift,** in the frame or in the cockpit: "Step off the lift." **Anyone inside the yellow line:** "Step out from under the chest." Both also stop it while it moves.
- **You can't shut yourself in.** Pulling the inner door to from the pilot's seat: "Climb out of the cockpit first." Pulling the hatch down on yourself: "Step out of the hatchway first."
- **While the chest hangs on the crane** nothing comes off it and the lift stays up: "Set the chest down first." Once it stands on the robot, the pendant's lamp is out and it offers nothing: the deck left
  with the chest, so the floor plate stays up over the pit. Belly plates and panel come off only at the lift.
- **To undo:** "Unhook the crane first." "Take the under-chest panel off first." The belly plates come off outside one first: "Take the top belly plate off first."
  "Take the middle belly plate off first." "Take the bottom belly plate off first." The gantry: "Open the upper leaves first." "Close the upper leaves first."
- **At the very start the lift is up and empty.** Low armour waits for the finished top, so the first answer to anything is always "Build the base on the lift first."
- **Inside a sub-assembly** the same rule holds page by page: each page waits for the pages it needs and has one line of its own. [whole.py](parts/whole.py) walks every order those pages allow. A finished
  sub-assembly made on the bench is waited for only by the step that mounts it, so bench work can be done at any time.
- **The top must wait for the back plates:** its rear edge closes the way down for their hooks.
- **Crane loads are refused when you pick them up,** so none hangs over a moving lift. Once shut, the cockpit door and hatch stay latched until the chest is on the robot.
- If one of a pair is missing, the line names that one: "Fit the right side cover first." Sockets, grilles, covers and back plates each fit only their own side.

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
| Deck and track | Deck Z12.36..12.40 between the ribs, Z12.45..12.47 over the core dock. Track \|X\| 0.58..0.69, Y−0.50..+1.25 |
| Ribs | \|X\| 1.02..1.18 below Z12.45, outside the waist bolts' line of sight; then 0.26 × 0.22, out to \|X\| 1.41..1.67. The rear one is cut back to \|X\| 1.53 at Z14.10..14.72 for the shoulder root |
| Back | Vents gone. Two **plain** plates, \|X\| 1.04..2.40, Z12.60..15.14, 0.10 thick, stay each side of the backpack. Rear face Y−1.50 up to Z14.50, then leaning forward with the approved side view to −1.14 at the top |
| Back plate hooks | \|X\| 1.10..1.35, on the beam's top at Z14.62, ending at Y−0.76, behind the lifting posts. A catch 0.08 deep drops into a slot in the beam, Y−0.86..−0.80. Straight down all the way |
| Backpack pads | As they were, each with a 60 mm lip to hook on: a slot behind its top edge, Y−1.42..−1.36. Two M24 threads a pad, \|X\| 0.82 and 0.94, Z12.80 and 14.35 |
| Backpack power | Two sockets, (±0.35, −1.12, 12.82), Ø0.12, facing back from the bar over the core's door |
| Middle of the back | Open until the core is in. Its cover belongs to the backpack |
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

**Not proven:** the ways in use plain boxes, and of the hand parts only the seat and side screens were checked, by size; what steadies the back plates' feet; how any of it feels, above all the ride; what you see from the seat in the game; strength and balance on the crane; walked
stands and rope swings; a moving floor plate and pit in the game; the wheels' motors and dips; the inside of the intake as a real space for a tool.
