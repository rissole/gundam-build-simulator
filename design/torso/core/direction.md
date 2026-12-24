# Power core: how it is built (checkpoint 1)

**Status:** 2026-12-25. The user approved the parts design ("the parts design is good") and asked for a new seal: "a round, hinged
pressure door (or pressure hatch), with a central-lever, multi-point latch". **The door and the build round it are new here and not yet
approved.** No part numbers yet.

**In short:** you build the core like an open cupboard. The far side goes on first and your side stays open, so you see everything
until the end. **The moment:** you push the glowing heart in through the coils, three of them snatching it from your hands with a
thump, swing a thick round door shut on it, and throw one lever that drives eight bolts home at once.
24 parts, 20 loose bolts, about 14 minutes (estimate).

![The core pulled apart](core-apart.svg)

## The door

![The door to scale, and where you stand](core-door.svg)

- **Round and thick:** Ø0.79 and 80 mm thick, 71% of the core's back. It sinks into a well in the rear ring. That is as big as it can
  be: 21 mm of ring is left inside the four dock bolts.
- **Hinged on the far side,** by two barrels either side of the west dock bolt. It opens 100° towards you and stands clear of the
  heart, the clamps and your view.
- **One lever in the middle** turns 112°, from straight up to four o'clock. Eight steel bolts slide out from the hub together, 50 mm
  each and 37 mm into the ring. Nothing covers them, so you see all eight move from where you stand. Shut, the hub is on dead centre, so the bolts can't push it back.
- **It is the heart's only lock.** The quarter turn and the six pins go. The heart rests in the coils and the door presses it home. One
  mechanism replaces two, there is one closing moment, and nothing is left to foul the ring.
- **The glow still shows.** The heart's back end is hollow, with amber glass at the bottom. Eight windows round the hub look straight
  onto it, so the later priming scene can bring it up. The shut lever covers none of them.

### What the door changes in the approved parts

| Part | Change |
| --- | --- |
| Rear ring | Still four identical quarters. A well 80 mm deep leaves a 30 mm floor round the heart's bore. Every quarter has the same two hinge pockets and two bolt sockets. The light slots go; the door's windows do their job |
| Heart | Same size and cell. The lock ring's pins and turn go. Its back end is hollow, with a grab bar across it. It sits 45 mm further in |
| Rear lifting pad | Same place for the crane. It bolts to the shut door instead of the ring, and is 0.16 × 0.18 × 0.04 |

Coils, leads, nose cover, shell, panels, front pads and all 24 bolts are unchanged.

### Room behind the ring

**The core needs 0.14 m kept clear behind the rear ring's face: 0.10 for the lever and hub, 0.04 of air.** In robot terms, no backpack
part may come forward of Y −1.28 over X ±0.50, Z 11.46 to 12.44. The lever stands 50 mm off the ring so a hand fits behind it.

- The core's rear limit moves from Y −1.16 to −1.24. Every other dock number stays: ring, guides, nose, bolts, services and lifting
  points. With no backpack on, today's dock takes it as it is.
- The backpack in the game today already leaves this room (its nearest part is at Y −1.30, below Z 11.50). Its written envelope, which starts at Y −1.20,
  does not. T1 settles the shared numbers.

## The build

![Building it on the heavy module rig](core-build.svg)

