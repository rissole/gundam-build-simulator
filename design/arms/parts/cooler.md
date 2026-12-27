# Forearm oil cooler

One cooler per arm. **93 pieces, 37 numbers, 42 pages, about 17 minutes and 71 kg dry.** The [inventory](cooler.csv) gives one line per operation and compatible number, including the count, material, dimensions in mm, joint, support and tool. The [drawing and checks](cooler.py) use metres in (e, f, −t) after conversion from mm. This is assembly design. The bench, press, cart and test stand still need equipment geometry and player checks.

[Exploded drawing](cooler-apart.jpg) · [Together](cooler-together.jpg) · [Frame](frame.md) · [Arm interfaces](README.md#forearm-connections) · [Combined checks](services_fit.py)

## What moves the arm

The two pump gears carry oil around the outside of their teeth. Reversing the drive reverses the flow. The mesh divides the ports. One passage runs straight to the head line at t 3.965. The other always runs through the eight parallel finned tubes before it reaches the rod line at t 4.050. Both headers and all eight tubes therefore need full working pressure. The independent fan always draws air in through the fixed three-vane intake. Keep the ochre frame on the shell ending at t 4.70. Preserve the inboard exhaust path. The fan and fixed vanes belong to different assemblies.

The piston rods displace oil. A free shuttle senses both lines through end drillings and connects the gas-backed tank to the **lower** pressure line. Head pressure pushes the shuttle towards the wrist. Oil enters the rod line as the rods come out. On reversal, the shuttle travels back and the head line can spill into the tank. The two seats close together through centre. With equal pressures the shuttle can stay where it was. The two narrow noses leave both pilot mouths open at either stop. Travel is 28 mm each way. The nominal Ø194 × 840 cavity holds 24.83 L. Reserve 10 L for compressed gas and 2 L for oil at the other end, leaving 12.83 L geometric swing for the 8.24 L rod displacement. Confirm the bladder's usable swing, gas charge, anti-extrusion screen at the side port, pressure relief, thermal allowance and pump capacity before final modelling. Gas compression and oil flow are design assumptions.

## Bench and cart

Use a lockable cart with a shaped cradle and a sliding table. Hold the two foot ribs, leaving both rear screw lanes and the two spigots clear. In the arm's 90° build pose the test valves point upward and the pump cover faces the operator. Bring the casting by hoist. Lock the cradle before pressing anything. The bench jig holds both headers 100 mm clear of the rail while the tube bundle goes together.

| Pages | Work and test |
| --- | --- |
| 1–4 | Lower AR-431 into the cradle slots. Slide AR-432 into the bore from the shoulder end. Check both stops by hand, wind in AR-433 and torque each AR-434 into its own cone seat. |
| 5–7 | Tap the two rear AR-435 bushes home. Enter both gears from outside, drive gear first. Turn the projecting drive by hand through a tooth pitch and watch the idler reverse. |
| 8–12 | Slip the second pair of bushes over the journals. Lay AR-438 around the gear mouths and press the loose cover over the bushes. Press the lip inwards and tighten six M8 screws in opposite pairs. |
| 13–15 | Press a magnet sleeve over the spline. Centre the winding cup on the jig pilot and run all three M6 ties home. Leave the drive flats exposed. |
| 16–22 | Grease two face seals into the rail. Clamp the rear header. Slide the eight tubes into its inward seats, using the comb to hold the fins clear. Press on the front header. Start both long ties by hand and torque alternately to squeeze the ferrules. Lift the tied bundle up to both seals and install four M10 screws from outside. |
| 23–27 | Grease the third face seal into the tank port. Bring the barrel in from outside on the lift cradle. Fit four recessed M12 screws from the back before docking. Feed the empty bladder down the open mouth. Seat the bead, screw in the gas head and fit the gas valve. Charge only at the service stand. |
| 28–33 | Secure the fan bridge from outside with three M10 screws. Press in the deep bearing first, then the outer one. Tap in the spindle. Repeat the rotor sleeve, winding and three ties. |
| 34–37 | Press the wheel onto its spline and wind on the locknut. Clip six blades to the wheel face in the jig, then fit two screws per blade. Remove the clips and spin the fan by hand. Leave the rotor free of the intake and the tank. |
| 38–39 | Bolt the junction box beside the pump. Clip the two branches of the loom onto the two winding rims. Keep the external lead separate. |
| 40–41 | After the tray locks, align the cart with the forearm. Push the supported set inwards 600 mm. Two Ø22 spigots enter the frame sockets by 25 mm and pass through AR-349. Keep the cart locked until the four M12 × 45 screws are seated from outside at f −0.151 and +0.025, t 3.835 and 4.144. Each passes through 22 mm of rib into 23 mm of the 26 mm thread. |
| 42 | **Wait for the wrist test below.** With both hoses off, valve closures proved and the test lock out, plug the lead into the junction and tray. The five pins enter 7 mm at (0.310, 0.355, −4.000). Keep the key towards the shoulder. Leave arm power isolated until the [oil changeover](frame.md#oil-changeover). |

## Wrist test between pages 41 and 42

Keep the forearm on its locked support, both AR-264 seats closed and the arm pump off. Complete the wrist circuits before filling. Slide the cart's removable Ø26 socket over the pump's 12 mm flats from outside at f 0.133, t 4.0075. Lock it against reverse drive. The stand's two Ø42 sockets drop onto the AR-434 stems at e 0.660, f 0.294, t 3.965 and 4.050. Vacuum fill through both valves with the elbow bent, vent into the return hose, then test with the cart supply. Repeat the bleed after cycling both directions. Prove residual pressure relieved at the test coupling before removing each hose. Verify both valves shut and remove the shaft lock. No supply plug during the test. Preserve the test state across a save, including an open coupling. The stand, lock and sockets stay with the workshop.

## Parts and evidence

AR-434 and AR-450 arrive sealed because each shutoff core and seat are leak tested together. AR-452 is a sealed ball race. Every other piece goes in separately. AR-441 and AR-442 are the same magnet sleeve and wound iron in both drives. All three AR-445 seals pool, as do both sets of AR-435 and all seven H-10035 screws. The header variants keep the rail holes facing outwards while the tube seats face each other. The two pump gears have different shaft lengths. Check handedness again against the opposite arm before issuing its stock.

Run `python3 -B cooler.py draw`. Check the mesh over one pitch at 101 positions with half-degree errors as interference controls. Probe the oil passage centrelines, each pilot and the charge connection through 57 shuttle stations. Sweep the tied matrix up 100 mm and check the full kit including the fan. [Combined checks](services_fit.py) cover the dock, power plug, driver lanes and wrist motion. Drawing cuts are represented in the solids, and the plate offsets only separate parts on paper.

Before play, check the cart's load and stability, actual tools, hose bends, contact orientation and shell access on both hands. Test the 42 pages from stock with compatible copies shuffled, a swapped header refused, interrupted presses, partial fastenings and safe reloads. Check retrieval cues, aim at the far foot, the inhibited pump throughout the test and the live changeover under support. No rendered or player review.
