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
- **One lever in the middle** turns 112°, from straight up to four o'clock. It turns a slotted disc, and the disc's eight curved slots push eight
  steel bolts outwards together, like a vault's. Each slides 50 mm and goes 37 mm into its own hole in the ring, with 22 mm of ring behind it. You see all
  eight slide from where you stand, and a narrow slot in the ring shows each one home. The slots end in a plain arc, so the bolts can't turn the lever back.
- **It is the heart's only lock.** The quarter turn and the six pins go. The coils hold the heart while the door is open, and a rubber ring
  inside the door presses it home. One mechanism replaces two, there is one closing moment, and nothing is left to foul the ring.
- **The glow still shows.** The heart's back end is hollow, with amber glass at the bottom. Eight windows round the disc look straight
  onto it, so the later priming scene can bring it up.

### What the door changes in the approved parts

| Part | Change |
| --- | --- |
| Rear ring | Still four identical quarters. A well 80 mm deep leaves a 30 mm floor round the heart's bore. Every quarter has the same two hinge pockets and two bolt holes. The light slots go; the door's windows do their job |
| The ring's eight loose bolts | Same places seen from behind, but their heads now lie flush in the well's floor. The shut door covers them |
| Heart | Same size and cell. The lock ring's pins and turn go. Its back end is hollow, with a grab bar across it. It sits 45 mm further in |
| Rear lifting pad and its two bolts | Same place for the crane. It bolts to the shut door instead of the ring, and is 0.16 × 0.18 × 0.04 |

Coils, leads, nose cover, shell, panels and front pads don't change. Loose bolts are still 20.

### Room behind the ring

**The door and lever need 0.10 m behind the rear ring's face,** so the core now ends at Y −1.24 (was −1.16). T1 lets it reach Y −1.46 and starts the
closed backpack at Y −1.50, so 0.26 m stays free. The design keeps the shorter lever: it already stands 50 mm off the ring, which is enough for a hand,
and a longer one would only hang out further.

Every other dock number stays: ring, guides, nose, bolts, services and lifting points. With no backpack on, today's dock takes it as it is.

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

Their types join the tool library (`scripts/rig_controls.gd`). The nearest thing in it is the leg clamps' `throw` handle, but past its middle the machine finishes
alone. This lever moves the bolts with your hand, round a centre that faces you.

| | Lean | Heavy door | Door lever |
| --- | --- | --- | --- |
| **You do** | Hold E on the heart's grab bar and hold W to put your weight on it; S draws it back. Your feet stay put and the mouse looks around | Hold E on the grab bar and shove with the mouse, then let go | Hold E on the lever and haul it round with the mouse, in one pull |
| **It feels** | It crawls up to each coil, then the coil snatches it away from you: 0.20, 0.32 and 0.32 m, three thumps, about 5 s in all | Slow to start, then it carries on by itself, up to 60° a second. Air slows the last 10° and it shuts with a deep, soft thud | Light for the first 26°, until the bolts reach the ring, then stiffer. The last 45° is snatched from you and slams the bolts their last 16 mm: one boom |
| **Let go** | The last coil holds it where it is | It coasts, or stops where it runs out of swing | Before the snatch, it springs back up |
| **You stand** | Beside the heart's back end, at (4.85, 14.90). The bar starts level with you and ends 0.87 m ahead | Behind the core, at (3.75, 15.05), 0.23 m outside the swing | The same spot. The grip starts at 1.64 m and ends at 1.17 m, 0.96 m from your eye |

**The push is a real push, and that costs some view.** From there you see about a quarter of the heart's length inside the core. Standing 0.9 m further forward shows half of it, but then
the heart comes towards you and the push becomes a pull. It isn't the dropped tow grip either way: you don't walk, and you pull no machine.

## What stops a mistake

**One rule: name the first thing you can do now.** A control is named only while it can move, as on the foot rig.

| What waits | It names the first of these still to do |
| --- | --- |
| Laying the bottom shell | "Bolt the chest to the waist first." |
| Sliding the nose cover down; laying the lid | The lead still out / the nose cover |
| Offering up the heart | "Hang the door first." |
| Shutting the door | "Put the heart in first." → "Push the heart home first." The door also stops on the heart itself, 52° open with one coil to go |
| The door lever | As the door → "Swing the door shut first." |
| Fitting the rear pad | As the lever → "Throw the door lever first." The lever, up, lies across the crane's place on the pad |
| The clamp bar, over the core | "Lay the lid on first." |
| Down | As the bar → "Swing the clamps over the lid first." |
| The clamp bar, back aside | "Press Up to raise the clamps first." |
| Hooking on the crane | As the rear pad → the pad still missing → "Press Up to raise the clamps first." → "Swing the clamps aside first." |
| Opening the latched door | "Pull the door lever up first." |
| Pulling the lever up with the crane on | "Unhook the crane first." |