| | Step | Control | Last used |
| --- | --- | --- | --- |
| – | *Before: the chest's service plugs* | By hand | |
| 1 | Lay the bottom shell on the rig's four pads | Carry, both hands | Everywhere |
| 2 | Far panel, then the rear ring in four quarters | Bolts, 11 | Chest to waist |
| 3 | Hang the door; its sprung hinge pins snap in | Carry, both hands | Step 1 |
| 4 | Join the heart's three pieces | Workbench stand: turn and tilt | Hip cylinders |
| 5 | Four coils into their slots, plug in their leads, slide the nose cover down | By hand, no bolts | Chest services |
| 6 | **Push the heart in** | **Lean** (new) | Never |
| 7 | **Swing the door shut** | **Heavy door** (new) | Never |
| 8 | **Throw the lever: eight bolts boom home** | **Door lever** (new) | Never |
| 9 | Rear lifting pad, then the near panel | Bolts, 5 | Step 2 |
| 10 | Lay the lid on; it sits 6 cm high | Carry, both hands | Step 3 |
| 11 | Swing the clamps over the lid | Grab handle, on the bar that joins them | Waist lock pins |
| 12 | **Press the lid home;** its catches snap shut along both seams | Down button: press and watch | Foot rig lift |
| 13 | Two front lifting pads, across the lid's seams | Bolts, 4 | Step 9 |
| 14 | Raise the clamps | Up button | Its pair, step 12 |
| 15 | Swing them aside | Grab handle | Step 11 |
| 16 | Ride the core to the robot's back | The crane, as today | Chest |
| 17 | Slide it into the dock | Hold C, as today | Chest |
| 18 | Four bolts in the rear ring, from the rope as today | Bolts, 4 | Step 13 |
| 19 | Connect the power | One press, as today | |
| – | *After: the crane fetches the backpack* | The crane | Step 16 |

**Checked against the user's rules.** No two neighbouring steps share a control, and bolts never come back to back. Each control works
one mechanism: the bar only swings the clamps, and Down only squeezes. Each direction has its own input: Down and Up are two buttons, and the hand controls
go both ways with your hand. The door lever is the section's only lever. The three new controls also differ from each other: a held key, a shove you
let go of, and one long pull.

![Into the robot](core-install.svg)

### Three new controls

They join the tool library (`scripts/rig_controls.gd`), because nothing in it fits these motions.

| | Lean | Heavy door | Door lever |
| --- | --- | --- | --- |
| **You do** | Hold E on the heart's grab bar and hold W to put your weight on it; S draws it back. Your feet stay put and the mouse looks around | Hold E on the grab bar and shove with the mouse, then let go | Hold E on the lever and haul it round with the mouse, in one pull |
| **It feels** | It crawls up to each coil, then the coil snatches it away from you: 0.20, 0.32 and 0.32 m, three thumps, about 5 s in all | Slow to start, then it carries on by itself, up to 60° a second. Air slows the last 10° and it shuts with a deep, soft thud | Light until the bolts reach the ring at 25°, then stiffer as they draw the door in. The last 15° is snatched from you: eight bolts, one boom |
| **Let go** | The last coil holds it where it is | It coasts, or stops where it runs out of swing | Before the snap, it springs back up |
| **You stand** | Beside the open side, at (4.65, 14.00). About half of the heart's length inside the core is in view all the way | Behind the core, at (3.75, 15.05), 0.23 m outside the swing | The same spot. The grip starts at 1.64 m and ends at 1.17 m, 0.96 m from your eye |

The push is not the dropped tow grip: you don't walk, and you pull no machine.

## What stops a mistake

| If you try to | It says |
| --- | --- |
| Lay the bottom shell before the chest is bolted on | "Bolt the chest to the waist first." |
| Slide the nose cover down with a lead out, or lay the lid without the cover | Names the lead or the nose cover to fit |
| Offer up the heart with no door on, or with the door shut | "Hang the door first." / "Swing the door open first." |
| Shut the door on a heart that isn't home. It also stops on it: 52° open with one coil to go | "Push the heart home first." |
| Throw the lever with the door open | "Swing the door shut first." |
| Fit the rear pad, or hook on the crane, with the lever up. The lever lies across the crane's place on the pad | "Throw the door lever first." |
| Open a latched door | "Pull the door lever up first." |
| Press Down with the clamps aside | "Swing the clamps over the lid first." |
| Swing the clamps while they press | "Press Up to raise the clamps first." |
| Hook on the crane with the clamps over the core | "Swing the clamps aside first." |

