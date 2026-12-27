# Geared elbow

[Parts and tools](elbow.csv) · [Apart](elbow-apart.jpg) · [Together](elbow-together.jpg) · [Fit and motion](elbow.py)

Two [rams](ram.md) push on the tails of the links. The links hold two hollow axles 500 mm apart. Each side carries the same 36-tooth wheel twice. One bolts to the blade. The other rolls around it, turning the [forearm eye](frame.md) through twice the angle of the links. In the straight reference pose a tooth points down. Index the lower wheel one bolt hole, 45°, from the upper pattern to put a gap at the top. The bronze bushes turn on the shafts. The drums bear on separate thrust washers. A waist behind each rim lets the ram gland pass at full bend.

## Build on the mast

Centre the [roll ring](ring.md) and lift the ball to 4.50 m. Bring the frame on the cart with the forearm at 90° and the links at 45°. The parts drawings use the straight reference pose. Each row waits for the previous one. Use the torque wrench on the socket screws. Every screw, bush, washer and pin goes in separately.

| Page | Work and support | Check |
| --- | --- | --- |
| 1 · Roll plate | Jack the plate up on the split pad. Bolt upwards into the eight spokes before lifting the blade. | Eight heads at 2.74 m, 25 mm engaged |
| 2 · Lower bone | Sling the forks and jack the blade up under the plate. | Eight heads disappear into pockets |
| 3 · Tie screws | Tighten eight long screws from below into the plate. Lower the jack. | Flat seam and clear cable bore |
| 4 · Mast sockets | Thread two breakaways into the back with a spanner. | Shoulders seat against the block |
| 5 · Fixed gears | Hoist each wheel sideways onto a pilot. Seat eight screws per side. | Teeth point down, heads below the rims |
| 6 · Rolling gears | On the cart, index both wheels on the lower pilot and screw through to the eye. Roll in 600 mm, then jack 60 mm along the line of centres, 42.43 mm up and back. | A tooth in each gap |
| 7 · Link bushes | Slide the four bushes onto the pilots. | Flanges against the gears |
| 8 · Side links | Hoist the handed plates from either side. Press onto both bushes. | Forks point back |
| 9 · Line guides | Slide the hooks onto the inner webs along the links and fasten through the hooks. | A clear lane for two hoses and a cable |
| 10 · Axle press | Pass the screw through each slung axle. Wind the press from the side, displacing the pilots. | Equal threads at both ends |
| 11 · Thrust faces | Slide four bronze washers onto the journals. | Four bright rings |
| 12 · Elbow drums | Hoist the drums along the shafts to the washers. | Waists nearest the links |
| 13 · Axle nuts | Tighten each nut against its drum with the pin spanner in the two opposing holes. | Threads even with nuts |
| 14 · First bend | Turn the cart handwheel from 90° to 70° and back. | Bare axle ends follow the eye, links turn 10° |
| 15 · Drum caps | Start the lips inside the drums. Close with the strap wrench. Lower the supported forearm to 0° for the rams. | Four dark hubs |
| 16 · Barrel pins | Use the lift on ram page 17 to sling both rams from behind. Tap the upper pins in from outside and screw each head to the fork. | Barrels swing on pins |
| 17 · Rod pins | Align the rod eyes, tap both pins through and lock the heads. | Four flush pin heads |

The pin spanner reaches inside the rim. The strap wrench grips a smooth cap without marking it. Keep the frame supported through both pin pages. Connect the hoses on ram page 18 before powering the mast and fitting the upper shells. Test to 100° on the mast, 140° on the robot and 125° rolled out. Build the other elbow in full. Either side can lead within each page once the first tooth and gap are familiar. The only sealed purchases here are two AR-253 sockets with captive shutoff valves.

## Handoff

Straight-arm dimensions in mm. The Ø160 cable passage turns out behind the blade at f −360, t 2300. At f −400 the frame feed and return ports sit at e +50 and −50, t 1830, with rig sockets below at t 2000. Separate galleries feed both head ports at t 1890 and both gland ports at t 1970. Ram taps at e ±145 and frame taps are Ø24 × 24. The moving guides leave e ±100, f −570 to −460 at t 3010–3050. Each Ø160 shaft has a Ø70 bore for the press screw. Keep the dark caps off until the first bend.

Check mating seats, tooth flanks, ram clearance and the eye sweep with `python3 -B elbow.py draw`. The fit checks sample motion. Still to verify the cart, press and wrench access on the actual rig, flexible lines to the frame, strength, oil sealing, play and saves. In play check that misindexed gears refuse to seat, the press waits for both links and the supported first bend stops before the cart can release.
