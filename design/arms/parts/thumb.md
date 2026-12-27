# Thumb

[Design and checks](thumb.py) · [Parts](thumb.csv) · [Exploded](thumb-apart.jpg) · [Assembled](thumb-together.jpg)

**98 pieces, 33 part numbers, ten pages, about 11 minutes of handling and 138 kg.** AR-591 through AR-601 belong to the thumb. The yoke takes AR-601, Ø32 × 1.2 mm, distinct from the chest’s R-20. The drive gears use the finger’s AR-567. The three drives, pins, bushes, tip, pads and plug use the [finger](finger.md) drawings.

One worm drives the bronze sweep wheel in the palm. The wheel turns a hexagonal shaft and the yoke on it. The first segment folds across the palm on the yoke pin. The tip curls on a second pin at right angles to the first. Each hinge has the finger's motor, worm and fixed quadrant. The lead runs through the hollow sweep shaft and through two rubber rings. The three motors, three turn sensors and one five-contact plug arrive sealed because their windings or contacts are encapsulated.

## Build

| Page | Pieces | Hands and target | What holds the work and what moves |
| --- | ---: | --- | --- |
| Three drives | 12 | Press bushes and sensors into three plates, turn the motors a quarter turn | Bench supports the plates, motor ears catch |
| Worms and gears | 18 | Push the worms through, add second bushes, plates and gears, snap on spring rings | Spin each brass gear in its plates and watch the worm |
| Side cheeks and knuckle | 13 | Fit tip cheeks and bushes, slide in the quadrant and knuckle sideways, bolt the quadrant, press the lead ring and fit the other cheeks and bushes | Plate tongues hold the cheeks. Feed the knuckle along the last 95 mm between the drives |
| Side screws | 12 | Tighten twelve M8 screws into plates and knuckle | Threads secure both boxes |
| Sweep base | 9 | Mesh the wheel, slide both walls onto the plate tongues, press in the two bushes and tighten four M8 screws | Bench supports the base, the wheel sits between the walls |
| Yoke | 6 | Press the yoke shaft through the wheel, fit the quadrant with two M10 screws, fit the lead ring and snap the shaft ring home | Bushes support the shaft and the rear ring captures it |
| Hinge pins and lead | 5 | Pin both hinges, snap on the rings and thread the lead | Pin heads and rings trap the cheeks. The lead clips to three motors |
| First sweep | 0 | Wind the crank on the sweep worm before fitting covers | Watch the yoke turn on the stationary flange. Return to straight |
| Shoes and plates | 18 | Bolt on shoe and fingertip, press on pads, bolt on tip cover, thumb plate and yoke cap | Shoe threads take the load, studs retain the rubber |
| On the palm | 5 | Lower the thumb straight, fit the plug through the open back, start the two free M12 screws, release the cradle and tighten all four | The palm supports the flange as the drive drops into its pocket |

## Palm and mast

All dimensions use the [arm frame](README.md). Reserve a flat seat at f +0.480. Four C-12050 screws through the 29.5 mm flange enter 30 mm deep M12 holes by 20.5 mm. Their centres are e −0.205 and +0.175 at both t 5.895 and 6.105. Keep the socket paths clear. At t 5.80–6.44, bevel the front inside corner from (e −0.235, f +0.480) to (−0.420, +0.265). Leave the finger rim to +0.56 below it.

The pocket runs from f +0.480 down to +0.285, e −0.100 to +0.161 and t 5.883–6.100. A Ø34 mm passage at e −0.040, t 6.000 takes the lead and plug. Reach it through the open back at f +0.145 to +0.230, t 5.965–6.035. Leave the back plate off until connected.

**Proposed transfer for Workshop.** Keep the straight thumb supported. Reuse the arm cart with a removable screw lift and two expanding mandrels in diagonally opposite Ø13.2 mm flange holes. With the shoulder ball at 4.50 m and elbow at 90°, align the underside at 2.026 m, then lower 350 mm to 1.676 m. Keep the mandrels inside the flange thickness. Start the exposed pair of screws before releasing the other two holes. Check capacity, stability, restraint, route and release on the actual cart before implementation.

## Movement and checks

Angles in order are sweep, fold and tip. The bench limits are 80°, 45° and 80°. The side plate stays at or behind f +0.895 over the continuous range, leaving 5 mm to the thumb limit and at least 25 mm to the front holder exclusion plane.

- **Empty fist.** With fingers curled, curl the thumb tip to 70°, sweep 49°, then fold 2°. Keep the leading edge within e −0.700.
- **Opposition.** Open the fingers. Curl the tip 70°, sweep 80°, then fold 45° across the bevel. Reverse before closing fingers. Folding directly from straight crosses the palm.
- **Mast.** Before pinning the bar, curl the tip 30° and sweep 41°. Close the fingers around the Ø160 mm bar. Bring the sweep back to 35.18°. The last rubber pad compresses about 1.54 mm against the bar. Open in reverse.

Run `python3 design/arms/parts/thumb.py draw`. The script checks assembly paths, the sweep worm, individual joint travel, combined poses, the proposed palm opening, straight wrist boot, screw and tool access and the three gestures against the nearest short finger. It bounds forward reach analytically, including the routed lead. Other collision checks sample movement. The wrist stays neutral during bar pickup.

This script uses reserved palm and wrist volumes. The [palm checks](palm.md) use the actual palm and all four fingers for thumb insertion and check all three thumb poses against the frame. Repeat with the flexing cable, wrist travel, bar insertion and moving cart. Verify both hands on the mast, including refused moves, plug access, tool access, manual cues and reload when playable.
