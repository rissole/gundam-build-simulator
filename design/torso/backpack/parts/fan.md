# Intake fan (`fan`)

The front end of a jet engine, one in the top of each booster: 155 pieces, 38 part numbers, 13 pages, about 21 minutes. Pieces, fits and pages are in [fan.py](fan.py), the list in [fan.csv](fan.csv).
![Pulled apart](fan-apart.jpg) ![In the open, finished, and from underneath](fan-together.jpg)

## How it works

**Eighteen twisted blades** throw air down the booster to help the engine breathe. Each blade's root is wider inside than outside, so it slides down into its slot but can't fly outward; the **blade ring** shuts all the slots.
The **electric motor** sits in the hub: **twelve coils** on a toothed iron core stand still and pull **ten magnets** round with the shaft. **Eleven guide vanes** catch the spinning air, send it straight down, and carry the whole hub in the middle; the one at the back is hollow, for the power cable.
Six soft **rub strips** sit 2.8 mm from the blade tips. A **sensor** feels each tip go by. Eleven and eighteen share no factor, so the fan doesn't hum.

## Pages

| Page | Control | Joint | What you see |
| --- | --- | --- | --- |
| 1 Motor housing | Press, then screw from the side | Press fit, six sunk screws | A cone on its blunt end, a bearing in its middle, a drum with eleven slots |
| 2 Motor core | Stack on a dowel | Round dowels, spring ring | Four toothed iron rings, tooth over tooth |
| 3 Coils | Push outward from the middle | Slipped over teeth | Copper fills the drum |
| 4 Wedges and coil ring | Slide down and plug | Grooves, twelve plugs | One ring joins all the coils |
| 5 Guide vanes | Drop into two slots, one screw each | Wedge-shaped slot, screw | Every vane bridges the gap; hub and ring become one wheel |
| 6 Magnet rotor | Snap on | Magnets, band, dropped-in dowel | Built beside the drum; the magnets jump onto their flats |
| 7 Motor together | Lower in and press | Press fit, spring ring, round seal, eleven screws | Turned with two fingers, it clicks from magnet to magnet |
| 8 Fan disc | Tighten one nut | Dowel, nut, bent tab | One nut squeezes the whole shaft tight |
| 9 Fan blades | Slide in, one opposite another | Slots, a big thread, two lock screws | The fan opens like a flower |
| 10 Spinner | One long screw, then a push | Screw through the tip, glue | **First movement:** a metre of fan spins in the open, the white swirl winding inward |
| 11 Fan casing | Lower over, sunk screws | Skirt over a collar, slid-in strips | A ring closes round the tips |
| 12 Intake lip | Drop and turn | Eight lugs, a 15° turn | The grooves at the back line up |
| 13 Plugs and lifting eyes | Push through and plug | Plugs, spring clips, screws | The sensor snaps across the joint and locks the lip; the hoist takes the fan |

## What moves

- **The fan:** shaft, magnets, disc, blades, spinner. Checked through a full turn against everything that stands still. Two blades are never closer than 27 mm while one slides in.
- **The magnet rotor** going down into the drum, and **the lip** dropping in and turning home.
- **Into the booster:** about 170 kg, so the hoist lifts it. The top lies on its back, so its front is up: the fan goes down between the two armour rims, 0.12 above its seat, and slides home level. The eyes face up; it hangs 3° off level, and one hand steadies it.
- **The eight seat screws:** holes Ø13.4 at radius 0.52, first at 0°, flange 14 mm thick. A 20 mm socket on a straight extension reaches each one from above.

**Speed and pull, by hand.** At 3,000 turns a minute the tips run at 0.485 × 314 = 152 m/s. A blade weighs 0.55 kg with its middle at 0.27 m: 0.55 × 0.27 × 314² = 14.6 kN outward, 1.5 tonnes. The root's neck is 14 × 78 mm: 13 MPa, which is very little.

## The second one

The same part, all numbers and all places: left and right are equal. Its tray lies ready in build order, and page 1 offers the choice: build it, or take the finished one from the store. If built, coils, vanes and blades go in as one sweep round instead of one by one.

## Ready-made
Two bearings 30 × 62 (sealed ball bearings), the power socket (sealed connector, 80 mm), the tip sensor (sealed electronics, 111 mm). Everything else is built.

## Not proven, and clashes

- The kit sets the magnet rotor's pieces down inside the drum, which is tighter than building it beside; the pull of the magnets on the way in isn't modelled. Screw holes, grooves and hollows are cut in the solids, but the drawings show few of them.
- Air flow and motor power are believable shapes, not calculations; so is the blades' bending. Weights are sampled estimates.
- **Clash with the README, for `topframe`:** the seat flange (radius 0.54) can't pass the intake sleeve (radius 0.50), so the sleeve must go on after the fan. The front between the rims must stay open until then, and the power plug comes from behind once the fan is home.
