# Clamp band (`band`)

Joins a booster's top to its engine: 69 pieces, 21 part numbers (15 our own, 6 shared), 7 pages, about 9 minutes, 36 kg. Pieces and checks are in [band.py](band.py), the list in [band.csv](band.csv).
![Pulled apart](band-apart.jpg) ![Shut, and open on its keepers](band-together.jpg)

## How it works
The two flanges have edges that slope 15°. Eight **shoes** with a V-shaped mouth, one on each corner of the octagon, are drawn inward and squeeze them together. A sprung steel **strap** in two halves draws them: hinged in front, closed behind by a **handle** that swings over its middle and stays there by itself. The **rod** pulls through ten dished **cup springs**, so every closing gives the same pull.
A strap can't stretch, yet a wider ring is longer. So the shoes hang on it by a dowel and **slide along it** as it opens: all the extra length, 160 mm, comes out of the gap behind. The strap's own spring opens the band; four sprung **keepers** carry it, 22 mm clear all round.

## Pages

| Page | Pieces | Control | Joint | What you see |
| --- | --- | --- | --- | --- |
| 1 Eight shoes | 18 | Mallet | Dowel behind the strap | Eight equal shoes, four on each springy strap |
| 2 Spring link | 15 | Stack and wind | Thread, two nuts locked together | Ten dished washers vanish in a cup |
| 3 Three hinges | 8 | Push through and bend | Pins, split pins | The band hangs together and opens like a book |
| 4 Handle | 11 | Line up and screw | Driven pin, pivot screws | Two yellow grips side by side, one for each hand |
| 5 Snap it shut | 1 | Swing with both hands | Claws, over the middle, safety pin | Slack, tight, then it stays; the red pin only fits when it is right over |
| 6 Keepers (any time) | 16 | Torque wrench | Screw, sprung sliding pad | Push a pad, it comes back |
| 7 Round the engine | 0 | Carry | Lies on four pads | Let go of the handle, the band springs open; lower it over the engine's edge |

On the robot: the top comes down, hook the cup in the claws, swing the handle over, push the red pin in.

## What moves (checked against the thrust frame's real pieces)
- **Open:** the top's flange comes straight down past it from 150 mm up. The band goes on the engine the same way, from above. Widest |P| 0.746 of 0.755, clear of the arm's cheeks. **Shut:** all eight shoes hold both flanges; the jaws catch flanges still 11 mm apart.
- **Handle:** 155° from shut to thrown, 5° past the middle when shut, resting on the cradle's tongue. Thrown, the cup reaches 5 mm past the claws. It needs free space behind to Q −1.22.

## Strength, by hand
- **Pull 11.5 kN,** springs squeezed 9.8 mm, crank 97 mm, hands 0.47 m from the pivot. Hardest 15° before the middle: 191 Nm, **205 N a hand**. Shut, the pull itself holds it with 94 Nm. The strap takes 96 MPa of pull and 1070 MPa of bending round a shoe: hard spring steel, two leaves of 1.25 mm.
- **1.2 t at 3 g sideways,** 1.7 m above the joint: 35 kN and 60 kNm. The worst shoe is lifted with 12.8 kN and needs 8.3 kN in the strap with no friction at all; there are 11.5 behind and 9.8 at the front hinge. **It holds.**
- **Fore and aft** the joint is shorter: 12.9 kN with no friction, 7.9 with 0.1. It holds with ordinary friction. Without any, the springs give 3 mm until they are solid, and the strap carries it (180 kN).

## The second one
The same pieces, for either booster. Its tray lies ready and page 1 offers the choice: build it, or take the finished one. If built, both spring links are stacked in one go.

## Ready-made
Nothing.

## Not proved, and against the README
- The dowel stands 4 mm behind the strap, because the open strap leaves the last shoe early. The claw's outer corner is cut back to clear that shoe.
- Not proved: strap wear, how evenly the shoes slide, the 3 g sideways slip: friction holds 15 of the 35 kN, then the shoes' webs bear after 1.4 mm. **Two dowels in the joint would be better: for `topframe` and `thrust` to decide.** The keeper pads' way in is checked in `band.py`, because the kit already has the band in their way.
- **Keepers go lower than the band's room,** to A 0.040, inside the waist block's Q −0.57..+0.45. Their screws are the README's.
- **For `topframe`:** the jaws reach 20 mm in over the flange. Its body must stay 22 mm inside the octagon's slanting corners too; the README's P ±0.64, Q −0.48..+0.36 as a plain box would not.
- 21 part numbers against 12 to 18: six are shared hardware.
