# Booster drive: hand wheel, worm and arm gears

[gears.py](gears.py), [gears.csv](gears.csv). Pictures: [apart](gears-apart.jpg), [together](gears-together.jpg). 129 pieces, 45 part numbers (30 our own, 14 bought by size), 12 pages, about 17 minutes of handling, 218 kg.

**How it works.** Canal gates and big valves are wound like this. The **hand wheel** turns a **worm**, a steel drum with one long thread. Each turn moves the bronze **worm wheel** on by one tooth of its thirty. The worm wheel sits on a **cross shaft** in three lengths, 4.7 m from arm to arm. At each end a small **pinion** walks along seven teeth on the arm's sleeve, and both arms swing apart together. One pair of **bearings** in the bridge takes the worm's push both ways. Rubber **stars** in two couplings let the shafts stand 3 mm out of line. A star has a slot on top, so a side shaft can lie in it with its nose before the outer claws close it.

## Pages
| Page | Pieces | Control | Joint | What you see |
| --- | --- | --- | --- | --- |
| 1 Gear case | 4 | Slide in | Press fit, two screws from inside | A green trough stops against the spine's front |
| 2 Worm wheel (bench) | 8 | Bolts | Rim screwed to its hub | A gold ring of teeth with a hollow face |
| 3 Middle shaft | 12 | Push in | Key, clamp rings, lip seals, spring rings | Hold the wheel in the trough; the shaft goes in from one side and comes out on the other |
| 4 Worm | 4 | Wind in | Key, collar, spring ring | Lowered over the trough's edge, then it pulls itself forward over the gold teeth |
| 5 Bearing bridge | 13 | Nut | Two bearings, one M36 nut, cap | From here the shaft turns but can't slide |
| 6 Arm gears | 20 | Bolts | Sunk screws into the sleeve's flange | Seven teeth on half a ring at each arm, then a bracket beside it |
| 7 Couplings | 8 | Push on | Key, claws, rubber star, slit and screw | Claws and an ochre star on both ends of the middle shaft; the star's slot looks up |
| 8 Side shafts | 22 | Lay in | Nose in a slot, split bracket, key, nut in a hollow | The shaft's nose drops into the star, its pinion into the teeth; a cap shuts over the bearing. The outer claws, waiting on the shaft, slide home: three shafts become one |
| 9 Dial, and a first turn | 5 | Turn | Slit and screw | Turn the bare shaft once by hand: one gold tooth, both arms 4° |
| 10 Oil and hood | 11 | Seal | Gasket, felt, screws, plug | The hood closes over the worm; oil goes in through the roof's big hole |
| 11 Hand wheel (bench) | 17 | Screw in | Spokes in threads, rim quarters lapped on them | A yellow ring 0.64 m wide |
| 12 Hand wheel on | 5 | Nut | Key, washer, nut, grip pin | After the spine's **rear cover**. Twelve turns open the machine like a gate |

## What moves
- **Ratio:** worm 1:30, bevels 16:48, together **90:1**. One turn is **4.0°** of the arms; **48° is 12 turns**. The cross shaft and the pointer turn 144°.
- **Hand force:** boosters 2.5 t each, their middle 0.9 m from the post, greased bronze bushes (friction 0.08): 443 Nm an arm, 311 Nm at the worm wheel, 5.4 kN on the worm, 57 Nm at the hand wheel: **186 N at the rim, 93 N a hand**. With hardly any oil, 284 N.
- **It can't be driven back.** The thread climbs only 0.78°. A load could turn it only if friction were below 0.014; oiled steel on bronze has 0.05 or more, 3.7 times that. The price is that only 18 % of your work reaches the arms.
- **Stress:** pinion teeth 134 MPa, bronze teeth 27, side shaft 18. 3 mm out of line is 0.11° at a coupling.
- **Checked:** both gear pairs, right and left, every 2° of 0..48: never more than 0.3 mm into each other, and still in mesh every 6° (turned a little too far, they touch both ways). Turning parts clear everything here. Every piece passes the finished spine on its way in; all but shaft, seals, bearings and rings of page 3 come from behind.

## Ready-made
**Shaft seal** (rubber lip on a spring, 72 mm) and **ball bearings** 50×90, 40×80, 35×62: ground and sealed in a factory. All fist-sized. Everything else is built.

## Clashes and requests
1. **The worm wheel's axle is only 70 mm behind the spine's front plate** (Y−1.62 against −1.55). With centres 0.20 apart the worm wheel can only be Ø0.124, so the worm is Ø0.29. It works and looks good, but costs hand force: 30 mm more room would save about half.
2. **Sleeve flange** (README, radius 0.135) itself reaches Y−1.485, in front of −1.50. Our teeth and shoe stop at −1.501.
3. The README's bevel height fits teeth only 16 mm wide and 5.6 mm tall. That is enough for this load.
4. **whole.py** swings only pieces called "Arm gear". The ten screws in them must swing too: use `gears.ARMGEAR`.
5. `arms`: keep the sleeve's inner side free from Z 13.33 to 13.48. The end bracket's two M12 threads are promised in spine.md but not drawn there.

## Not proven
Teeth are checked as shapes, not as cut metal; wear, noise and the real friction are guesses. The arms' own file didn't exist yet: sleeve and flange are the README's numbers. No stop at either end of the swing: the arms or the chest must give it. 44 part numbers is over the 38 asked for: 14 are hardware or bearings. Tool room was judged by eye, not checked.
