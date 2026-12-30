# Elbow ram

[Parts and joints](ram.csv) · [Apart](ram-apart.jpg) · [Together](ram-together.jpg) · [Checks](ram.py)

Build two alike per arm. Each takes 48 pieces, 21 part numbers (18 our own), 18 pages, about 10 minutes of handling and weighs about 182 kg dry.

Oil entering the upper port goes through the barrel wall to the head. The piston drives the rod out and both rams push the link round. Oil leaves the gland end through the long wall drilling. Reverse the flow to straighten the arm. The gears double the link's turn. The bronze bushes let the eyes swing while the eight tie rods take the pull between the head and gland.

## Order

Use V blocks at the bench with the ports facing up. Work from the free rod end unless the row names another approach. Use hands for each loose piece, the mallet for press fits and a torque wrench on the threaded seats.

| Page | Pieces | Control, joint and support | What moves or seats |
| --- | ---: | --- | --- |
| 1 Piston and rod | 2 | Wind onto the short M36 end in V blocks | Piston tight to the shoulder |
| 2 Wear bands | 3 | Open the far split band over the piston, stretch the seal, fit the near band | Black lip between two pale bands |
| 3 Cylinder barrel | 1 | Slide over the rod on two hoist slings | Bore takes the bands |
| 4 Open bore | 0 | Pull the rod by hand with the tube clamped, then return | Piston moves away from the open head |
| 5 Cylinder head | 2 | Tack gasket to head face with oil, clamp eye across the barrel | Stud holes align |
| 6 Fixed eye | 1 | Press bush across the eye | Bronze flush on both sides |
| 7 Gland | 2 | Slide gasket and gland over the rod, steady on bench | End faces close |
| 8 Rod seal | 2 | Press seal then bronze guide down the shaft | Guide backs seal |
| 9 Packing nut | 1 | Thread into gland over guide | Pack trapped |
| 10 Dust lip | 1 | Push into outer recess of nut | Black lip grips shaft |
| 11 Tie rods | 8 | Screw through gland into head, any order | Eight equal projections |
| 12 Nut seats | 8 | Slip washers onto the studs | Flat steel against gland |
| 13 End clamp | 8 | Start nuts by hand, tighten opposite pairs | 3 mm thread visible |
| 14 Rod eye | 1 | Wind onto M36 shoulder, turn rod to align eyes | Pin holes line up |
| 15 Eye lock | 2 | Tap in transverse lock pin and second bush | Pull to 1184.567 mm between eyes |
| 16 Oil ports | 4 | Screw two sockets into supported barrel and two into rear of bone | Four ochre collars |
| 17 Ram sling | 0 | Hoist from rear into both forks with ports inward | Eyes meet pin bores |
| 18 Oil loops | 2 | Plug both ends 12 mm into matching sockets, bone first | Two loops hang behind the bone |

Either ram first. On the repeat use the first eye spacing as a gauge. On pages 11 and 12 take each tray once. Drive the eight studs in tray order, then slide the washers on in the same order. Tighten nuts in opposite pairs. At mast ball height 4.50 m with elbow straight, sling the barrel clear of the sockets. Keep the rod on the sling until the [elbow](elbow.md) pin pages secure both eyes. Thread the block sockets before bringing in each barrel. Reeve the fall over the swivelling sheave on the rear beam before lifting. Keep the wheel in the plane of both legs through the turn. Transfer the inner sling to a mast stay on arrival. Leave the outer sling on the jib through the last lock. With both rams supported, pin and lock the upper eyes and then both lower eyes before releasing the stays. Finish both hose pages before charging the system or closing the upper shells. On mast power walk the elbow from 0 to 100° and back. Both rods must move together.

## Fits and checks

Each Ø148 × 80 eye has a Ø60.4 bore on a Ø60 pin with 5 mm to each fork cheek. Turn the second barrel half a turn about its rod. Connect the 664 mm head hose to the higher block port and the 574 mm gland hose to the lower one. Both M24 block ports lie at |e| 0.145 on f −0.40. The four identical quick couplings are the only sealed purchases, each a 64 × 42 mm spring latch and check valve. Hoses are individual lengths with moulded tips.

Run `python3 -B design/arms/parts/ram.py draw` for the fit and stroke. The 1.18 to 1.90 m contract rounds the pin distances. Check 1180 to 1904 mm, with at least 19 mm between the piston and recessed end faces. The split bands and seal open over the piston lands by 7 mm radially. Their seated grooves are 6, 10 and 6 mm wide.

Run `python3 -B design/arms/parts/ram.py more` for the last 300 mm of entry, socket and pin approaches, both hose tips, and four pin fits at 29 bends from 0 to 140°. The eye centres span 1184.567 to 1903.895 mm. Keep the elbow drums recessed across the ram lanes. Full-radius drums hit the gland at 130°.

The checks sample solids and constant-length hose paths. They do not prove hose bend radii, fluid pressure, thread strength, tooling or sling clearance, or contact between samples. Show the bored eyes, oil drillings and lock holes in the models. Verify the hand pull, sling transfer, pin order and hose reach during manual integration.
