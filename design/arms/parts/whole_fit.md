# Left arm clearance

Run `python3 -B design/arms/parts/whole_fit.py` from the project root. Append `--contacts` to print every first blocked raise with its bend, roll, part pair and penetration. The [check](whole_fit.py) samples design solids. It uses the same 1.5 mm overlap tolerance as the [arm kit](kit.py). Distances printed for contacts are lower bounds at the sampled witness, in mm. Flight and rack gaps are separations of bounding boxes, in metres.

## Operating sequence

Keep the [delivery](../../game/rig-redesign/mast_flight.md) at 15° out, shoulder unraised, elbow straight, roll and wrist centred. Take off the tie and fit the pauldron at the [rest position](README.md) of 18.5° out. **Move out to 20° before raising.** With the elbow and roll centred, raise from 0° to 130°. Lower before returning to rest. The motor guide tube can hit the front armour's rubber trim when raising directly from rest.

With the arm down and 20° out, bend to 140° at zero roll, or to 125° rolled out. Return to straight before switching between these motions. On the mast retain its 100° limit. Keep the wrist straight for the combined shoulder trials and retract the cuff by 580 mm before working the wrist. Keep simultaneous deep bends and shoulder turns out of the default sequence.

| Splay | Elbow | Roll | Raise | Example of a blocked command |
| ---: | ---: | ---: | ---: | --- |
| 18.5° | 0° | 0° | 114° | AR-135 meets CH-918-C |
| 20° | 100° | 50° in | 0° | H-10135@cup enters the waist allowance |
| 20° | 110° | 0° | 130° | AR-564 reaches BP-626 on the shut backpack |
| 20° | 140° | 0° | 100° | AR-562 reaches BP-606 |

Treat these as examples. The first hit on a grid is too late to use as a physical stop. Allow for stopping distance, flexible lines and loaded deflection. Check the whole proposed path before accepting a combined move. Keep the previous support through any refusal.

## What was checked

- The flight carries the cut shells with the cuff extended, the fingers curled around the bar, thumb in its bar grip, motor eyes parked and pauldron absent. Both route signs use the same local arm. The final 6.50 m advance has 131 stations and the 1.13 m entry has 96 on each side. AR-730 bounds clear hips and thighs by 69.8 mm. When the swept bounds come within 2 mm on either route, the check projects every swept face against the obstacle box. The [AR-732 cheek](flight-cheek.png) clears by 274.7 mm on both sides despite an apparent 11.6 mm overlap. Distances use equal expansion along all three axes. Face fans may fill concavities. With the ball seated, both [rack](../../game/rig-redesign/mast_retention.md) carriers clear their runs. The smallest box gap is 8 mm at the neck during radial feed. The ball intentionally enters the retaining halves. The socket bore and driver checks remain with A6.
- The straight arm moves from delivery to working splay in 0.25° steps. The two hand outlines clear the body and installed covers at 63 wrist poses with the arm straight down at 20° out. The empty fist uses finger.FIST (66°, 88°, 84°) and thumb.FIST (50°, 2.5°, 74°). Delivery excludes all removable covers. The guide wraps follow the motors from working splay, the hoop extensions stay on the pauldron and the elbow covers turn with their three hosts. The assembled shoulder turns in 1° steps. The rest of the arm uses 5° elbow and raise steps. Roll samples are −20°, −10°, 0°, 10°, 20°, 30°, 42°, 50° and 60°. Omit outward roll beyond 125° bend. Check all 255 bend and roll pairs against the shoulder, then stop each trial raise on the first body contact. The scan clears 4,328 sampled combinations and stops 116 of the 255 paths. Both the extended fingers and the empty fist are included as outer solids with a neutral wrist. The [line check](lines_fit.py) supplies moving fittings and the three paths through the elbow. The four wrist hoses use the fitted cuts. The mast check uses the two withdrawal stems up to 100°.
- The body uses the fixed chest around the turning joint, the shut backpack, and the head, waist and leg allowances from A5. The turned socket, travelling eyes, pins, engaged gear teeth and flexible joints retain their own local tests. The motor, finger and thumb checks use exposed parts. The flight carries the tie tooling as boxes in the hall. Detailed yoke changeover, tie contact and withdrawal stay with A4 to A7.

These samples leave continuous clearance, helmet handling, arbitrary wrist and shoulder combinations, booster deployment, loaded equipment, gantry operation during raising and in-game access unverified. Keep the left-arm play gate before any mirrored build. No rendered review or player acceptance is implied.
