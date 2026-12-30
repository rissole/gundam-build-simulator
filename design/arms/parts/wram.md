# Wrist ram

[Parts, holes and checks](wram.py) · [Stock per ram](wram.csv) · [Apart](wram-apart.jpg) · [Together](wram-together.jpg) · [Receiving wrist](wrist.md)

**52 pieces, 20 numbers and 20 pages per ram.** Allow about 11 minutes and 82 kg each. The pair uses 104 pieces.

The outer ram tips the palm sideways. The ram behind the wrist bends the hand. The two upper forks turn with the neck, so twisting the wrist leaves both strokes unchanged. The ball inside each upper eye rocks on the fixed pin. Below, two jaws clasp the mushroom on the rod and the ball on the hand. The rod can turn freely in the jaws.

## Inside the barrel

Stations in mm from the upper pin along the ram towards the ball. The two M16 × 1.5 ports face back towards the pin on the head at 100. Port A, 93 towards the pin head, feeds the near side of the piston through a slot in the head. B, 93 towards the far cheek, feeds the other side via an Ø8 drilling the length of the barrel and a slot in the gland. The same gasket fits either face with its small hole over B. Each has its own pocket 2 deep. Oil stays inside the two covers.

| Part | Working dimensions and joint |
| --- | --- |
| AR-511, 512 | Ø64 rod with an M36 locking thread at 112–124. The 12 mm piston carries two 2 mm guides around a 4 mm double lip. Run in, the rod narrows to Ø28 at 895 and ends with an Ø64 head at 924–942 |
| AR-515, 516 | Ø240 barrel with Ø140 bore at 111–635. Face gaskets Ø204 × 2 with the bore open |
| AR-517, 520 | Both plates 11 thick with twelve L-08035 each on a Ø214 circle. Heads recess into the plates. Fork neck Ø28 between the eye and the plate |
| AR-518, 519 | Two opposed bronze races press into the Ø74 seat in an Ø80 eye 32 across. A Ø68 pivot ball, 52 across the flats, takes the Ø40 upper pin in a 40.4 bore. The fork gap is 56 |
| AR-521–523 | Guide 2, cup 4 and wiper 4 in an Ø78 recess. Drive the bronze bush against the 1 mm shoulder. Face the groove on AR-522 towards the oil and the stepped edge of AR-523 towards the exposed rod |
| AR-524, 525 | Ø24 swivels with Ø8 flow bore and 12 mm collet engagement. The short M16 tail engages 8 mm in the head. Fit the long tail 16 mm into the valve tray. Only the swivels come sealed, to keep grit out of the lapped faces and retain the spring collets |
| AR-526 | Four metres of Ø16 braided hose, Ø8 through. Each coil makes one line. The four identical blanks for the pair stay interchangeable until cut |
| AR-527-A, B | Hard bronze. Ø92 stem around the mushroom, Ø120 socket around the Ø100 ball. The Ø100.1 spherical seat reaches 9.5 past the middle of the ball, to station 1019.5. Two screws at ±28, station 951, and two at ±42, station 972. Four H-08050 enter the counterbored half B and thread 25 into A |

The usable stroke is 510 mm between pin centres 1010 and 1520. One millimetre of oil remains at the short end at each limit. Extension sweeps 7.85 litres, retraction 6.21. The external control must respect the wrist stops. Neither physical end of the cylinder should take a wrist impact.

## The jaw on the ball

The first drawing held the ball by 0.16 mm and let it slide 2.1 mm before the lip caught. `check_grip` in [wram.py](wram.py) measures the solids and refuses that. Three changes, no new part:

| | Before | Now |
| --- | ---: | ---: |
| Seat, diameter | 100.4 | 100.1 |
| Lip past the middle of the ball | 6 | 9.5 |
| Ball held by, on the radius | 0.15 | 0.85 |
| End play under a pull | 2.12 | 0.31 |
| Pressure on the lip, level hand, straight wrist | 541 MPa | 96 MPa |
| Pull in each front screw, the same, no friction (proof 36 kN) | 104 kN | 23 kN |

