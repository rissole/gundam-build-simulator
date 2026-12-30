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
| 4 · Oil changeover | Thread both mast sockets into the block. Pilot each dark valve into the upper pair of ports, engaging its two contacts. Fit two M8 screws per valve. | Valve shoulders touch the block and both forearm seats are shut |
| 5 · Fixed gears | Hoist each wheel sideways onto a pilot. Seat eight screws per side. | Teeth point down, heads below the rims |
| 6 · Rolling gears | On the cart, index both wheels on the lower pilot and screw through to the eye. Roll in 600 mm, then jack 60 mm along the line of centres, 42.43 mm up and back. | A tooth in each gap |
| 7 · Link bushes | Slide the four bushes onto the pilots. | Flanges against the gears |
| 8 · Side links | Hoist the handed plates from either side. Press onto both bushes. | Forks point back |
| 9 · Line guides | Slide the hooks onto the inner webs along the links and fasten through the hooks. | A clear lane for two hoses and a cable |
| 10 · Axle press | Pass the screw through each slung axle. Wind the press from the side, displacing the pilots. | Equal threads at both ends |
| 11 · Thrust faces | Slide four bronze washers onto the journals. | Four bright rings |
| 12 · Elbow drums | Hoist the drums along the shafts to the washers. | Waists nearest the links |
| 13 · Axle nuts | Tighten each nut against its drum with the two-pin spanner in opposite holes. The nut has four, so shift the spanner each quarter turn. | Threads even with nuts |
| 14 · First bend | Turn the cart handwheel from 90° to 70° and back. | Bare axle ends follow the eye, links turn 10° |
| 15 · Drum caps | Start the lips inside the drums. Close with the strap wrench. Lower the supported forearm to 0° for the rams. | Four dark hubs |
| 16 · Barrel pins | Use the lift on ram page 17 to sling both rams from behind. Tap the upper pins in from outside and screw each head to the fork. | Barrels swing on pins |
| 17 · Rod pins | Align the rod eyes, tap both pins through and lock the heads. | Four flush pin heads |

The pin spanner reaches inside the rim. The strap wrench grips a smooth cap without marking it. Keep the frame supported through both pin pages. Connect the hoses on ram page 18 before powering the mast and fitting the upper shells. Test to 100° on the mast, 140° on the robot and 125° rolled out. Build the other elbow in full. Either side can lead within each page once the first tooth and gap are familiar. Each AR-253 comes sealed around a spring-loaded dry break. The two 99 mm AR-264 cartridges each enclose a factory-tested balanced poppet, spring and potted 24 V coil. The separately installed M8 screws retain them against the block.

## Handoff

Straight-arm dimensions in mm. The Ø160 cable passage turns out behind the blade at f −360, t 2300. At f −400, t 1830, the AR-264 noses enter the block at e +50 and −50. The exposed M24 hose seats move back to f −476. The two dry pins on each shoulder land in isolated feed-throughs to the cable bore at t 1800. The mast sockets sit below at t 2000. Separate galleries feed both head ports at t 1890 and both gland ports at t 1970. Ram taps at e ±145 and frame taps are Ø24 × 24. The moving guides leave e ±100, f −570 to −460 at t 3010–3050. Each Ø160 shaft has a Ø70 bore for the press screw. Keep the dark caps off until the first bend.

**Before charging,** connect both frame hoses, all four ram hoses, the coil connections and both mast lines. Prove each AR-264 spring seat closed. With the coils off, neither pressure nor return can reach a loose hose or empty tray. Keep the valves shut through mast testing and any powered descent. After closing the upper shells, use only the mast coupling head and electrical controls for the [oil changeover](frame.md#oil-changeover). The 4 mm closure disks in the drawing solids represent the blocked hydraulic sections. The open check removes each closure from the throat inside the same stock envelope.

Check mating seats, tooth flanks, ram clearance and the eye sweep with `python3 -B elbow.py draw`. The fit checks sample motion. Still to verify the cart, press and wrench access on the actual rig, flexible lines to the frame, strength, oil sealing, play and saves. In play check that misindexed gears refuse to seat, the press waits for both links and the supported first bend stops before the cart can release.
