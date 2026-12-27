# Forearm frame

[Parts and tools](frame.csv) · [Apart](frame-apart.jpg) · [Together](frame-together.jpg) · [Solids](frame.py) · [Joint checks](frame_fit.py)

The two windowed rails carry the wrist from the lower [elbow](elbow.md) eye. The heel closes the back and the valve bridge closes the front. Two pipes cross the open spine between them. The bridge feeds the elbow from the cooler pump and takes two separate passages down to the wrist. One passage bends round the central cable bore. The oil stays in the arm.

## Build on the cart

Keep the back down. Set the eye in V blocks with a removable mandrel through the bore. Hold the heel by its ends with the underside accessible. Use a hoist on both castings, the two rails, the bridge and the wrist seat. Lock the cart before turning any fastener.

| Pages | Pieces | Work, support and visible result |
| --- | ---: | --- |
| 1–2 Eye and heel | 2 + 2 | Lower the eye and heel against separate stops. Wind the two bronze bushes in from below with a pin spanner until both shoulders lie flush. |
| 3–4 Rails | 2 + 16 | Clamp the rails from opposite sides. Seat eight M16 screws per rail below the outside face. Release the side clamps once the windows align. |
| 5–6 Elbow pipes | 4 + 2 | Stick the first packings to the heel with grease. Slide the pipes into the bores. Seat the second pair of packings on the exposed tips. |
| 7–8 Valve bridge | 1 + 8 | Lower the bridge over both tips. Keep the sling tight until eight M16 screws draw the bridge flat. |
| 9–11 Tray seats | 4 + 4 + 4 | Thread the four taper pilots into the bridge. Grease the face packings. Wind each oil socket home with the ring spanner. |
| 12–13 Tray connector | 4 + 3 | Compress each lip through the mouth until it opens into its groove. Press the keyed connector into its bore and sink the two M8 heads. |
| 14–16 Wrist seat | 4 + 1 + 8 | Grease two gallery seals into their pockets. Tap the dowels halfway in. Jack the seat along the dowels and torque eight M20 screws below the mating face. |
| 17–18 Cooler arms | 2 + 8 | Fit each arm with two hands. Clamp by the web and tighten four M12 screws from outside. The end pads line up. |
| 19–20 Pump lines | 4 + 2 | Hold each packing with grease. Start each pipe by hand and tighten its shoulder with an open spanner. Snap a lip into each outer socket. |

Build the second arm in full. Once the first rail shows the bolt pattern, either rail, pipe or pair of sockets can lead within its page. Only AR-342 comes as a sealed unit. Its five insulated contacts are potted against oil in a 108 mm block. The galleries are cored into their individual castings.

## First movement

Index the two rolling gears on the cart. At ball height 4.50 m the forearm arrives level, elbow at 90°. Support the flat heel at f −0.30, t 3.90–4.20, e ±0.14. Roll the last 600 mm in horizontally with the pad at 0.854 m. Jack up and back 42.43 mm each way along the 45° line between centres. The pad ends at 0.896 m. Keep both axes piloted while fitting links, guide hooks and axles. Follow elbow pages 7–17 for the supported hand turn, return to straight and ram pins. Fit both [rams](ram.md) and follow the oil checks below before charging the mast. Bend back to 90° to lower the tray, push in the cooler and start the [wrist](wrist.md).

## Oil changeover

The two lines to the cooler and tray are open until their machines arrive. **Isolate at the lower bone.** Each AR-264 spring seat blocks flow in both directions. The mast uses AR-253 below the seats and reaches both ram galleries directly. The same line can carry pressure on one stroke and return on the other.

| Phase | Support and control |
| --- | --- |
| Before first oil | Support the forearm and lock all four ram pins. Fit both arm lines, all four ram hoses and both mast couplings. Test that both AR-264 seats are shut with their coils off. Leave the tray and cooler docks empty. |
| Mast | Charge only the mast circuit. Keep the arm coils and pump off through both strokes. Close the upper shells after the first bend. The mating head stays connected through the rear opening. |
| Build out | Lock the horizontal arm on its cart. Latch the tray, bolt up the cooler and complete the wrist and ram circuits. Fill and bleed the arm loop with the arm pump off and both isolators shut. Retain mast oil for any remaining powered descent. |
| Vent and release | Take the load on the locked cart or the straight travel pin and mast. Stop the mast drive. Vent both galleries with the breakaways still mated. Confirm both lines depressurised before the mast head withdraws. Confirm both AR-253 seats close. No access behind the shells is needed. |
| Arm pump | Keep the support locked. Verify all hose ends, four tray seats, cooler pair, wrist pair and wrist rams sealed. Power both AR-264 coils. Wait for both seats to open before starting the arm pump. Let the arm circuit take the load before releasing support. |

[The sequence check](frame_fit.py) exercises both directions through the physical seat sections, including a missing arm hose and a connected hose with bare docks. It also refuses unconfirmed and out-of-order handovers. It assumes seat feedback and pressure indications. Prove the mating head, wiring, sensors, pressure relief and loss-of-power behaviour in the equipment and control builds.

## Checks and next joints

Run `python3 -B frame.py draw` and `python3 -B frame_fit.py` here. The latter checks the cartridge seats, cart approach, moving elbow, wrist and palm, six oil paths and the clear space for two Ø24 hoses and one Ø40 cable. The [interface table](README.md#forearm-connections) gives the next builder the pilots, oil mouths and cable key.

The tray and cooler are gauges until their own builds. The line paths slide through the guides and need about 1.50 m of take-up. They have no final slack mechanism or minimum bend proof. Check with the guard and shell parts. The pad is a contact gauge. Workshop still needs to verify the jack, cart load and stability, mandrel exchange, driver access and withdrawal. These checks sample geometry. They leave strength, pressure sealing, uninterrupted travel, player reach and saves to later tests.
