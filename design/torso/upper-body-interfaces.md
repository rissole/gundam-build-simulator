# Upper-body interfaces

Last updated: 2026-12-25

The settled joints between chest, core, backpack, shoulders, neck and head at the
[approved silhouette](../../models/silhouette-mannequin/README.md), with the chest 3.80 m deep as in the
[approved turnaround](../visual-design/turnaround/turnaround-v3.jpg) (user, 2026-12-25). This table owns the
shared numbers; the component documents own the detail behind them. Robot axes: X right,
Y forward, Z up, metres. Left mirrors right.

[Chest](chest-and-cockpit.md) · [Core and backpack](backpack-and-power.md) ·
[Shoulder](../arms/shoulder-and-upper-arm.md) · [Head](../head.md) ·
[Proportions](../proportions.md) · [Clearance script](upper_body_clearances.py)

## Where the depth goes

Measured on the picture's side view (53.4 px per metre, shoulder centre at Y0). From Z12.60 up, the outline below stays
within 0.10 m of it. The belly is up to 0.25 m slimmer than the picture on purpose: it has to come in to the finished hip's 1.60 m deep waist band.

| Height | Rear Y | Front Y | |
| --- | --- | --- | --- |
| Z15.35 (deck edge) | −1.00 | +1.10 | The top slopes down to the front and back, so it is no deeper than before |
| Z14.80 | −1.36 | +1.88 | |
| **Z14.00..14.50** | **−1.50** | **+2.30** | Deepest. Was −1.20 and +1.65 |
| Z13.10 | −1.50 | +2.18 | |
| Z12.60 | −1.50 | +2.10 | Lower edge of the chest plates |
| Z12.20 | −1.15 | +1.40 | Belly plates begin. Front was +1.13 |
| Z11.40 | −1.00 | +1.10 | Front was +0.95 |

So **0.65 m goes in front and 0.30 m behind**, above Z12.60. The belly plates come out 0.15 to 0.27 to meet it. What fills it:

- **Front, Y+1.12..+2.30:** a gunmetal box behind each pectoral plate. It carries the plate and holds a real intake duct,
  0.9 m deep. Between the boxes is the pilot's way in. The plates' front leans out toward the middle: about Y+1.85 at |X| 2.40, Y+2.22 beside the hatch. The hatch stands proudest, at Y+2.30.
- **Rear, Y−1.50..−1.10:** a **backpack frame**, two upright rails tied to the crossmember and the spine header. The
  bigger backpack hangs from these, not from the armour. Plates 0.10 thick close over them. Their outer corners bevel forward 0.25.
- **Rear, below Z12.60:** open. This is the power core's door room.

The structural frame (Y−1.10..+1.12), cockpit, core dock, shoulders, neck and waist joint don't move.

## Core dock (settled first: the core is the pilot)

**Decision: the dock doesn't move, and the core gains 0.30 m behind it.** The backpack now starts at Y−1.50,
so the core's pressure door may reach Y−1.46 (|X| up to 0.65, Z11.30..12.60). It was 0.04 m from the closed backpack before.

