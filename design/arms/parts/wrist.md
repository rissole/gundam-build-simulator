# Twist cage and wrist

[Solids and fit checks](wrist.py) · [Stock and tools](wrist.csv) · [Apart](wrist-apart.jpg) · [Together](wrist-together.jpg)

**91 pieces, 30 numbers including AR-461 through AR-483, 31 pages, about 16 minutes and 276 kg.** On the mast at shoulder height 4.50 m, bend the elbow 90° and keep the forearm horizontal on the cart. Start at the open frame and work towards the hand. Feed either side of the fixed divider with oil and the bronze vane turns the rotor until it meets a dowel. The two forks, long neck and socket turn with it. Because both ram tops travel with the forks, a twist alone leaves the two ram lengths unchanged.

The split socket reaches below the equator of the ball. Two keys follow curved slots, allowing side bend and flex while carrying twist into the hand. One ram pulls behind the wrist, the other outside. Each leans on a ball pin tilted 13° outward from its foot. Oil stops at the rams. An extra 38 mm of lead bows inside the neck and pays out as the hand bends.

## On the mast

| Page | Pieces | Action, support and visible result |
| --- | ---: | --- |
| 1–3 Frame flange | 2 + 1 + 12 | Push the two ferrules into the frame. Slide the plate over them on the cart pads. Torque the twelve M16 screws from the hand end |
| 4–6 Oil chamber | 2 + 3 + 3 | Bed both rings in grease. Centre the housing on cart fingers and drive two stops. Hold the divider between the feeds on a fork and sink two M6 heads flush |
| 7–9 Rotor | 1 + 1 + 1 | Press in the second large seal. Slide the rotor onto the cart mandrel and key in the vane opposite the divider |
| 10 First turn | — | With the ports vented, sweep the vane by hand to both stops. Centre the keyway |
| 11–13 Gland | 1 + 1 + 13 | Oil the bronze washer. Slide the gland over the mandrel to capture the washer. Drift in the shaft seal and tighten twelve M12 screws across the housing |
| 14–15 Fork spider | 1 + 10 | Index the spider on the cart with one fork down, one out. Secure it with ten M12 screws |
| 16–18 Neck | 1 + 8 + 1 | Lower the tube onto the cradle and slide it up against the spider. Reach eight M12 heads outside the tube. Draw the cable through, leaving the bow inside |
| 19–22 Ball | 1 + 2 + 2 + 8 | Crane the ball onto the V block and feed the cable through. Close both jaws sideways. Wind the keys to their shoulders. Slide each long M10 sideways over the flange, then drive it into the neck with an angle wrench |
| 23–25 Feet | 2 + 8 + 2 | Bring each foot in from its rim on a jaw. Recess four M10 screws per foot from the hand face. Wind both M24 ball pins into their angled seats |
| 26 Free movement | — | Rock the flange on the cart. Watch the keys keep the two feet in line with the forks |
| 27–29 Rams and wire | — + 2 + 1 | Dock both prepared rams on the cart. Pin each upper eye through both cheeks and tighten the far thread. Crimp the lead and press the green socket flush |
| 30–31 First stroke and boot | — + 1 | Cycle each ram with the rig, then centre and lock the wrist. Slide the open boot over the pins on its hoop. Seat its small lip on the flange. Trap the other when fitting the cuff |

Use the same tray of seals, feet, pins and socket halves on either arm. Either side of a pair can go first. The first teaches the angle wrench entry and the ball slot alignment. Only the jumper socket comes sealed, because its contacts are potted in the insulator.

## Mates and limits

- Plate at t 4.25, twelve M16 × 45 on radius 400 mm, 25 mm engaged. Two Ø22 brass tails engage the frame 18 mm. Keep the Ø160 centre open.
- Upper eyes need Ø40 bores, Ø80 outside, a spherical race 52 mm across in the 56 mm fork gap and a 32 mm wide outer eye. Keep the neck Ø28 to 100 mm from the pin. Allow Ø240 barrel to 646 mm and Ø92 rod below. At each lower end close a split Ø120 socket round the Ø100 stud ball with its inner lip 6 mm beyond the equator. Fit the upper pivots after both eyes align. [Ram studies](../arm_rams.py) use the same pin centres.
- Seat [the palm](palm.md) at t 5.80 against the Ø440 flange. Eight 30 mm taps surround the Ø60 passage. Plug the jumper into the flush socket.

## Clearance for the shells

**A fixed cuff hits the hand.** At flex and side both −45°, a point inside AR-621 at (e −0.0481, f −0.5996, t 5.4924) also lies in the cuff. Sampling both faces and the inside of a 580–610 mm radius ring at 5 mm intervals, every degree around it and down to 1 mm along it gives these limits with the straight thumb attached.

| At the limits | Closest to the shoulder | Minimum withdrawal seen |
| --- | --- | ---: |
| Flex ±45° | AR-621 at t 5.35255 | 147.45 mm |
| Side ±45° | AR-638 at t 5.32473 | 175.27 mm |
| Both ±45° | AR-638 at t 5.01121 | 488.79 mm |

Keep the straight cuff at t 5.30–5.50 and both tie bar holes at t 5.40. For the shell builder, telescope the cuff and affected skirt sectors towards the shoulder before enabling bend. Withdraw the tie bar first. Return the wrist to centre before extending the cuff. Carry the boot opening with the sliding sectors, allowing the rubber to fold on the low side and open around the two ram sockets. A rigid copy of the boot cuts AR-621 on each axis. Keep the hand straight while the tie bar is in.

For radius *r* and wrist tilt θ, the nearest face of the palm bounds the rise above the ball by (*r* sin θ − 0.20) / cos θ. Keep all rigid shell edges outside that swept space. At radius 610 mm a **580 mm stroke** to t 4.72–4.92 gives over 23 mm clearance at the full compound tilt of 60°. A 250 mm stroke suffices for a single axis. The two ram centres never exceed radius 440 mm. Even the full barrel leaves 20 mm inside the proposed 1.16 m bore throughout retraction.

Run `python3 design/arms/parts/wrist.py draw` for the build order, individual insertion paths, actual palm seating, twist stops, wire clearance and 121 combinations of flex and side. The 242 spans run from 1.01257 to 1.51594 m. Minimum barrel or rod clearance from the neck is 21.7 mm. Lower sockets need 66.70° travel, upper eyes 9.41° across their pins. The opposed keys prevent the extra roll a free ball would allow.

Still to check on the actual ram and shell parts are rod end assembly, hydraulic lines, sector guides, boot deformation and the clearance of curled digits. Verify pressure seals, loads and tool access before fabrication. In the playable build check reach around the cart, the flush screw heads and the two pin prompts, then cycle the ram pair before covering them. Inspect the folded boot and the cuff interlock when a rendered review is requested.
