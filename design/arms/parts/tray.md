# Valve tray

[Stock and joints](tray.csv) · [Apart](tray-apart.jpg) · [Together](tray-together.jpg) · [Design and checks](tray.py) · [Bridge](frame.md)

**97 pieces, 22 numbers, 21 pages, about 15 minutes and 144 kg per arm.** The bed supplies three independent sliding valves. The middle valve turns the wrist vane. The other two send oil to the two wrist rams. Feed all three from the same pump. Keep the arm supported and the pump off while installing the tray.

## What moves

Across each block the ports run return, A, pressure, B, return. Two 12 mm wide lands on a Ø24 spool cover the Ø8 work ports at centre. The first 2 mm of travel takes up the overlap. Energise the outer winding to pull the spool out 11 mm. Pressure reaches B and A opens to return. Energise the inner winding alone to swap them. With neither winding live the springs centre the spool, closing A and B. Keep both windings from energising together.

Two more lands isolate the ends. A Ø4 axial bore equalises the ends past the plungers. The bronze stops limit the stroke and vent the bore through cross drillings even at full travel. The spring envelopes go from 25 mm installed to 14 and 36 mm. Use preloaded springs with free length over 36 mm and solid height below 14 mm. The collars hold the copper windings against the flats. A pair of wipers under each winding carries current from the printed strip. The forearm feed also powers the cooler socket on the wing.

Follow the [supported handover](frame.md#oil-changeover). Leave all three spools centred during reversible elbow drive. For wrist work support the elbow, stop the pump, isolate the elbow with both AR-264 seats and confirm closure before using the normal pressure and return direction. The pump and cooler must accommodate neutral with all work ports closed. Do not switch the elbow or pump under load.

## Assembly

Build the tray in jaws that grip the two short ends of the casting. Turn the bench over after the rear fittings. The bench needs removable stops to centre the unloaded spools, forks to hold spring preload until the poles engage and a test connection to exercise each port before the lift. Parts and tools for every slot are in the stock table. Repeated ports, ends and fasteners accept any copy of their own number. The two ram blocks interchange. Only the twist block has all five passages on the bed face.

| Page | New pieces | Action and target |
| --- | ---: | --- |
| 1 · Valve bed | 1 | Hoist the casting into the jaws with the pilot holes up. Clamp both ends before releasing the sling. |
| 2 · Oil spigots | 4 | Wind the four tails into the recessed threads. Put the pin spanner into the shoulder holes and seat the tapers. |
| 3 · Power feed | 3 | Slide the plug into its keyed recess, feeding the long terminal down the small bore. Sink two M6 heads below the contact face. |
| 4–5 · Pump socket and strip | 2 + 4 | Turn the bed over. Tap the socket into the side wing with the key towards the elbow. Lower the printed strip onto the rear terminal and tuck the side contact against the socket. Clip the strip flat and tighten its four screws. |
| 6 · Oil galleries | 11 | Grease three grooves under each ram block and five under the twist block. Press a packing into each groove. |
| 7–8 · Valve blocks | 3 + 12 | Lower each block with both hands. Use a bench finger to hold each down while starting four long screws. Tighten opposite corners in turn. Keep the ram hose ports facing up. |
| 9 · Balance spools | 3 | Oil each spool. Slide through from the outside until both plungers project equally. Move each both ways by hand and return to the bench stops. |
| 10 · Armature tubes | 6 | Pass a tube over each plunger. Tighten the shoulder on the flats. |
| 11–13 · Springs, stops and poles | 6 + 6 + 6 | Feed springs into the tubes. Centre the vented stops on the fork mandrels. Use the recessed hex to draw the poles onto the stops and compress the springs. Withdraw the forks after the threads carry the load. |
| 14–15 · Windings and collars | 6 + 6 | Slide each bobbin over its pole to the wipers. Wind the collar up to the bobbin with the pin spanner. |
| 16 · Spool travel | 0 | Couple the bench to the rear tails, plug and four front ports. Hold each winding test in turn. The paired flags must swap and settle on release. Vent and uncouple before lifting. |
| 17–19 · Eyes, bars and feet | 4 + 2 + 8 | Thread in the lifting eyes. Clamp the grab bars from the sides. Fit each foot with two M10 screws, reaching beside the bar. |
| 20 · Bridge pilots | 0 | Hook all four eyes before opening the jaws. Lift the prepared tray to the level forearm. Pull down by either bar while the hoist carries the weight. Guide the tray onto all four pilot shoulders. |
| 21 · Pilot screws | 4 | Drive the four M12 screws from above into the posts. Only then let the sling go slack and remove the hooks. |

## Connections

Use the [arm axes](README.md#forearm-connections) in metres. At 90° elbow bend on the locked cart, lower the tray 0.600 along −f. Keep the four hooks at e ±0.169, f 0.400, t 3.814 and 4.174. Either Ø40 bar at e ±0.425, f 0.300 lies level between t 3.836 and 4.164. The floor ends at t 4.202 above the wrist flange. The general tray body stays inside e ±0.445 and f 0.250–0.552.

- Ø31 pilot bores take the posts with 50 mm left. The Ø22 tails engage 4 mm later. All four project 46 mm, with Ø14 clear through. The five pins and key enter the contact block over the last 7 mm.
- The bed seats on the shoulders at f 0.250. The C-12050 heads bear at f 0.321. Each screw enters its pilot 29 mm with 10 mm to spare. Keep the driver lanes at e ±0.202, t 3.916 and 4.122 clear.
- The rear ports follow the exact four bridge centres in frame.TRAY. Both ram pairs face forward at f 0.540 with A at e −0.028 and B at +0.028. Use t 3.870 for the rear ram, 4.130 for the outside ram. The rams supply four M16 × 1.5 swivel tails with 16 mm engagement and Ø8 through.
- At e 0.310, f 0.355, t 4.000 the cooler lead enters along −f, key towards the elbow. Keep the Ø80 socket face clear. The two potted connectors AR-383 and AR-384 are the only sealed purchases. Their insulated contacts have to exclude oil. The power strip is a formed conductor laminate. The six coils, poles, stops and springs are separately fitted.

## Evidence and next checks

Run `python3 -B tray.py draw` here. The design checks sample the four separate gallery routes, 15 block ports, directional paths in three spool positions, 45 spring lengths, both keyed connectors, 61 bridge positions and four Ø22 driver routes. The kit tests installation order and solid movement. The spring cylinders show installed envelopes. Their length changes analytically during the sweep. The drawings omit subtractive cuts. Use the script for bores, contacts and clearances.

Test the actual upper shells, hook access, four slings, cart and jaws together. Verify the pilot taper catches under small offsets before the first oil lip touches. Verify the live sleeve seals, pole thread, spring preload, spindle clearance, short-circuit prevention, pressure relief and stop loads separately. In play, check reaching both bars, refusing a misaligned pull, preventing a premature release, holding partial progress through reload, swapping compatible valve blocks, refusing the wrong block and cueing the test connections. No rendered or player review.

Recovery in [Current shift](../../game/handoff/swarm/board.md#current-shift) and [Dispatch and recovery](../../game/christmas-swarm-plan.md#dispatch-and-recovery).