The door can't shut without a heart, so the player never meets an empty latched door.
The front lifting pads can't cross the seams until the lid is home, so the crane has nothing to hold on an open core.
In the dock, rails of two widths and a keyed nose refuse a rolled core. The backpack waits for all four bolts and the connection.

## The rig

- **Clamps rise, then turn a quarter aside** (option A, the coordinator's choice). One bar joins the two arms, so they swing as one, 0.19 m above the
  lid. You pull it by a grip that hangs in front of the nose, from the same spot as the buttons.
- **Down and Up** are the foot rig's pair of buttons, on a small post at (4.15, 12.20), worked from (4.55, 12.15). The clamps' cylinders show.
- **The hip build is untouched.** The core's clamps and saddles are their own set on this rig; the hip has its own.
- **The core never rolls,** so the rig needs no roll ring.

**Models still to make** (Astra; the briefs come with the packets)

1. **Core clamps** (rig packet): two posts with their cylinders, two turning arms with rubber heads, the joining bar and its hanging grip.
2. **The door** (part packet, a robot part): plate, hinge barrels, windows and rubber rings, with the lever and disc as one moving node and each of the eight bolts as another.
   The library gets the three new control types, not a model: the lever, and the grab bars on door and heart, stay on the robot.

Reused as they are: `lift_buttons`, `control_post` and `cylinder`, and `t_bar` for the clamp bar's grip.

## For Look

The next picture is the pressure door. Its guide is to scale: [guide-door.jpg](guide-door.jpg), drawn by [door_guide.py](door_guide.py).

![Guide for the pressure door's concept picture](guide-door.jpg)

- **The [approved sheets](images/README.md) still rule everything but the rear end.** Ignore their pins, dished lock ring, ring slots and DOCKED view.
- **Door:** gunmetal, like the ring. Steel bolts and hinge barrels. Ochre only on the lever, the grab bars and the pads.
- **Docked, it must read at once** as a pressure door: hinge on the left, eight bolts, slotted disc, lever at four o'clock, a ring of amber behind them.
- **Outside, otherwise as approved:** a plain drum Ø0.84 × 1.60 m, nose plug Ø0.18 × 0.08, rear ring Ø0.94 × 0.11. The dock leaves 5 mm round the drum, so detail is
  cut in, never raised.

**Left possible:** the heart goes in alone, in one step, so it can later come out of the freezer. The door also opens while the core is docked, once the backpack is out of its way.

## What the next packets need

- **Part breakdown:** the shape of each bolt's nose, the sprung hinge pins, the windows' glass, the coil slots, the panels' three fixings and the nose cover's outline
  ([open list](images/README.md#still-to-settle-in-the-core-breakdown), items 3, 5, 6 and 7; the door settles 1, 2 and 4).
- **Storage:** the door is 0.80 × 0.80 × 0.20 and fits no free shelf place. It needs its own, best standing on the floor near the rig. Everything else fits as before:
  2 large, 3 medium and 7 small types.
- **Clamps:** aside, the arms stand 0.05 m off the shell. Aim for 0.10.
- **Rig saddles** appear once the chest is on the gantry, so this build doesn't use the INSERT button 3.4 m away.

## Checks

[core_checks.py](core_checks.py) (sizes, door, sight lines; about 30 s) and [core_pictures.py](core_pictures.py) (these drawings).

- Outside sizes equal the dock table, apart from the new rear limit. The door swings clear of the ring, heart, far panel, rig and clamps through all 100°, and of the dock's
  service faces once docked.
- Pulled straight back, the latched door is caught after 2 mm; with the bolts drawn it is free. The disc keeps 7 mm of metal between its slots.
- Shut, each latch bolt is 22° from the nearest dock bolt or ring joint, and each dock bolt's seat is at least 21 mm from the door, hinge and lever.
  From behind, the lever, hub and pad hide a dock bolt from at most 1% of the places in reach. The rope's real stands aren't in this check.
- All 27 bolts, plugs, slots and hinges are in reach and in plain sight standing, each with the parts that are there at its step.
- The rear end gets a little lighter: 0.031 m³ of metal leaves the ring and 0.019 m³ comes back as the door.

**Not proven:** how any of it feels; strength, above all the hinge, the slotted disc and the ring's floor; real clamp shapes; walked stands; the clamps' swing against the crane's
lines; the crane's carry, balance and hook with the door on; how the dock bolts are reached from the rope; the heart tipping while half in (the coils are meant to hold it).