The front lifting pads can't cross the seams until the lid is home, so the crane has nothing to hold on an open core.
In the dock, rails of two widths and a keyed nose refuse a rolled core. The backpack waits for all four bolts and the connection.

## The rig

- **Clamps rise, then turn a quarter aside** (option A, the coordinator's choice). One bar joins the two arms, so they swing as one, 0.19 m above the
  lid. You pull it by a grip that hangs in front of the nose, from the same spot as the buttons.
- **Down and Up** are the foot rig's pair of buttons, on a small post at (4.15, 12.20), worked from (4.55, 12.15). The clamps' cylinders show.
- **The hip build is untouched.** The core's clamps and saddles are their own set on this rig; the hip has its own.
- **The core never rolls,** so the rig needs no roll ring.

**Models the rig and controls need** (for Astra; the briefs come with the rig packet)

1. **Core clamps:** two posts with their cylinders, two turning arms with rubber heads, the joining bar and its hanging grip.
2. **Door latch:** hub, lever, eight links, bolts and guides, with the lever and each bolt as its own moving node. It joins the library
   as `door_lever`, sized here for the core's door. The door's plate, hinge and windows are a robot part and come with the part packet.

Reused as they are: `lift_buttons`, `control_post`, `cylinder`, and `t_bar` or `grab_handle` for the hand bars.

## For Look

The next picture is the pressure door. Its guide is to scale: [guide-door.jpg](guide-door.jpg), drawn by [door_guide.py](door_guide.py).

![Guide for the pressure door's concept picture](guide-door.jpg)

- **The [approved sheets](images/README.md) still rule everything but the rear end.** Ignore their pins, dished lock ring, ring slots and DOCKED view.
- **Door:** gunmetal, like the ring. Steel bolts, links and hinge barrels. Ochre only on the lever, the grab bars and the pads.
- **Docked, it must read at once** as a pressure door: hinge on the left, eight bolts, hub, lever at four o'clock, a ring of amber behind them.
- **Outside, otherwise as approved:** a plain drum Ø0.84 × 1.60 m, nose plug Ø0.18 × 0.08, rear ring Ø0.94 × 0.11. The dock leaves 5 mm round the drum, so detail is
  cut in, never raised.

**Left possible:** the heart goes in alone, in one step, so it can later come out of the freezer. The door also opens while the core is docked, if the backpack is open.

## What the next packets need

- **Part breakdown:** the wedge on each bolt's nose, the sprung hinge pins, the windows' glass, the coil slots, the panels' three fixings and the nose cover's outline
  ([open list](images/README.md#still-to-settle-in-the-core-breakdown), items 3, 5, 6 and 7; the door settles 1, 2 and 4).
- **Storage:** the door is 0.80 × 0.80 × 0.20 and fits no free shelf place. It needs its own, best standing on the floor near the rig. Everything else fits as before:
  2 large, 3 medium and 7 small types.
- **Clamps:** aside, the arms stand 0.05 m off the shell. Aim for 0.10.
- **Rig saddles** appear once the chest is on the gantry, so this build doesn't use the INSERT button 3.4 m away.

## Checks

[core_checks.py](core_checks.py) (sizes, door, sight lines; about 30 s) and [core_pictures.py](core_pictures.py) (these drawings).

- Outside sizes equal the dock table, apart from the new rear limit. The door swings clear of the ring, heart, far panel, rig and clamps through all 100°.
- Shut, each latch bolt is 22° from the nearest dock bolt or ring joint, and every dock bolt keeps at least 45 mm to the door, hinge and lever.
- All 27 bolts, plugs, slots and hinges are in reach and in plain sight standing, with the door in place.
- The rear end gets a little lighter: 0.031 m³ of metal leaves the ring and 0.020 m³ comes back as the door.

**Not proven:** how any of it feels; strength, above all the hinge and the ring's floor; real clamp shapes; walked stands; the clamps' swing against the crane's
lines; the crane's carry and balance with the door on; how the captive bolts are reached from the rope; the heart tipping while half in (the coils are meant to hold it).
