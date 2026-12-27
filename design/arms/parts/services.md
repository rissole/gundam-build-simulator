# Forearm services

[Arm interfaces](README.md#forearm-connections) · [Valve tray](tray.md) · [Cooler](cooler.md) · [Wrist rams](wram.md) · [Fit and sequence checks](services_fit.py)

On the left arm, oil comes from the mast for the first elbow movement. The arm carries its own pump for later use. The first wrist movement needs a separate test supply. The two lines from the pump share the elbow galleries, so keep **both AR-264 seats shut** while testing the wrist. Leave the cooler unplugged. The tray can already draw control current through the bridge.

## From the bench to the mast

The shoulder ball stands at 4.50 m. Hold the elbow at 90° on the locked cart, with the upper shells fitted. Local +f points up and +e points out. Reach the tray from either side and the cooler from outside. Keep the aisle clear under each suspended load. The cart bears the heel. Each jig or sling keeps the part until its own fasteners hold.

| Order | Work and support | What lights and when it is ready |
| --- | --- | --- |
| 1 | Build the [valve tray](tray.csv) on the bench. Take the sling on four eyes. Stop 600 mm above the bridge. Pull down on either bar, keeping the tray square. | The nearer grip and both rows of pilots. Four shoulders home, four oil seals seated and the key engaged before tightening the M12 screws. Release only when all four heads seat. |
| 2 | Slide the [cooler](cooler.csv) in from outside on its lift. Keep the supply lead on the rack. Hold both feet level. | The two pads and two oil mouths. Go green when both lips have taken the spigots and both feet touch. Fasten both pads with four screws before taking away the lift. |
| 3 | Follow the [wrist](wrist.md) through page 26. Sling each [ram](wram.csv) on its cart and close the jaws round the ball and rod head. Either ram can lead. | The fork and ball of the chosen seat. Both bores concentric and the ball centred before the jaws. Keep the slings until the socket screws and upper pivots are tight. |
| 4 | Complete wrist pages 27–28 and both sets of tray tails and lines. Use the original swivels and coils from each rack. Fit the jumper on page 29. | The two pin seats, then one free port and matching line end at a time. Each swivel must seat at its shoulder and each end latch at its collet. |
| 5 | On wrist page 30 fit the shaft lock, hook up the test cart, bleed, and drive each spool in both directions. Return all three axes to centre and lock the joint. | The empty shaft socket and both fill valves, then the selected rod or vane. Each test needs a witnessed movement in both directions and a return to centre. |
| 6 | Stop the test drive. Vent the pair, unplug the yoke, confirm both valves shut and take out the shaft lock. Fit the cooler supply lead. Seat the boot on wrist page 31. | Both closed sockets and the empty drive bore release the power plug. The green face appears only with all five pins engaged. Keep the arm pump off. |

Follow the [frame handover](frame.md#oil-changeover) after the remaining mast movements and supported descent. The same confirmation applies to either ram. A handover interrupted on either side of a coupler must return under support with the current fittings, oil sources off and measured seat positions known before resuming.

## Three independent wrist axes

- At the back of the tray the two positive-e seats feed P and T. The two negative-e seats connect the middle spool to opposite sides of the vane. The other two spools have separate pairs of front outlets. A is at e −28 mm and B at +28 mm on each. At t 3.870 connect the rear ram. At t 4.130 connect the outer one. The A swivel is on the head side of the pivot pin and B on the threaded side.
- Every ram has two short and two long swivels. The short M16 threads seat 8 mm into the head. The long ones engage 16 mm in the tray. Trim each 4 m length only when both seats and the chosen run are known. Allow 12 mm per insertion. Any unused offcut stays scrap. Keep each of the four identities throughout trimming, testing, docking and reload.
- The rig drive couples to the two AR-434 fill valves through a common yoke. Engage a 12 mm socket through the winding on the pump shaft to keep the test supply from motoring the gears. Hold the elbow still. Admit the test supply only with the cart locked, both AR-264 closed, the motor unplugged and both test hoses latched. Centre the idle spools. Vent the outlet and inlet under support before freeing the yoke. The supply lead crosses the yoke position.
- In arm operation, start unloaded with both isolators proved open after the supported changeover. Keep all wrist spools centred when driving the elbow. Reverse the gear pump to reverse the elbow. For a wrist movement bring the pump to zero delivery, support the elbow and prove both AR-264 seats closed before directing forward flow to the selected spool. Return the spool to centre and unload before changing modes. Use the pump's low side to make up rod displacement. Seat feedback, pressure relief, leakage and load holding on loss of power still need equipment tests.

## Access and movement

The cooler blocks a direct radial approach from outside. Index the outer ram **83 mm outboard**, hoist it down **800 mm** past the cooler and bring it in the last 83 mm. The gap is narrow. Keep the cart indexed and the load captive during both moves. Slide the rear ram up from 400 mm below. Run all four jaw screws from the upper pivot head side. Leave the cart in place until both heads touch their cheeks. The mast team should check the swept volumes of the actual carriage, fingers, pins and driver. The indexing clearance covers the parts alone.

The shaft lock is a Ø26 sleeve with a 12 mm hex bore. Approach the exposed gear spindle along −e at f 0.133, t 4.0075. The two Ø42 rig sockets descend along −f at e 0.660 to the taps at t 3.965 and 4.050. Join them by a rigid yoke at f 0.400. The yoke crosses the cooler supply lead, so the yoke must come off before the lead goes in. Use a distinct stop and vent action. Give each winding a sprung test paddle in view of the moving part. Letting go returns the spool to centre.

[The hose study](services_fit.py) uses a rolling return around the flange. Four separate planes let the hoses pass one another. Starting at the tray, each line feeds onto a 612 mm radius, turns back on a 46 mm radius bend and returns on a 520 mm radius towards the moving head. As the wrist turns the bend advances by about 46% of the twist. The last few millimetres adjust for motion at the swivel. No line stretches to reach its socket.

| Run | Plane t, mm | Trial length including both collets, mm |
| --- | ---: | ---: |
| Outer A | 4,339 | 2,360 |
| Outer B | 4,314 | 2,505 |
| Rear A | 4,364 | 3,731 |
| Rear B | 4,389 | 3,605 |

These lengths include tangent bends at both ends and 12 mm in each collet. Fit the [six clips, four rolling guides and six gates](lines.md#wrist-restraints) during step 4. Before freezing cuts, confirm the 23 mm head and 35 mm tray bends against the hose rating under pressure. Keep this space free of shell guides and cuff stops. Verify compression, slack, loads on the collets and a full sweep with the clips and real flexible lines.

## Verification plan

Run `python3 -B services_fit.py` in this folder after each of the three kit scripts. The check reproduces each CSV and compares names, materials and carrying modes by stock number. The kit checks cover the individual pieces, valves, gear mesh and assembly order. The combined check covers the following.

- Approach each dock in 10 mm steps with the elbow at 90°. Include the heel pad and an enclosing box for the upper shell plates. Check all six oil spigots and lips, both five-pin keys, eight M12 threads, driver lanes, the test yoke and shaft lock.
- Check ram approaches in steps up to 5 mm. Sweep the cage, both rams and all four constant-length lines across 63 combinations of twist, side and flex. Check the fitted services through 29 elbow positions. Preserve the 100° mast limit and 125° rolled-out limit. These are sampled part checks with the kit's 1.5 mm overlap tolerance.
- Exercise missing proofs, reversed order and conflicting confirmations before admitting pressure. Nominal combined rod displacement is 8.235 L against 12.830 L usable compensation. Verify load holding, pressure, venting, real seal overlap, the narrow ball retention lip and tool access with the eventual equipment.

For Integration, test the first lift from stock through independent fastening and support release. Test both build orders, mixed identical copies, offering a finished second ram, correct reject cues for swapped swivel types, clipping and power before the yoke is clear. Save halfway down a pilot, after the third line and before transferring pressure. Verify the same support, object identities and accepted inputs on return. Inspect control sight lines, moving guides and the covered connectors when a rendered review is requested. No game or player approval follows from these design checks.
