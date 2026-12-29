# The combustion chamber

One booster engine's fire, from the injector to the ring the bell screws into. **159 pieces, 48 part numbers (39 our own, 9 shared), 15 pages, about 20 minutes, 431 kg.**
[Pulled apart](chamber-apart.jpg), [together](chamber-together.jpg), [parts list](chamber.csv), [pieces and checks](chamber.py). Interfaces are in [the README](README.md).

## How it works

The fan's air comes down round the pump. Six **guide vanes** turn it inward, the **air casing** leads it down round the injector and twelve slanted **swirler vanes** set it spinning. Fuel from the pump passes the **main valve** and runs down one pipe to the **lower fuel ring**.
From there it climbs between the ribs of the **copper liner**, inside the **cooling jacket**, which keeps the copper from melting. Two **crossover pipes** carry the warmed fuel from the jacket's hollow top ring into the injector, where eighteen **injectors** spray it into the spinning air. Two **igniters** light it.
The gas squeezes through the throat and speeds up in the **flare**. A little is let out through the **tap** and goes back up to turn the pump. That is a real engine cycle, called tap-off.

## The pages

It stands the right way up on the flare's wide end, so everything drops in from above. On the last page the crane turns it over, the way up the engine cart needs it. It then stands on its six guide vanes, level with the two pipe flanges, so it needs no stand.

| Page | Pieces | What the hands do | Joints | What you see |
| --- | --- | --- | --- | --- |
| 1 Screw ring | 8 | Press and pull | Dowel, spring, thread | Four tracks climb inside a ring; pull the knob, let go, the pin snaps in |
| 2 Wedge ring | 5 | Bolts | Dowel, screws | Its top slopes on the screw ring. Set the pair aside |
| 3 Flare | 11 | Seat and tighten | Copper ring, screws | A trumpet with a hollow ring on its neck |
| 4 Armour ring | 17 | Screw in | Thread, sunk screws | Eight spokes, then a wide ring whose lip rests on their tips |
| 5 Cooling jacket | 5 | Drop and turn | Bayonet, round seals, lock screws | Lugs go between teeth and turn 30° under them |
| 6 Copper liner | 2 | Lower in | Slide, lip, round seal | The copper funnel disappears into steel |
| 7 Air swirler | 14 | Slot in | Slots | Twelve slanted vanes between two rings |
| 8 Injector | 19 | Thread by hand | Thread | From below it looks like a shower head |
| 9 Igniters | 10 | Bolts | Seal, screws, taper thread | A cover closes over; two spark tips show below |
| 10 Air casing | 5 | Clamp round | Clamp band | Two half bands pull two lips together |
| 11 Crossover pipes | 8 | Push in | Plugs with seals | Two pipes shaped like staples |
| 12 Mounting ring | 17 | Mallet | Notches, sunk screws, driven pegs | A thick ring closes over pipes and leads |
| 13 Fuel and hot gas | 12 | Union nuts | Union nuts, copper rings, thread | Cold pipe down on one side, hot pipe up on the other |
| 14 Main valve | 10 | Turn | Staple, spindle, screws | Turn the disc edge-on and look through; the actuator hides it |
| 15 Turn it over | 16 | Crane and bolts | Sixteen screws | The wedge pair goes on, arrow to the mark: now the end leans |

Pages 1 and 2 stand apart: they can be done any time before page 15. The four small screws of page 2 must go in before page 15 covers them. On page 13 the nuts and copper rings wait loose on their threads and the pipe pushes in through them.

## What moves

- **Catch:** in by its spring, back 13.5 mm by the bell's neck or the knob. **Valve disc:** a quarter turn, clear all the way.
- **Bell:** with the README's neck and rollers it rises from below, stops 100 mm low with its rollers in the tracks' mouths, climbs through a quarter turn and is caught. Checked every 3°. Tracks are 40 mm wide for the 36 mm rollers, level for the first 3° and last 10°.
  It turns clockwise seen from below. Changing the climb or the track width makes the check fail, so it does test something.
- **Wrench room:** all twelve M16 screws of the mounting ring can be reached from below. The two main pipes leave only 1 or 2 mm beside the ones at 45° and 225°.

## The second engine

The same pieces and pages. Only page 15 differs: the wedge pair goes on nine holes further round. The flare's rim needs two painted marks, one per engine (not drawn yet), and the arrow goes to the right one. The pair then sits within 1.5 mm of where the left bell expects it.

**Ready-made catch.** Once the first pair is finished, the second screw ring offers **Swap**: its catch (pin, spring, cap, two screws and knob) and the dowel go on at once, already tested. It uses the same seven pieces from stock.
The reason: those seven go on the same way as before and the pull shows nothing new, while the page before it has just been played. The player may still build it by hand. The ring itself, the crane trip, the levelling and the four screws are never skipped: they are what makes the pair.

**Ready-made chamber.** Once the first chamber is built, the second flare offers **Swap**: the whole second chamber goes on at once.

**Seals before the funnels go in.** The jacket and the liner each stand upside down on the low bed for their round seals. Inside the chamber the grooves are out of reach.

## Ready-made

Three things: **igniter** (sealed ceramic, 115 mm), **pressure sensor** (sealed, 96 mm), **valve actuator** (sealed motor, 104 mm). Everything else is built.

## Clashes with the README, and what isn't proved

- **Outline:** wedge and screw ring lie along the leaning bell's line, so they reach radius 0.521, from the wedge ring's top (A −1.935) down, on the side away from where the bell leans. The README gives them 0.525, but names the other side and starts at A −1.95. The check allows 0.525 on the side where they really stand out.
- The valve body has a shallow saddle underneath, so it sits down over the fuel elbow. The injector cover's rim has a groove where each crossover pipe enters.
- Dowel and wedge ring come straight down on the screw ring, which stands level on the bench.
- **Agreed with `pump`:** the README gives no bearings for the pipe screws. In both files the four M10 of the valve are at the square's corners (45°, 135° ...), the three of the hot-gas flange at 90°, 210°, 330°, both from +P towards +Q.
- **To agree with `thrust`:** the guide vanes stand on the mounting ring inside radius 0.346, up to A −0.90. The barrel's bottom flange must stay outside that. Four connections wait for its wiring: two igniters, the sensor, the actuator.
- The seals of pages 5, 6 and 11 ride in with their part, so only the part's way in is checked. The jacket's turn is checked in `chamber.py`, not by the kit.
- Not proved: strength, heat, flow. The catch knob stands 13.5 mm further out while the bell is turned, so the shells must not be on yet.
- 48 numbers is above the 42 aimed for; nine of them are shared hardware. Nothing was bundled to bring it down.