| Interface | Owner | Datum | Size | Clearance | Changed |
| --- | --- | --- | --- | --- | --- |
| Core axis | Core | X0, Z11.95, along Y | Body Ø0.84, Y−1.03..+0.57 | — | No |
| Nose | Core | Y+0.57..+0.65 | Ø0.18, with one key at +X, 0.02 proud × 0.04 wide | Socket Y+0.58..+0.72, bore Ø0.19 | No |
| Rear flange | Core | Y−1.14..−1.03 | Ø0.94, notched at all four diagonals: guides use the lower two, the crane's yoke the upper two | Seats on the dock ring at Y−1.03; core ends at the door lever's nut, Y−1.28 | Rear end, notches |
| Dock | Chest | X±0.56, Y−1.16..+0.72, Z11.43..12.45 | Ring Y−1.03..−0.95; structure ends at Y−1.15, the two rear service faces at Y−1.16 | 0.10 to the cockpit capsule, 0.16 to the waist-bolt windows, 0.34 to the closed backpack | Only the last clearance |
| Guides | Chest, keys on core | Contact at X±0.30, Z11.65 | Two T keys: 0.04 wide at −X, 0.06 wide at +X; channels Y−1.10..+0.55 | Unequal widths and the +X nose key both stop a rolled core | Widths recorded from the game |
| Retention | Core | Radius 0.445 at top, bottom, left, right | Four captive M16, driven forward from Y−1.16 | — | No |
| Rear services | Chest | (±0.50, −1.16, 12.18) | +X interlock, −X isolation | Outside the flange | No |
| Lifting points | Core, crane | Front pads 46.8° above level on each side, Y+0.05..+0.25, faces at radius 0.455; line at (0, +0.15, 12.53). Rear: no pad; the crane's yoke hooks the flange's upper notches, line at (0, −1.245, 12.50) | Both ends slide on forward 0.14 m, and the yoke leaves 0.14 m back, then up at Y≤−1.18. Yoke within \|X\| 0.47, up to Z12.59 | 0.06 behind the chest frame, 0.30 inside the backpack rails | Yes |
| Door room | Core | Shut: X±0.47, Y−1.28..−1.14, Z11.48..12.42. Open, with the backpack off: X−0.71..+0.40, back to Y−1.95 | Keep X±0.65, Y−1.46..−1.16, Z11.30..12.60 free with the backpack shut | Shut: 0.22 to the closed backpack. Open: 0.01 inside the chest opening's left edge (X−0.72), so nothing may line it | Yes |
| Way in | Chest keeps clear | X±0.65, Z11.30..12.60, Y≤−1.15 | Straight along +Y; chest opening X±0.72, Z11.40..12.55 | 0.05 over the waist band, 0.10 under the spine header, 0.15 to the backpack frame. Rear plates go on after the core; its lifting line rises between the frame rails (1.52 apart) | Frame is new |

The chest's rear plates overhang the core by 0.34 m. The backpack must cover this opening from the back, and
close the 0.30 m gap at its sides with its own cheeks (|X| 0.76..1.20).

## Shoulders, collar, hatch, backpack and pauldrons

![Front and side view with the shared dimensions](upper-body-interfaces.svg)