**These figures hold for a straight wrist only.** There the level hand, 1.23 t with its middle 0.76 m past the wrist, pulls one ram with 25 kN. A bent wrist shortens the arm the rams work on. The level hand then pulls with up to 45 kN at 45° one way and up to **95 kN** at 45° both ways. By the same sums, which leave friction out, the front screws reach their proof load at 39 kN.

**A real jaw of this size couldn't hold a level hand at a full bend.** It is asked for up to 95 kN and its screws are good for 39. The game leaves this out, as it does with [the roll motor](ring.md): once built, the ram holds the hand at every bend. No shape changes for it.

The neck of [AR-476](wrist.md) is Ø20 for the first 56 from the middle of the ball, then widens to Ø24 at 60. That is the core of its own M24 thread, so it costs nothing in a straight pull. A ram that pulls at an angle also bends the stud, and there Ø20 carries 58% of what Ø24 would. At the full swing of 66.7° it clears the mouth by 0.73. The pull wedges the jaws apart at the ball, so the rear pair of screws moved in front of the other pair, 2.3 mm of metal from the seat. The outside stays Ø120: with the jaws free to roll, the folds of [the wrist boot](wrist.md) leave 4.7 mm beside them.

## Work order

Use two V blocks with a sliding stop on the bench. Leave both ends accessible. The cap screws use the torque wrench with a straight bit. Its short right-angle attachment reaches the four screws beside the wrist. Use the press drift on the bronze races and the guide so the mallet never bears on a lip. The comb on the cart holds each ram's two coils and long swivels until the tray is ready.

| Page | New pieces | Action and confirmation |
| --- | ---: | --- |
| 1–3 Rod and piston | 1 + 1 + 3 | Cradle the rod, thread the piston against its shoulder and tighten. Wrap the far guide, stretch the lip over the land, then close the near guide. Check both bands sit flat |
| 4–5 Barrel and open stroke | 1 + 0 | Sling the barrel from the mushroom end and guide the bore over the bands. Hold the barrel in the blocks and pull the rod through its travel. Return to the short stop |
| 6–7 Fork head | 2 + 12 | Bed a gasket in grease. Align the B port and close the plate from the eye end. Start opposite screws before working round in pairs. Torque every head flush |
| 8 Pivot ball | 3 | Press one race halfway into the eye. Feed the ball from the open side and press the second race to the centre seam. Tip the bore to both sides |
| 9–10 Rod end | 2 + 12 | Pass the gasket and gland over the mushroom. Align the gland slot with B. Start two opposite screws, then tighten all twelve across the plate |
| 11–12 Packing | 1 + 2 | Protect the mushroom with a fitting sleeve. Slide the guide over the rod and drift to the shoulder. Fit cup towards oil, wiper towards dirt. Pull the sleeve free |
| 13–15 Swivels and lines | 2 + 2 + 2 | Turn the short tails into both head ports. Hang two oil coils in the comb and park both long swivels beside them |
| 16 Ram sling | 0 | Lift on two straps about the barrel. Keep both ports vented. Support the rod separately and draw the mushroom out until the pitch matches the straight wrist. Keep the bare eye between the cheeks on the final slide |
| 17–18 Ball socket | 2 + 4 | Close the two jaws from opposite sides around the stud and rod. Hold both with the cart fingers. The screw heads face the same side as the upper pin head. Tighten the two nearest the ball first |
| 19–20 Tray ports and oil lines | 0 + 0 | With both upper pins secured, take the long swivels from the comb and torque into the tray. Measure both runs, cut each coil once and push both ends home. Pull back to check both collets |

Bring the rear ram straight in on cart fingers from 400 mm behind its seat. The cooler blocks that approach on the outside. Start the outer ram 83 mm outboard and 800 mm towards the arm front. On the bent mast this puts the sling above the fork. Lower the ram 800 mm then slide inboard 83 mm to centre the eye. Leave the coil rack parked during the lift.

