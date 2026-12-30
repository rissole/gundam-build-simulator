# The left arm from single pieces: the split and its interfaces

**Direction frozen 2026-12-25. Whole left arm checked in design 2026-12-27.** The look is C+B ([sheets](../../visual-design/arm-sheets.md)), the plan is [the arm's direction](../direction.md), the standard is [build detail](../../game/build-detail.md).
**Numbers here win** over a machine's own page; nobody changes one alone. The arm is drawn as the robot's **left** one's mirror image, on +X, like the chest's socket; the game mirrors it.

**Arm axes, metres:** t down the arm from the shoulder ball's centre, e outwards, f forward. Elbow t 3.00, wrist t 5.60. Angles about the arm: 0 along e, 90 along f. Finished, the arm hangs 18.5° out from (2.45, 0, 14.40); delivered at 15°.

[Whole build and load transfers](whole.md) · [584 operations](whole.csv) · [2,447 pieces in 527 bins](whole-stock.csv) · [Motion and blocked combinations](whole_fit.md)

## What the open points came to

[arm_fit.py](../arm_fit.py) prints these outline results. For the cut parts use [the combined armour checks](armour.md#clearance-checks). The [whole-arm checks](whole_fit.md) govern simultaneous motion. At rest, raising directly through 114° puts the motor guide into the chest trim. Splay the straight arm to 20° first. Keep the deep fold separate from the basic raise.

| Question | Answer |
| --- | --- |
| Does the forearm clear the pauldron at 140°? | **Yes, with the front leg changed:** its face at Y+0.84, its ochre tip at +0.88, its foot 0.11 higher than the rear one. Those are C's own numbers. Room 0.07 when not rolled, 0.60 rolled in 42°. Rolled **out**, the bend stops at 125° (0.06) |
| Do 0.26 rams fit inside the guard? | **Yes.** 0.06 to a 0.05 plate with the arm straight, more as it bends |
| The fist 0.3 wider from the front | Palm 0.88 thick, plate on its back to e+0.60, fingers 0.44 thick, thumb 0.34 wide: closed, e −0.70..+0.60, **1.30** against the picture's 1.27. The outline reaches the head. The combined path needs revision |
| The plain cap under the pauldron | Built: a dished cover Ø0.60 on the arm bone, over the **roll drive** and the arm's junction box. Nothing new hangs in the open |

## The split

| File | What | Numbers | About |
| --- | --- | --- | --- |
| `motor` | Shoulder motor, three of the same | AR-101..149 | 112 each, built |
| `bone` | Arm bone, ball, three lugs, junction box, bracket and cap | AR-151..199 | 177, built |
| `ring` | Roll ring and its drive | AR-201..249 | 106, built |
| `elbow` | Lower bone, two geared axles, link plates | AR-251..299 | 100, built |
| `ram` | Elbow ram, two of the same | AR-301..329 | 48 each, built |
| `frame` | Forearm frame, pipes, docks for tray and cooler | AR-331..349 | 85, built |
| [lines](lines.md) | Elbow lines, terminals, guides, supports and wrist restraints | AR-351..379 | 79, counted separately |
| `tray` | Valve tray | AR-381..429 | 97, built |
| `cooler` | Oil cooler with its fan and the arm's oil pump | AR-431..459 | 93, built |
| `wrist` | Twist cage, ball in a split collar, boot | AR-461..509 | 91, built |
| `wram` | Wrist ram, two of the same | AR-511..539 | 52 each, built |
| `finger` | Finger, four of the same but for one length | AR-541..589 | 110 each, built |
| `thumb` | Thumb on its base | AR-591..619 | 98, built |
| `palm` | Palm frame, wiring, back plate | AR-621..669 | 112, built |
| [pauldron](pauldron.md) | Frame, round neck, panels | AR-671..719 | 176, built |
| [covers](elbow_covers.md) | Removable shells, cheeks and skirts | AR-147, AR-265..268, AR-697 | 16, built |
| [shells](shells.md) | Upper arm shells, forearm shells, guard, latches, sliding cuff | AR-721..819 | 241, built |

One bench tool also needs a model and a home on the bench: the ring's [centre plug](ring.md#what-holds-the-poles), Ø79 × 480 mm, 5.7 kg.

The turning shoulder is the chest's: [turn](../../torso/chest/parts/turn.md), `hubmotor` and [sockets](../../torso/chest/parts/sockets.md).

## Interfaces

**Chest to motors.** Upper pins t 0.64, 0.46 from the arm's line at 100, 180 and 260°, drawn at 15° out; the chest's forks, pins and bushes are [settled](../../torso/chest/parts/sockets.md#what-others-need): an eye Ø90 × 16 round a ball Ø78, 62 wide, bore Ø40; neck at most Ø28 to 0.14 from the pin. Lower pins t 1.50, 0.34 out at 145, 225 and 305°, Ø40, along the bone's skin. Pin to pin **0.82 to 1.11 nominal**, with switch settings 0.8175 and 1.1105. The [seated motor](motor.md) splits the projected angle between pins to clear both forks. The ball moves from 15° up to 15° further out, 10° forward or back, twisted 5°, never closer to the chest. Body Ø100 to 0.30 from the upper pin, Ø150 at most below. A lead with a plug from each motor to the chest's motor plug (CH-839).

**Chest to bone.** Ball radius 0.338. Neck round, radius 0.11, t 0.30..0.45; then the bone's box, corners 0.216 from the arm's line. The ball, parked lead and capped drive rise 1.13 m together past the C-bridge, with both socket ring halves on their travelling rack and the dust cap removed. Transfer the halves to the rack after socket page 26, before closing the bridge. Pull the three CH-837 pins and their clips before the arm arrives. Park each [upper eye](motor.md#delivery) at t 0.660, 20 mm below its pin. Use the [travelling rack](../../game/rig-redesign/mast_rack.md) to present both halves after the ball seats. Seat both halves together, fit all four washer and screw pairs, connect the leads, then extend each motor to t 0.640 and refit its pin and clips. The arm's cable ends in a plug for CH-849, at (2.25, 0.44, 14.46) from in front.

**Bone.** Box 0.30 × 0.30 from t 0.45 to its foot at **t 1.58** (thicker, it meets the motors): a flange 0.50 × 0.50 × 0.03 with eight M16 on radius 0.21. Bracket on its outer face: a ring about (t 1.07, f 0), radius 0.26 at e 0.15..0.20 and 0.30 beyond; the cap closes it to e 0.56. The junction box is behind the cap.

**Bone to pauldron.** Four M24 threads in the bracket's two ears, facing out in the plane e 0.30, at t 0.80 and 1.16, f ±0.36. The pauldron comes down from above, 0.30 clear of the plane, moves in and is bolted from outside, between its legs.

**Bone to ring.** The [ring](ring.md) is t 1.58..1.74, radius at most 0.58; upper half on the bone's flange. Its drive bolts to the fixed post, along t behind the cap at e 0.33, f 0. The pinion engages the ring teeth at t 1.60..1.66. Turns **60° in, 20° out**, with hard stops. Its lower half carries the lower bone on eight M16, radius 0.30, from 22.5° every 45°, tapped 28 mm up from t 1.74. A round hole Ø0.16 on the middle line, right through, takes the arm's cable, which only twists. **No oil passes the ring:** the arm makes its own, with a pump beside the cooler in the forearm; on the mast the rig feeds the same lines through the lower bone's two couplings.

**[Lower bone and elbow](elbow.md).** Block e ±0.36, f −0.40..+0.30, t 1.74..2.06; blade e ±0.11, f −0.36..+0.30, to t 2.74. Axles along e at (t 2.75, f +0.20) and (t 3.25, f +0.20); drum rims radius 0.25, ends at e ±0.66 with dark caps. Turn down both drums to radius 0.158 from |e| 0.235 to 0.475 for the passing glands. A gear on each axle, the same size, meshing half way: the first is fixed to the lower bone, the second to the forearm, so the link turns half the bend. 0..140°, 125° when rolled out.

**[Elbow rams](ram.md).** e ±0.32, Ø0.26. Upper pins (t 1.86, f −0.44) on the lower bone's block; ears on the link at (t 3.02, f −0.68). Pin to pin **1.18 to 1.90 nominal**. Use limits 1.180 and 1.904 for the measured 1.184567–1.903895 stroke. Oil by hose from the lower bone. The ports face inwards.

**[Forearm frame](frame.md).** Holds the second axle at (3.25, 0.20). Above t 3.75 it stays within |e| 0.17 or beyond 0.47, so the rams pass. Spine |e| ≤ 0.30, |f| ≤ 0.30 to a flange at **t 4.25**: twelve M16 on radius 0.40.

**[Tray](tray.md).** e ±0.45, f +0.25..+0.82, t 3.78..4.22. Slides in from the front along −f, 0.60. Four oil couplings and one electric plug on its rear face, f +0.25, find theirs in the last 0.05.

**[Cooler](cooler.md).** e 0.64..0.95, f ±0.42, t 3.72..4.68. Hangs from the frame by two brackets. Push in from outside after the rail hooks and before the door leaves. Intake window in the shell: f ±0.42, t 3.78..4.64, frame out to e 1.10.

**[Wrist](wrist.md).** Twist cage from the frame's flange, within radius 0.60, t 4.25..5.30, turns 45° each way. It carries both rams: upper pins t 4.35, 0.44 out, one at 270° (behind), one at 0° (outside), Ø0.24; lower pins on the palm at t 5.60, 0.36 out; pin to pin **1.01 to 1.52**. Neck Ø0.36 down to the collar; ball at t 5.60, 45° each way. Cuff rings on the shells t 5.30..5.50, radius 0.61; boot radius 0.43 to t 5.80. One cable and no oil goes into the hand.

**Palm.** Build the [palm](palm.md) on the mast, crown plate first. The wrist supplies the ball, stem, lower ram pins and Ø440 flange ending at t 5.80. Seat the crown plate t 5.80..5.824 with eight M16 screws from 22.5° every 45° on radius 0.18, tapped 30 mm up to t 5.77. Preserve Ø60 through the centre for the cable. Frame t 5.80..6.50, e −0.42..+0.44, f ±0.56. Finger roots along f at (t 6.60, e +0.06), f −0.42, −0.14, +0.14, +0.42; each on four M12 at t 6.50. Cut the [finger seats and curl relief](finger.md#what-the-hand-needs-to-know) at the rim. Back plate e 0.44..0.60, f ±0.62, t 5.80..6.44, ochre bar to t 6.62.

**Thumb.** Base at t 6.00, e −0.04, f +0.48. The [thumb seat](thumb.md#palm-and-mast) supersedes the palm box at t 5.80..6.44. Keep f +0.48 with a bevel from (e −0.235, f +0.48) to (−0.42, +0.265). Keep the finger rim at +0.56. Cut the pocket to f +0.285 at e −0.100..+0.161, t 5.883..6.100 and the Ø34 lead bore at e −0.040, t 6.000. Tap four M12 holes 30 mm deep at e −0.205, +0.175 and t 5.895, 6.105. Leave the back open until the plug is seated. The thumb stays within f +0.895, 25 mm before the tie bar's front holder.

**Fingers.** 0.27 wide, 0.44 thick, segments 0.52, 0.40, 0.28; the two outer fingers' first segment 0.94 as long. 90° at each joint; the fist is 66, 84, 84. Each has one plug into the palm. Plates on the first two segments, as painted.

**Grip.** Closed, the fist holds a bar Ø0.16 along f at (t 6.86, e −0.24). The mast's tie bar is that bar.

**[Pauldron](pauldron.md).** Rigid on the bone. In the 18.5° rest pose the hoops run from |X| 1.95 to 2.62 with radii 0.883 and 1.020. The lower 150° stays open. Keep both nose plates off until the four foot screws are tight and the slings have released.

**[Shells](shells.md).** Upper shields t 1.78..2.43, open behind both rams. The front of the inner forearm leaf starts at f +0.688, t 3.755 and slopes to f +0.925 by t 4.035. Keep this bevel for the last 10° of bend. Rear hinge axes at e ±0.642, f −0.898. Four latches on the opposite bevel. See [the interleaved build](armour.md) before ordering the tray, hand or cart moves.

## Forearm connections

Use the seats in [frame.py](frame.py) and the assembled [services](services.md). [Combined checks](services_fit.py) exercise the actual tray, cooler and both wrist rams. The earlier [frame study](frame_fit.py) uses gauges. The two ends of the forearm are the lower eye at 3.25 and the Ø870 wrist flange at 4.25. Keep the following locations on both arms, reflecting the complete installation for the other side.

| Joint | What the next machine supplies |
| --- | --- |
| Tray pilots | Four Ø31 bores 55 mm deep at e ±0.202, t 3.916 and 4.122, from f 0.25. Feed over the Ø30 posts before the oil seals touch. Leave a route for an M12 into each tapped pilot end at f 0.30, thread depth 39 mm. Step the floor up to t 4.205 from f 0.25 to 0.45 to clear the wrist seat. |
| Tray oil | Four Ø22 spigots with Ø14 bores. Engage 46 mm into the f 0.25 face. At t 3.965 use e −0.138564 and +0.125. At t 4.050 use −0.080 and +0.065. Negative e serves the wrist. Positive e carries pump pressure at the higher pair and return at the lower. |
| Tray plug | At (0, 0.250, −4.143) in (e, f, −t), extend the five pins and key 7 mm along −f. Use `kit.contacts` with its first pin towards the shoulder. |
| Cooler | At e 0.640, two Ø22 spigots with Ø14 bores enter 25 mm along −e. Both at f 0.165, t 3.965 and 4.050. Fit four M12 from outside into the pads at f −0.151 and +0.025, t 3.835 and 4.144. Thread depth 26 mm. |
| Wrist | Two Ø22 tails into Ø22.4 sockets at radius 0.16, 210 and 240°, engagement 18 mm. Twelve H-16045 at radius 0.40 from 0° every 30°, engagement 25 mm. Keep the Ø160 passage clear. The [two wrist rams](wram.md) cover 1.01–1.52, with split ball sockets at each lower end. |

**Tray to wrist.** Use the middle spool for the vane. The other two spools feed four Ø16 lines. At f 0.540 use t 3.870 for the rear ram and 4.130 for the outer. Connect e −0.028 to the pivot head side and +0.028 to the far side. Fit short swivels in the ram heads and long ones in the tray. Preserve the [rolling hose space](services.md#access-and-movement) around the flange, including the four planes between t 4.314 and 4.389. Fit [AR-373..376](lines.md#wrist-restraints) around the two fixed wrist plates before the cart test.

**Across the elbow.** Run pressure from the heel at e +0.125 and return at +0.065, both at t 3.875 on f −0.30, to the two AR-264 valves on the lower bone at e +0.05 and −0.05 respectively, t 1.83 on f −0.476. Both ends take M24 tails 24 mm deep. Feed a Ø40 cable from e 0, f −0.36, t 2.30 to the rear of AR-331 at e 0, f −0.30, t 3.705. Pass the lines through AR-263 near f −0.515 in link coordinates. Fit the [dry branches and rolling returns](lines.md) before the first powered bend. AR-360-F holds the hoses between both withdrawal stems. Keep the tracks clear from e −0.608 to +0.608 and the four rear drivers clear at 90°. After allowing for the tails and both cable bores the cuts are 4.517, 4.559 and 4.572 m for return, pressure and cable. Verify the bend ratings and swaged seals on real stock.

**Cuff.** AR-746 carries the Ø40 transport pins at t 5.40. AR-747 connects the upper lip of AR-480 to the sliding race. Fit both flexible parts before fitting the palm. Release the tie bar, holders and pins before withdrawing the cuff and skirt 580 mm towards the elbow. Keep a clear bore of 1.16 m from t 4.72 to 4.92 when retracted. Confirm all four keys before enabling full wrist motion. Centre and lock the wrist before extending. See [the boot length and hand checks](armour.md#clearance-checks).

## For the mast (packet A4)

Read the [mast design](../../game/rig-redesign/mast.md) with the [whole route](whole.md#on-the-mast). The two drum supports and two forearm cart trips replace the earlier first-bend arrangement.

- **Ball and neck:** the head cups the ball from above, two half jaws close under it at t 0.15..0.20 and squeeze the round neck in rubber at t 0.32..0.42.
- **The crane's hold:** two lugs on the bone, front and rear, e +0.08..+0.20, out to f ±0.33, t 0.78..0.86, undersides flat. The C-yoke's toes enter at t 0.87..0.93 from f ±0.62 to ±0.24 and lift 10 mm onto the seats.
- **Heights of the ball's centre:** 0.99 lying, 3.00 for motors, ring, drive and cap, 4.50 from the lower bone to the forearm shells, 7.80 at the top. Bent 90°, the forearm needs 3.6 m in front of the bone.
- **Cart:** carries the forearm by the flat of its spine, t 3.90..4.20, and before that the bone, on its rear face at t 0.55..0.70 (0.12 × 0.15 stays flat) and its foot flange. Provide geared trunnions with quarter-turn locks for the plate screws. The flange's rear edge is a solid bar that rolls on the cart; no screw head stands past it.
- **Ring support under study.** Return the cart with a split pad at ball height 3.00. Support post and thrust rings until the collar is tight. Remove the cart before using the bar. Prove clear space for the collar and wrench.
- **Walking the ring in:** two sockets for a bar Ø0.06, 0.20 deep with 0.18 engaged, in the ring's turning half at 70 and 250° when the ring is in its middle. The ring arrives at its 20° outward stop, is walked to the 60° inward one and back to the middle, where a spring pin clicks. The roll drive goes in after that.
- **Forearm entry.** At ball height 4.50 and bend 90°, carry the lower eye with its two gears. Roll the last 0.60 m to the upper blade, then raise and advance 42.43 mm each along the 45° link. Keep both tables loaded through the axle nuts. Fold the handle, load both shoes at 90° before the hand trial and withdraw the cart after the caps. Lower on the mast screw, pin both shoes straight and keep them loaded through the ram pins and all three rolling lines. See [frame.md](frame.md#first-movement).
- **Axles** have a clear bore of at least Ø0.06 for the press's screw.
- **Tray:** the elbow is bent, so it comes down from above. A level grab bar on its outer and its inner side, f 0.25..0.35.
- **Thumb transfer under study.** At ball height 4.50 with elbow at 90° and wrist straight, bring the thumb on a stripped arm cart and lower its flange from 2.026 to 1.676 m. A side lift reaching in from e below −0.8 leaves the open back accessible at e +1.05. Use two diagonal mandrels from above. Check stability, clearance, tools and withdrawal on actual cart and palm geometry before adopting the lift.
- **Tie bar:** Ø0.16 along f at (t 6.86, e −0.24). Its two holders, at f +0.95 and −0.80, are pinned through the forearm's cuff rings at t 5.40, two holes Ø0.04 in line along f with something solid behind them. So **the forearm shells go on before the fist closes.**
- **Upper arm shells** go on right after the elbow's first movement, before the tray. Close the upper shields without reaching under them on live oil. Fit AR-725..727 and eight M12 screws next. The tray and cooler block the hooks if installed first.
- **Oil.** At t 2.0 the mast mates with two AR-253 breakaways. At t 1.83 two normally closed AR-264 seats shut off both forearm lines at the bone, upstream of every open dock. Fit these valves, their electrical contacts, both frame hoses, all ram hoses and the mast couplings before the first powered bend. Preserve a straight withdrawal lane behind both breakaways for the mast coupling head.
- **Wrist test on the mast.** After both cooler feet are tight, bring the outer ram down 800 mm at an 83 mm offset to clear the cooler. Keep the elbow supported, AR-264 shut and the cooler unplugged. Engage the removable shaft lock and both AR-434 test connections. Test the wrist on cart oil. Vent and unplug the yoke, remove the lock and connect the cooler lead. Keep the pump off through descent. See [services](services.md).
- **Changeover.** Keep both AR-264 coils off through mast operation. Stop under support, vent both sides, then withdraw the coupling head remotely. Verify both dry-break seats shut. Only open the arm valves once all branches are sealed and filled. Start the arm pump after both open confirmations. See [the supported handover](frame.md#oil-changeover). No hand reaches behind the upper shells.
- **Bend on the mast:** 0 to 100°; the rest needs the robot's shoulder.
- **Forearm shells.** Pin both drum shoes at 90° after the powered trial and return the folded cart. Keep the heel under load through shell page 12, then return its load to the shoes and withdraw before the palm. Keep the shoes pinned through the tie. The doors open to 16° on the mast. Once shut, run the four latches towards the wrist along the slanted front outer corner. They sit 0.30 apart.
- **Lower bone.** At ball height 4.50, fit its top plate first at t 1.74..1.76. Use eight Ø17.6 bores and H-16045 screws from below into the ring, 25 mm engaged. Preserve the Ø160 passage. Support the plate until the heads seat at h 2.74. Fit the blade afterwards. Four sockets would foul its sides by 13 mm if it arrived first.

## The files

Run `python3 -B design/arms/parts/whole.py` to check the page and stock ledgers. Run `python3 -B design/arms/parts/whole_fit.py` separately for movement.

[kit.py](kit.py) is the booster's kit with AR- numbers. In the files the arm hangs straight down with its elbow straight: **x = e, y = f, z = −t**. `python3 design/arms/parts/NAME.py draw` checks one machine, writes its list and draws it.

## Rules

The [chest's](../../torso/chest/parts/README.md#rules-for-everyone), with its kit and shared hardware numbers. Socket-head M12 × 30, 40 and 50 are C-12030, C-12040, C-12050.