| Interface | Owner | Datum | Size | Clearance | What changed, and why |
| --- | --- | --- | --- | --- | --- |
| **1. Shoulder socket** | Chest | Ball centre (±2.45, 0, 14.40), opening down and out at 15° | Ball Ø0.68; cup, ring, bracket and drives keep every ball-relative size; socket and ring fill \|X\| 1.99..2.99 | — | Whole cluster moves out 0.25. Nothing inside it changes, so its earlier checks still hold |
| Shoulder root | Chest | Straight in from the chest side: \|X\| 1.53..2.10, Y−0.52..+0.30, Z14.10..14.72; tongue \|X\| 1.53..1.70, Y−0.88..−0.52, Z14.18..14.62 | Sits in a notch in the side frame (web left \|X\| 1.40..1.53). Four M24 per side, driven forward from Y−1.12 at \|X\| 1.57 and 1.66, Z14.27 and 14.53 | 0.83 to the cockpit; 0.12 inside the moving pauldron | Was a dogleg from behind, which would now cut through the pauldron's rear face |
| Crossmember | Chest | X±1.70, Y−1.10..−0.65, Z14.18..14.62 | Rear half-lap over the root at \|X\| 1.53..1.70 | 0.10 to the moving pauldron | Was X±1.85. The wider chest leaves room for a longer root, and the pauldron needs the end |
| Shoulder bay | Chest keeps clear | \|X\| over 1.70 up to Z14.85, over 1.58 above; Y−1.09..+1.10; Z over 13.25 | Only the root, bracket, drives and arm harness cross it. The rear wing is pocketed 0.04 over the crossmember end and root bolt heads | See 6 | Bay unchanged. The wings in front of and behind the pauldron grow outward: front to Y+2.30, rear to Y−1.50 |
| **2. Hatch split** | Chest | Panel X±0.60, Z12.86..14.54, 0.12 thick; outer face Y+2.24 at the top, **+2.30 at Z14.20**, +2.14 at the foot | Opening X±0.56, Z12.90..14.50; pectoral plates start at \|X\| 0.62 | 0.04 lap all round | Same opening, moved out with the chest front, and leaning 4° like the plates |
| Hatch hinge and sweep | Chest | Axis along X at Y+2.12, Z14.60; opens 94° up, which is level | Tip reaches Y+3.86, top Z14.81; keep X±0.64, Y+1.00..+3.95, Z12.85..14.85 clear, apart from the chest's own front ties | 3.9 under the gantry's upper level | Was Y+1.60, tip Y+3.34 |
| Pilot way in | Chest, cockpit | Capsule stays at Y−0.55..+1.00; entry tunnel Y+1.05..+2.00 inside the opening, floor Z12.90 | Inner door X±0.50, Z12.97..14.42, hinge Y+1.03, Z14.44; capsule opening still 0.96 × 1.40 | 1.51 clear height; 0.16 under the open hatch | Tunnel is 0.95 long, was 0.50: a floor to step onto before the seat. The inner door still swings out through it |
| Entry step | Chest, gantry | Tunnel floor Z12.90, then capsule sill Z13.00 | Arrive at Y+4.2 or further, or beside the open hatch at \|X\| 0.95 or more. Work the hatch from \|X\| 0.95..1.45 | — | The open hatch is a roof over the way in, so a rope can't drop straight to it. The deck this row once used was never built |
| Pectoral boxes and hatch mounts | Chest | Frame front stays at Y+1.12 | Two boxes inside the outline above, no further than \|X\| 0.62..2.40, Y+1.12..+2.22, Z12.55..14.90 (limits, not a block to fill), hooked over the front rail (hooks to Z15.18) and bolted to the frame front; plates, hatch and tunnel mount on them. One piece with the tunnel, [fitted before the chest flies](chest/direction.md) | Duct space 0.9 deep | Were stand-offs, 0.53. Too long now for brackets. Cockpit loading and lifting don't change |
| **3. Collar** | Chest | Outer edge X±1.05, Y−0.80..+0.90; top Z15.62, underside Z15.42 | Opening X±0.80, Y±0.70 | 0.08 round the head baseplate, 0.58 to the moving pauldron | New. Fitted with the chest armour, before the head |
| Neck | Chest, head | Head plane Z15.40, pilot tip Z15.58 | Four M24 at (±0.27, ±0.27) | 0.30 spare reach to the rear pair | Sizes unchanged. Both pairs are in reach from today's front ropes: 1.69 and 2.05 of 2.35 |
| Head lower edge | Head | Z15.68 outside the collar opening; chin Z15.76 | Only the shells' feet drop to Z15.52, inside X±0.72, Y±0.62 | 0.06 over the collar | Was Z15.52 everywhere, which hit the collar. **The head is fixed: it has no turn to clear** |
| **4. Backpack frame** | Chest | Two rails \|X\| 0.76..1.00, Y−1.36..−1.10, Z12.70..14.65 | Four flat pads, faces at Y−1.46: Z12.72..12.98 and Z14.15..14.60. Each has a 60 mm lip to hook on (a slot behind its top edge, Y−1.42..−1.36) and two M24 threads, \|X\| 0.82 and 0.94, Z12.80 and 14.35. Nothing ties the rails together behind Y−1.12 below \|X\| 0.70 | 0.04 to the back plates, 0.25 to the waist-bolt windows | New. The backpack hooks onto the pads, then bolts to them. Its brackets no longer travel on the chest |
| Backpack power | Chest | Two sockets at (±0.35, −1.12, 12.82), facing back | Ø0.12, in the bar over the core's door | 0.16 over the core's way in | New: they feed the backpack. In reach from the core's side |
| Backpack front plane | Backpack | Y−1.50 | [Backpack room](#backpack-room) | 0.33 to the moving pauldrons | Was Y−1.20. The hinge line of today's small backpack moves with it: Y−1.50, Z14.10 |
| Back plates | Chest | Two plain plates, \|X\| 1.04..2.40, Z12.60..15.14, 0.10 thick, rear face on the outline above | One each side of the backpack (user, 2026-12-25) | 0.04 to the pads and to the chest's top | The middle stays open for the core; its cover comes with the backpack |
| Front rail and ties | Chest | Rail \|X\| to 1.58, Y+0.96..+1.12, Z14.96..15.12. Ties Y+1.05..+1.12, ending at (±1.15, 12.60) and (±0.64, 15.04) | Flush with the frame front | 0.11 over the cockpit's way in, 0.12 from ties to hatch opening | Settled in the [chest build](chest/direction.md#settled-here) |
| **5. Core dock** | — | [Above](#core-dock-settled-first-the-core-is-the-pilot) | — | — | No |
| **6. Pauldron mount** | Arm | **No hinge: bolted to the arm, turning about the ball centre** | Four M20 at `C + t·u + 0.38e ± 0.11f`, t 0.60 and 0.75 | — | The user chose a rigid pauldron and rejected a hinged one (2026-10-20) |
| Pauldron shell | Arm | \|X\| 1.95..3.62, Y±0.95, Z13.30..15.50 | Half depth 0.82 at the inner rim, 0.95 at \|X\| 3.10; open inboard and below; wall 0.06 | 0.95 to the helmet | Front and rear faces can now be whole: the straight root needs no cut-outs |
| Arm travel | Arm, chest stops | Splay 15..30°, forward and back ±10°, twist ±5°, all within 15° of rest | Pauldron reaches in to \|X\| 1.63, Y±1.03, up to Z15.62 | 0.05 to the chest deck, side frame and both wings; 0.65 to the helmet | Was 15..35°, ±15°, ±15°, 20°. The full range would cut the chest's back plates away |

At rest the pauldron stands 0.37 m from the chest deck and 0.22 m from each wing.

## What a chest picture must show

- Side view as the turnaround: Y−1.50..+2.30, deepest at Z14.0..14.5, tucking in fast below Z12.60.
- Hatch panel 1.20 × 1.68 (Z12.86..14.54), with the pectoral plates starting at |X| 0.62.
- A dark bay 0.2 to 0.4 m wide round each pauldron's inner end, between a front and a rear chest wing.
  The front wing is about 0.8 m thick. The rear wing is a plate 0.10 m thick, its face 0.4 m behind the frame. Both slope down from about Z15.20.
- Collar as a separate ring, 0.06 m below the helmet edge.
- The gunmetal lower frame standing out to |X| 1.32 at the rear corners below Z12.0. It has to
  pass outside the rear waist bolts, so it can't follow the taper.
- Three belly plates, all on the chest, ending on the upper waist band at Z10.90.
- Plain back plates each side of the backpack.

## Backpack room

For [BP1](../game/handoff/swarm/BP1.md). Green in the drawing. Anything inside these boxes clears the robot at full travel and the gantry
as built. Both sides alike.

| Part of the room | \|X\| | Y | Z | What stops it |
| --- | --- | --- | --- | --- |
| Shoulder band | 0..3.60 | −3.50..−1.50 | 12.70..15.20 | Front: chest plates; the pauldrons swing back to Y−1.18. Side: the robot's 7.24 m width |
| Towers | 0.95..3.60 | −3.50..−1.50 | 15.20..18.00 | Inside: the player hangs behind the head to bolt it. Top: the crest tips |
| Body | 0..2.25 | −3.50..−1.50 | 11.30..12.70 | Side: a choice, to leave room for bent elbows and hands. Straight arms stay 0.34 clear of the whole room |
| Bells | 0..2.25 | −3.50..−1.85 | 10.40..11.30 | Front and below: the hip armour when the waist leans 10° and turns 25° together (0.19 left); the gantry's hip arms, 0.50 below |
| Forward lip | 1.30..1.80 | −1.50..−0.60 | 15.75..17.00 | Head, pauldron tops. Fitted after both |

- **Size:** the whole room is 7.2 m wide, 7.6 m high and 2.0 m deep. Today's backpack is 2.4 × 2.8 × 1.0.
- **Rear limit:** 2.0 m behind the chest. Any deeper and no rope fits between it and the rear walkway.
- **Best height:** stop solid masses at Z17.40, the helmet roof, so the crest stays the tallest thing. Fins may reach 18.00.
- **Behind the head** (|X| under 0.95, above Z15.20): only a piece that goes on after the head.
- **Core door:** the part in front of it (|X| 0.75, Z11.25..12.65) swings or lifts away on its own.
  Anything above its hinge line can't swing with it: it would turn into the head.
- **Vents:** between Z12.50 and 14.05, over |X| 1.30..1.70, stand 0.30 m off the chest or leave them bare.
- **Holding on:** four pads on the backpack frame (row 4). Wide pieces hang from the middle, not from the armour.
- **One crane load:** up to 3.1 m tall, or it can't pass over the neck. Taller pieces come in two, or travel beside the chest.

## What the workshop and gantry must allow

World = (13 + X, 1.4 + Z, 26 − Y). Until now this list assumed decks at 11.2, 14.0 and 16.4 m. The gantry as built has only
8.4 and 20.6 m, and the upper body is worked from [ropes](../game/gantry-v2/overhead-access.md).

| Item | Before | After | Needed for |
| --- | --- | --- | --- |
| Front ropes, Z24.75 | Hang 0.40 inside the finished chest front | 1.05 inside. Keep all eight: hip, leg and neck work use them. **Add a second line at Z23.05**, outside the closed leaves, at X11.9 and 14.1 | Front waist bolts, belly plates, the pilot |
| Rear ropes, Z28.30 | 0.10 behind the backpack | 1.20 inside the backpack room. Keep today's stop. The tall boosters (BP2) need **two more places**: one rope in the middle at X13, Z29.45, feet at world Y14.3, and one behind the bells at Z30.0 or further. Pull ropes back to the walkway edge, Z30.30, while a load comes down | Today's stop: waist bolts, core. New places: backpack |
| Upper leaves and 8.4 m level | — | Not moved. The open hatch is 3.9 m below the leaves | Hip and leg builds stay as they are |
| Front armour delivery | No route | The crane needs the upper leaves (Z23.4..24.6) **open**, the front ropes need them **closed**. [Settled](chest/direction.md#onto-the-robot): all of it is fitted before the chest flies, so none is delivered here. From the new rope line a plate hides its own box's bolts | Pectorals, hatch, belly plates |
| Prepared chest | 5.98 × 2.55 × 4.28 | 5.98 × **2.66** × 4.28: 0.11 more at the back. Same pads, seat and lifting points | Chest stand to Z28.96; heavy module rig to Z14.46; gantry to Z27.46 |
| Prepared chest in the [new build](chest/direction.md) | — | 5.98 × 3.80 × 4.32, armour on; lifted at the same four places, at Z15.43 instead of 14.85 | Lift, crane, gantry: route checked, 0.87 clear |
| Chest route | — | Same path and width; sweep it again 0.11 deeper | |
| Core route | — | No change. Only the middle back cover waits for the core | |
| Backpack route | Ends at Z27.20 | Ends at **Z27.50**; loads up to 6 m wide and 3.1 m tall. **Move the ride platform, now 3.05 m behind the load:** with loads over about 1.9 m tall the rider meets the rear walkway's floor (world Y20.4). Free place: beside the load on the robot's left, X7.4..9.8, Z26..30.3 | Every backpack piece |
| Heavy module rig, backpack | One 2.4 m box | Hold each large piece of the chosen backpack | After BP1 |
| Ride platforms for the head baseplate, top and crown | Hang 3.3 to 3.8 m behind the head | That is between the towers, with about 0.20 m each side: move them in front | Head |
| Storage | Flat plates; 7.0 m² for the backpack | The chest front (two pectoral boxes, about 1.8 × 1.1 × 2.4 m each; one piece in the new build), the backpack frame, and a much larger backpack, all there from the start | Chest and backpack builds |
| Pauldrons | 1.18 × 1.30 × 1.40 | 1.67 × 1.90 × 2.20; no change from the deep chest | |

These say what each change must do. Its controls belong to the section's rig packet: a new direction or mechanism gets a new input, and
neighbouring steps differ. Start from the [control table](../game/rig-redesign/controls.md) and [rig kit](../../models/rig-kit/NOTES.md); a new control is fine where none fits.

## What the core must change

For P3, which owns [the core](core/direction.md). The core's axis, length, flange, dock, guides and four bolts stay.

- The door and its lever may stand up to 0.30 m behind the present core end: Y−1.46 (was 0.02 past the ring).
- Nothing in the door room rises above Z12.60 while the core slides in: the spine header is at Z12.70.
- The rear lifting pad may move back with the door, on X0. Its line must rise between the backpack frame's rails.
- Its docked drawing shows the chest's back at Y−1.20. It is now Y−1.50 above Z12.60.

## Not proven

Boxes and sampled surfaces only: no finished solids, strength, hoses in motion or walked checks.
The ropes, routes and booms are read from the game's layout, not run in it. Arm and pauldron deliveries past a wide backpack,
bent elbows, and the core's lifting bar against the backpack frame aren't swept. The picture hides the chest's rear below Z13.9, so its straight drop there is a choice.
Lifting the arms high enough for the robot to fit its own head is far outside this travel. That
is checked before the arm breakdown.
