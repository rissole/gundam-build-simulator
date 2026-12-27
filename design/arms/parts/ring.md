# Roll ring and drive

[Drawing and checks](ring.py) · [Parts](ring.csv) · [Apart](ring-apart.jpg) · [Together](ring-together.jpg)

The hollow post hangs from the bone. A bronze bush and two thrust rings let the lower plate turn on the post without carrying the arm on the gear teeth. Eight spokes connect the plate to the lower bone. Two take the walking bar. The drive on the fixed post turns a 20-tooth pinion against 90 teeth on the plate. Four and a half turns of the motor would turn the arm once, but two cast stops limit travel to 80°. The cable twists in the 160 mm passage. No oil crosses the joint.

106 pieces, 35 numbers, 21 pages, about 16 minutes of handling for one arm. The second arm repeats the work. Once the first spoke shows the pattern, fit the remaining five plain and two socket positions in any order, one spoke at a time. The lower bone needs all eight. Only the two identical 64 mm rotor bearings arrive sealed, to keep dirt out of the ground races.

## At the mast

With the ball at 3 m, the bottom of the ring is 1.26 m above the floor. Use a split support pad on the empty arm cart to leave the middle open for the retaining collar and wrench. Keep the post against the flange until the screws take over. The turning plate meets the gear at the outward stop, 20° before the centre mark. The drawings show the centre position for comparison with the lower bone.

| Page | Pieces | Hands, support and result |
| --- | ---: | --- |
| 1 Hollow post | 9 | Raise the post on the pad. Drive eight M16 screws into the foot flange from below. |
| 2 Stop block | 3 | Hold the block in one corner and seat both M10 screws. The angled ends take the load. |
| 3 Centre pin | 5 | On the bench drop the pin into the stepped bore, compress the spring under its plug and wind the yellow peg into the side. |
| 4 Pin block | 2 | Fit the built block with two M10 screws in the opposite corner. Lift the peg 16 mm and turn it 32° into the upper slot. |
| 5 Top thrust ring | 1 | Slide bronze over the post. The split pad keeps the ring up against the shoulder. |
| 6 Roll gear | 1 | Lift the toothed rim onto the outer supports. The bore clears the post screws. |
| 7 Turning plate | 2 | Lift the plate to the rim and press the journal bush up between the plate and post. |
| 8 Rim screws | 8 | Torque the eight recessed screws from below, through the plate into the gear. |
| 9 Lower collar | 10 | Slide on the second thrust ring. Clamp the collar against the post with eight M16 screws and withdraw the pad. |
| 10 First three spokes | 9 | Hold each spoke against the plate. Bolt through both recessed holes. |
| 11 Bar sockets | 6 | Align the ochre sockets opposite each other and fasten both pairs of screws. |
| 12 Close the rim | 9 | Bolt the last three spokes on. The eight threaded seats face down. |
| 13 Walk the ring | 0 | Insert the bar and walk 80° to the stop. Release the parked pin. Walk 60° back until the peg drops. Take out the bar. |
| 14 Drive foot | 2 | On the bench press the bearing into the foot. The cradle leaves the bottom clear. |
| 15 Motor poles | 13 | Seat the sleeve. Slide six wound coils and six iron shoes into the winding cradle. |
| 16 Rotor | 11 | Guide the shaft through the bearing. Fit the long key, slide the drum over it and bond eight magnets with alternating poles. |
| 17 Roll pinion | 4 | Tap in the short key from the side. Push the pinion up from below and lock the washer with its low screw. |
| 18 Spin the shaft | 0 | Turn the pinion by hand in the cradle. Watch the magnets pass the coils. |
| 19 Top bearing | 6 | Slip the bearing onto the rotor and lower the head over it. Wind in the four tie screws. |
| 20 Mesh the drive | 4 | With the centre pin holding the wheel, carry the drive in from outside. Turn the pinion to meet the teeth, lower the flange and fasten all four M8 screws. |
| 21 Drive lead | 1 | Feed the flexible lead down through the rear gland and connect the drive. Fit the bone's cap afterwards. |

## Handoff

Use the [arm interfaces](README.md). The two sockets at 70° and 250° take a 60 mm bar 180 mm into a 200 mm bore. Keep the centre pin down until the lower bone is aligned. Raise and park the peg before powering the drive. At 4.50 m ball height the lower bone brings eight M16 screws up into the spokes at radius 300 mm, starting at 22.5° with 45° spacing. The holes are tapped 28 mm deep. Leave the 160 mm passage open.

Run `python3 design/arms/parts/ring.py draw`. Check the post screws, both corner patterns, each elbow seat, indexing, socket travel, stop overruns, tooth contact and the grouped motor approach. For integration, prove the split pad's height, tool access, handoff and withdrawal at the mast. Check both grips, park and release, wrong-way attempts, a save halfway round, restart from the mark, powered travel with the pin raised, and lower bone clearance on both arms. Cart pad design, strength, motor torque, spring force, electrical routing within the motor and player reach remain open.
