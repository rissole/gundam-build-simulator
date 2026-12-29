# Fitting the left arm armour

[Arm datums](README.md#interfaces) · [Approved C+B, 1A and 2A](../direction.md) · [Shell pages](shells.md) · [Shoulder pages](pauldron.md) · [Combined checks](armour_fit.py)

One arm takes **417 pieces on 100 pages** for the shells and shoulder. Allow about 3,103 kg and 93 minutes. Pool C-12050 and H-12065 across the [shell bins](shells.csv) and [shoulder bins](pauldron.csv) for 94 distinct stock numbers. The stand, pins used for alignment, slings, mandrels and runners are reusable workshop equipment. No sealed assemblies arrive with this stock.

Keep 300 pocket pieces, 59 hand pieces and nine two-hand pieces by their place of use. Reserve the larger racks for the 49 hoist pickups. Keep the long outrigger screws straight in a drawer at least 525 mm long. Store the membrane flat on its split form. Stand the hoops upright with the open sector down. Each pickup, including every screw, has its own destination. The two sides draw from the same bin only where the number matches. Offer the repeated bench build after the first full machine, retaining the physical inventory and all mounting steps.

## Between the other machines

Use the [frame changeover](frame.md#oil-changeover) and [wrist test](services.md). At the mast the ball is 4.50 m high. Hold the elbow at 90° for the shell pages. Local f points up. For each page show the next eligible source in amber with empty hands, then the held part's matching seat. The control becomes available on alignment and goes green on the capture or test below. Maintain support on interruption and show the missing action at a refused control.

| When | Work, support and release |
| --- | --- |
| Before the first powered bend | Connect both elbow rams, both isolated lines and the cable. Keep the outer faces of the mast breakaways accessible. Check both AR-264 seats closed before the mast supplies oil. Keep the arm pump off. |
| After the bend | Load and pin both drum shoes at 90° before unloading the drive. Return the folded empty cart and lock the pad under the heel. Work at the front and from the low step for [shells](shells.md) 1–8. The rear stays open. Fit pages 9–11 now. The tray and cooler obstruct the two rail hooks if they arrive first. Drive four screws up through the rear plate with a slim 480 mm shaft. The sling leaves on the eighth seated head. |
| After the tray, cooler, wrist and both rams | Complete the powered wrist test, vent and remove the yoke and shaft lock. Connect the cooler lead. Fit AR-480 on wrist page 31 and **AR-747 on shell page 12 before the palm**. Keep its form fitted during the palm, fingers and thumb. Take the heel reaction on the two pinned drum shoes and withdraw the folded cart before palm page 1. |
| Hand open, wrist centred and locked | Sling the outriggers on pages 13–14. The player feeds the four M10×515 screws through the stand guides first, tips 5 mm proud of the arms. Raise the arms 200 mm together with the screws. Tighten into the hooks. Fit the cuff and skirt on the split support and the moving plates on pages 15–26. Keep the four spring pins depressed. |
| Before the rear spine | Prove both shoes still loaded at 90° and the cart already clear before raising the spine 150 mm. Keep the elbow held independently during pages 27–58. Bolt the spine, shield and guard cheeks. Pin the doors individually on slings. |
| Closing the doors | Use the 16° work stops. Stand at mast x ±1.40, f 0.60 at the elbow side of the doors. While the doors are open, fit the intake and latch parts from the outer elbow side at x +1.40. Mirror this stand with the arm. Retract the crossheads and guide each door by its side, against the weight on the sling. When both bevels meet, step to x ±1.65, f 1.60. Pull the runner towards the wrist. Each of four crossheads snaps across 76 mm and stays there. Bolt all four locks. Keep the skirt supported until the eight shoes and both guide buttons are secured. |
| Cuff trial | Support the cuff on its runner and hold the wrist still. Press all four pins 36 mm, then draw towards the elbow. Feel the second and third plates pick up at 190 and 380 mm. At 580 mm all four pins spring into the second row. Return to the first row. Release the support only on four seated pins. On interruption the runner brakes and takes the load. |
| Transport | Fit both holders and pins with the cuff extended. Close the fist on the bar with the glove. Confirm grip, cuff locks and load transfer before clearing the hold for the lift to 7.80 m. Straighten and lock the elbow before the supported oil changeover. Deliver at 15°. Keep the bar until the two retention halves, four bolts and all three motor eyes are secure. Take off the end seats, pins and holders before drawing out the bar. |
| On the robot | Clear the yoke and return the tools. Centre the roll, set 18.5° and hold the straight arm. Use [pauldron pages 1–38](pauldron.md) on the chest armour stand, then 39–42 on the crane and robot. Hold the four lifting stems until the four ear screws are seated. Fit both end plates last. |

Do not start a cuff stroke with either tie holder, pin or bar in place. The wrist must remain centred and locked throughout travel in either direction. For working motion, require the fully withdrawn cuff and all four pins in their second holes. The bare wrist test happens earlier with the cuff absent. The first arm movement on the robot remains with the head sequence.

## Flexible lines

[The moving paths](armour_fit.py) use the early reference centrelines below. The installed [AR-351..379 fittings and cuts](lines.md#elbow-travel) supersede those reservations. For the 4650 mm blanks use 4517 mm return, 4559 mm pressure and 4572 mm cable, including the tails and both bores. Route the two Ø24 hoses and Ø40 cable through AR-263. Keep the two mast stems Ø42 on e ±0.050, t 2.00 clear to f −0.935. Pinch the oil routes to e ±0.014 at t 1.94..2.06 and keep the common mast yoke behind them. Only 4 mm separates the two hoses here. Keep their restraint outside the straight withdrawal lanes.

| Run | Forearm f | Centreline between the seats | Tightest bend it slides round |
| --- | ---: | ---: | ---: |
| Return | −0.495 | 4.549 m | 84 mm |
| Pressure | −0.548 | 4.591 m | 84 mm |
| Cable | −0.443 | 4.065 m | 84 mm |

In each plane, two 84 mm radius hairpins occupy t 3.495..3.831. A saddle of the same radius on the upper track turns each line into them. [How tight each bend is](lines.md#how-tight-each-bend-is) gives the reason for every radius. Draw the turns away from one another to take up slack as the arm straightens. Moving each one 1 mm stores 4 mm of line in total. Offset the cable loop centre 30 mm inboard of the oil loops for the rear driver. Use the two captured sliding pins, six shoes and bonded spring tabs from [the line build](lines.md). Preserve the [four wrist hose planes](services.md#access-and-movement) for the separate AR-526 lines. Check loaded bends, clips, pressure and electrical continuity before accepting either route.

## Clearance checks

Run `python3 -B pauldron.py draw`, `python3 -B shells.py draw` and `python3 -B armour_fit.py` in this folder. These are sampled design solids. The kit uses 1.5 mm overlap tolerance. The lip, holes, screw seats and section checks use separate probes.

- Both 61-station service arrivals clear the early clamps. The shell entry closest to floor level is a rear shoe screw at 98 mm. The door swing spans e −1.323..1.467 with a sampled reach of 1.20 m to the side edges. The stand check continues to 44° off the mast.
- Pages 42–52 run at the installed stop, with each approach and the 135 mm driver rotated with its leaf. Across 80 placements, 54 driver paths and the four latch trials, the furthest stock edge is 1.616 m out and the furthest bit end is 1.643 m out. This leaves 57 mm inside the narrower 1.70 m allowance on either side. Maximum sampled reach from the outer stand is 2.149 m. The earlier 22° stop put the rim 31 mm beyond that allowance.
- The 133 shoulder approach positions and 255 combinations of elbow bend and roll include the actual cut shells. Keep the inner leaf bevel and the shorter front leg. Use 100° on the mast, 125° rolled out, 140° otherwise. The three trial lines keep their lengths over 29 bends. A tie pin left in the bore catches the cuff in the first 25 mm.
- The extended cuff catches the palm crown at 45°. Withdraw 580 mm. At 63 wrist poses the four oil paths and both ram heads clear. The thumb gives the smallest hand margin, 62 mm below the t 4.92 edge, over the design vertices at seven curl fractions and both thumb gestures. The rigid intake ends at t 4.70, 20 mm above the withdrawn ring.
- At 30 travel positions the membrane has a single continuous section from the bead to the conical bond. For combined tilt and twist, allow a 570 mm radius sleeve rounded over the ball and returned to the flange in the tilted palm plane. The longest trial meridian takes 1.622 m against 1.841 m in the main folds and the flat wrist boot. Test deformation, pleat strain, friction and the pressure of the bond before accepting the flexible surface.

Use the [combined clearance study](whole_fit.md) for the 130° shoulder raise, chest, shut backpack and flight samples. Recheck the complete moving hand and true loaded equipment. Verify the 280 mm heel support, folding cart handle, 90° restraint, usable driver lengths, door slings, runner and support ratings. In play verify reach and sight from each side, blocked travel, an interrupted latch stroke, a partly retracted skirt, three of four pins engaged, and reloading under support. Preserve the exact hardware identities and plate positions when a closed machine is combined. Test the mirrored build after left-arm acceptance. These checks cover design only.