Either ram can go first. Build one completely on the bench, then offer a prepared second bench set or a repeat using the first ram's stop and gauge positions. A prepared set uses the same stock identities. Always fit both sockets and connect all four lines individually. The pins and balls belong to [the wrist](wrist.md). Its page 27 receives both prepared cylinders during pages 16–18 here. Keep the slings and rod supports engaged until both AR-477 pivots on wrist page 28 are tight. Only then release the supports and complete pages 19–20. Use the [service routes](services_fit.py) and [cut schedule](services.md) to measure lines with the loop reserve and both collet lengths included.

Run the cart stroke unloaded. On wrist page 30 connect the cart [test supply](services.md) to both AR-434 fill valves. Keep both AR-264 seats shut, the pump shaft locked and AR-459 unplugged. Bleed the lines before stroking each side. Check that the correct rod extends on A, retracts on B and both return to their neutral marks. Vent the test supply before removing the lock or installing the lead. The [supported oil changeover](frame.md#oil-changeover) to the arm pump comes later.

## Evidence and open checks

Run `python3 -B design/arms/parts/wram.py draw` to rebuild the list and drawings. The checks trace the two oil paths and sample 101 piston positions, the cover drivers, both cart orders, jaw closure and upper pin entry. Each ram comes in with the other already seated. The motion check uses the [actual wrist parts](wrist.py), including the Ø24 stud stems, through 121 combinations of side and flex. The 242 spans are 1012.567–1515.943 mm. Peak upper swivel is 9.41° across the pin. Peak lower swivel is 66.70° to the stud. Nineteen twist positions check the pair against the fixed housing. See [combined checks](services_fit.py) for the cooler, tray and moving lines.

This is a design clearance study. Solid checks use sampled offsets and the kit overlap tolerance. The jaw's numbers are hand sums for a straight wrist, not a stress study. The bent wrist's 95 kN is a game simplification, see [the jaw](#the-jaw-on-the-ball). Wear and stiffness aren't worked out. Also verify the thin plates, bearing lands, dynamic seals and pressure losses in the two shallow galleries. Check actual sling and driver bodies, the hose bend guides, folding boot and retracting cuff with their final geometry. Test both mirrored installations.

In play, track all 104 identities through the build or prepared second set. Check swapped races, gaskets and screws, refusal of the long swivel on the ram, and refusal to close a socket without the cart supporting its own rod and stud. Confirm the guide follows each end, both sling releases wait for the correct pins, and a reload after cutting the third line preserves the cut and the other connections. Exercise both directions on the test cart, loss of supply and return to centre. No game, rendered or player check yet.

## Straight hand load for AM26

**Close the fist before applying any trial load. Remove the load before opening the hand.** Keep the straight hand unloaded throughout.

The earlier 25 kN check above uses the nominal centre. [The measured hand estimate](palm.md#left-hand-loads) gives 32.83 kN straight. AR-527 fails both the 100 MPa limit and the 26.63 kN front screw limit. Keep the existing stud and lever. The straight case stays in the calculation to document the restriction.

For any circular lip let h be the reach on the ball and r the aperture radius in mm. With zero play, r² + h² = 50². At 66.699° the Ø20 neck requires r cos θ − h sin θ ≥ 10.5. Even this ideal fit caps h at 9.694 and the pull at 29.52 kN. The required h = √(32830 / (100 π)) is 10.222, overlapping the stud by 0.028 mm. Play makes that worse. More or larger screws cannot lower the pressure on the lip.

At the earlier 32.54 kN estimate and Ø100.1 seat, a 10.5 mm lip would give about 98.8 MPa and 26.3 kN per front screw, but would cut into the stud by about 0.28 mm instead of clearing it by 0.5. AR-476 belongs to the adjacent wrist assembly and the neck already matches the thread core. Check the boot and cuff through full articulation. Run `python3 -B models/arms/src/hand_bench.py` for the two loads and the ideal clearance bound.
