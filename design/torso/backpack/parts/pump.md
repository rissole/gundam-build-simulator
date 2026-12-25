# Turbopump (`pump`)

The heart of a booster engine: 108 pieces, 41 part numbers, 14 pages. Pieces, fits and pages are in [pump.py](pump.py), the list in [pump.csv](pump.csv).
![Pulled apart](pump-apart.jpg) ![In the open, and finished](pump-together.jpg)

## How it works

Hot gas comes in at the bottom, runs round the **hot scroll** and through the slanted vanes of the **nozzle ring** onto the twenty blades of the **turbine**. The spent gas leaves through the windows of the exhaust ring into the air stream.
The turbine turns one **shaft**. At its top end the **inducer** screws itself into the fuel and feeds the upper **impeller**, which throws the fuel outward; the **return ring** leads it back to the middle, and the lower impeller throws it again.
The **volute**, a pipe that widens all the way round, turns that speed into pressure. The **middle frame** holds the two bearings and keeps hot and cold apart: a finned sleeve on the hot side, a sprung carbon ring on the cold side.

## Which way up

Fuel end **up** on the bench: the turbine lies flat, the shaft stands on it and everything drops over the shaft, so no stand is needed. At page 12 the pump is **turned over** once, onto its inlet pipe and the broad rib behind it, and the hot end is closed from above. It goes to the engine cart that way up.

## Pages

| Page | Control | Joint | What you see |
| --- | --- | --- | --- |
| 1 Turbine wheel | Slide in | Slots, one spring ring | Twenty blades drop into a disc; one ring locks them all |
| 2 Shaft | Mallet and screws | Pins, screws | A shaft standing on its wheel like a spinning top |
| 3 Middle frame | Lower over the shaft | Pins, screws, a trapped shield | A cage round the blades, then the frame with three feet |
| 4 Bearings | Press in | Press, spacers, spring ring, quarter turn | Two bearings far apart; a sensor looks in from the side |
| 5 Cold seal | Squeeze and screw | Carbon face seal, round seal, sunk screws | The spring pushes back until the cover is down |
| 6 Impellers | Line up and slide | Splines, key, locknut, tab washer | The locknut pulls the shaft up and the turbine lifts 5 mm off the bench |
| 7 Spin it | Spin | (test) | Flick the inducer: turbine and impellers turn together, the sensor's lamp blinks |
| 8 Volute | Lower and seat | Round seal, pins | The snail comes down over both impellers |
| 9 Return ring | Close from both sides | Two halves, a pin each | The halves close between the impellers |
| 10 Upper housing | Long screws | Eight M8 × 100 through three layers | The upper impeller disappears |
| 11 Inlet elbow | Quarter turn | Lugs under a collar, one lock screw | Its pipe is the handle; it swings to the front |
| 12 Nozzle ring | Turn over | Laid in, one pin, copper ring | The vanes sit over the blades; the wheel still turns |
| 13 Hot scroll | Screws | Eight M8, crushed copper ring | The second snail, shrinking this time |
| 14 Outlet pipe | Clamp | Two-half clamp, round seal | Fuel flange and gas flange side by side |

About 14 minutes by the kit's count. The return ring is in halves because it sits between two impellers that are already tight on the shaft; that is what lets the player spin everything in the open first.

## What moves

- **The rotor:** disc, blades, blade ring, shaft with its pins and screws, both sleeves, inner spacer, impellers, spacer, key, inducer, tab washer and locknut. Checked through 54° (three blades) against every other piece of the finished pump.
- **The inlet elbow:** checked dropping in a quarter turn off and swinging home. One lug is wider, so it can't go in back to front.

## The second one

The same part, all numbers and all places. Its tray lies ready in build order, and page 1 offers the choice: build it, or take the finished one from the store. If built, the blades go in as one sweep round the disc instead of one at a time.

## Ready-made
Two bearings 30 × 62 (sealed ball bearings) and the speed sensor (sealed electronics, 60 mm). Everything else is built.

## Not proven

- The kit puts both impellers down at once. The spacer between them is therefore listed under `fits`, and `in_turn()` in pump.py checks that stack in the player's order instead.
- The hot scroll's pipe has a flat milled on top where it passes under the exhaust ring.
- Turning the elbow is checked in 21 steps. The turning over, and the 5 mm rise of the rotor on page 6, are drawn at rest only.
- The weight, about 73 kg, is a sampled estimate: turning it over needs both hands or the hoist, which `thrust` should decide.
- Flow, pressure and speed are believable shapes, not calculations. Fuel holes and cavities are cut in the solids but the drawings don't show cuts.

## Against the README's numbers

- **"Inside radius 0.30" can't hold** with the outlet flange where it is. Its outer corner reaches 0.33 and the pipe clamp above it, at A −0.735, reaches 0.32. That leaves 0.07 to the barrel. The feet reach 0.37, as given.
- **Bolt places the README leaves open** are set as `chamber` has them now. Outlet: four at 45°, 135°, 225° and 315° round the flange's middle. Hot gas: three at 90°, 210° and 330°, where a key reaches all of them. The holes in both pump flanges are M10 threads, 16 and 14 mm deep, right through.
- `thrust`'s brackets are checked as blocks 80 × 98 × 40 mm on top of the feet, and its barrel as a plain tube; the pump goes up into them from below without touching.
