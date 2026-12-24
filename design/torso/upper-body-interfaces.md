# Upper-body interfaces

Last updated: 2026-12-24

The settled joints between chest, core, backpack, shoulders, neck and head at the
[approved silhouette](../../models/silhouette-mannequin/README.md). This table owns the
shared numbers; the component documents own the detail behind them. Robot axes: X right,
Y forward, Z up, metres. Left mirrors right.

[Chest](chest-and-cockpit.md) · [Core and backpack](backpack-and-power.md) ·
[Shoulder](../arms/shoulder-and-upper-arm.md) · [Head](../head.md) ·
[Proportions](../proportions.md) · [Clearance script](upper_body_clearances.py)

## Core dock (settled first: the core is the pilot)

**Decision: nothing moves.** The new chest only grows forward of Y+1.12 and outward above
Z12.3. The core sits below and behind both, and the rear armour line (Y−1.20) and the hip are
unchanged. The numbers match the core and dock already built in the game.

| Interface | Owner | Datum | Size | Clearance | Changed |
| --- | --- | --- | --- | --- | --- |
| Core axis | Core | X0, Z11.95, along Y | Body Ø0.84, Y−1.03..+0.57 | — | No |
| Nose | Core | Y+0.57..+0.65 | Ø0.18, with one key at +X, 0.02 proud × 0.04 wide | Socket Y+0.58..+0.72, bore Ø0.19 | No |
| Rear flange | Core | Y−1.14..−1.03 | Ø0.94, notched at the two lower diagonals for the guides | Seats on the dock ring at Y−1.03; core ends at Y−1.16 | No |
| Dock | Chest | X±0.56, Y−1.16..+0.72, Z11.43..12.45 | Ring Y−1.03..−0.95; structure ends at Y−1.15, the two rear service faces at Y−1.16 | 0.10 to the cockpit capsule, 0.16 to the waist-bolt windows, 0.04 to the closed backpack | Service faces now counted |
| Guides | Chest, keys on core | Contact at X±0.30, Z11.65 | Two T keys: 0.04 wide at −X, 0.06 wide at +X; channels Y−1.10..+0.55 | Unequal widths and the +X nose key both stop a rolled core | Widths recorded from the game |
| Retention | Core | Radius 0.445 at top, bottom, left, right | Four captive M16, driven forward from Y−1.16 | — | No |
| Rear services | Chest | (±0.50, −1.16, 12.18) | +X interlock, −X isolation | Outside the flange | No |
| Lifting points | Core | Front (±0.30, +0.15, 12.27); rear (0, −1.16, 12.17) | Front pair takes the removable bridge | — | No |
| Way in | Chest keeps clear | X±0.65, Z11.30..12.60, Y≤−1.15 | Straight along +Y; chest opening X±0.72, Z11.40..12.55 | 0.05 over the waist band, 0.10 under the spine header | No |

The rear opening stands 0.14 m behind the chest's lower taper, but the closed backpack
(X±1.20, Z11.30..14.10) covers it, so it never shows on the finished robot.

## Shoulders, collar, hatch, backpack and pauldrons

![Front and side view with the shared dimensions](upper-body-interfaces.svg)

| Interface | Owner | Datum | Size | Clearance | What changed, and why |
| --- | --- | --- | --- | --- | --- |
| **1. Shoulder socket** | Chest | Ball centre (±2.45, 0, 14.40), opening down and out at 15° | Ball Ø0.68; cup, ring, bracket and drives keep every ball-relative size; socket and ring fill \|X\| 1.99..2.99 | — | Whole cluster moves out 0.25. Nothing inside it changes, so its earlier checks still hold |
| Shoulder root | Chest | Straight in from the chest side: \|X\| 1.53..2.10, Y−0.52..+0.30, Z14.10..14.72; tongue \|X\| 1.53..1.70, Y−0.88..−0.52, Z14.18..14.62 | Sits in a notch in the side frame (web left \|X\| 1.40..1.53). Four M24 per side, driven forward from Y−1.12 at \|X\| 1.57 and 1.66, Z14.27 and 14.53 | 0.83 to the cockpit; 0.12 inside the moving pauldron | Was a dogleg from behind, which would now cut through the pauldron's rear face |
| Crossmember | Chest | X±1.70, Y−1.10..−0.65, Z14.18..14.62 | Rear half-lap over the root at \|X\| 1.53..1.70 | 0.10 to the moving pauldron | Was X±1.85. The wider chest leaves room for a longer root, and the pauldron needs the end |
| Shoulder bay | Chest keeps clear | \|X\| over 1.70 up to Z14.85, over 1.58 above; Y−1.09..+1.10; Z over 13.25 | Only the root, bracket, drives and arm harness cross it. The rear wing is pocketed 0.04 over the crossmember end and root bolt heads | See 6 | New. The chest's 4.80 width is carried by thin wings in front of and behind the pauldron |
| **2. Hatch split** | Chest | Panel X±0.60, Z12.86..14.56, outer face Y+1.65 | Opening X±0.56, Z12.90..14.50; pectoral plates start at \|X\| 0.62 | 0.04 lap all round | Was an opening X±0.52, Z12.95..14.45. Wider so the inner door passes through; closer to the approved picture |
| Hatch hinge and sweep | Chest | Axis along X at Y+1.60, Z14.60; opens 90° up | Tip reaches Y+3.34, Z14.65; keep X±0.64, Y+1.00..+3.40, Z12.85..14.70 clear, apart from the chest's own front ties | 0.15 under a deck at Z14.80. On the Z12.60 deck, headroom is 1.81 under the inner door (to Y+2.50) and 1.95 beyond it | Was Y+1.20, Z14.55, clear to Y+2.85 |
| Pilot way in | Chest, cockpit | Capsule stays at Y−0.55..+1.00; entry tunnel Y+1.05..+1.55 inside the opening | Inner door X±0.50, Z12.97..14.42, hinge Y+1.03, Z14.44; capsule opening still 0.96 × 1.40 | 1.51 clear height; 0.09 under the open hatch | Tunnel is new. Moving the capsule forward instead would push it out through the chest's lower taper |
| Entry step | Chest, gantry | Foot at Z12.60, sill Z12.90, then capsule sill Z13.00 | Stand at Y+1.80..+3.10 to enter; work the hatch from \|X\| 0.95..1.45 | — | Was one 0.40 step, now 0.30 and 0.10 |
| Pectoral armour and hatch mounts | Chest | Frame front stays at Y+1.12 | Stand-offs carry the plates, hatch and entry tunnel out to Y+1.65; all fitted after the chest is on the hip. Only the inner door travels with the chest, locked | 0.53 deep space for intakes and hatch actuators | The deeper chest is armour only, so cockpit loading and lifting don't change |
| **3. Collar** | Chest | Outer edge X±1.05, Y−0.80..+0.90; top Z15.62, underside Z15.42 | Opening X±0.80, Y±0.70 | 0.08 round the head baseplate, 0.58 to the moving pauldron | New. Fitted with the chest armour, before the head |
| Neck | Chest, head | Head plane Z15.40, pilot tip Z15.58 | Four M24 at (±0.27, ±0.27) | Rear pair worked from the rear deck | Sizes unchanged. The deeper chest pushes the front worker back to Y+2.05, 2.56 from the rear pair |
| Head lower edge | Head | Z15.68 outside the collar opening; chin Z15.76 | Only the shells' feet drop to Z15.52, inside X±0.72, Y±0.62 | 0.06 over the collar | Was Z15.52 everywhere, which hit the collar. **The head is fixed: it has no turn to clear** |
| **4. Backpack hinge** | Chest roots, backpack | Axis Y−1.20, Z14.10; brackets X±0.90 | Struts from (±1.08, −1.27, 13.45); latches (±1.04, −2.04, 11.55); opens 90° | 0.03 behind the chest skin; 0.47 to the moving pauldron | No. The chest rear is still Y−1.20 |
| Rear vent strips | Chest | \|X\| 1.36..1.64, Z13.95 down to 12.60 | — | Beside the backpack | [Open below Z12.60](#open-question-rear-vent-strips) |
| **5. Core dock** | — | [Above](#core-dock-settled-first-the-core-is-the-pilot) | — | — | No |
| **6. Pauldron mount** | Arm | **No hinge: bolted to the arm, turning about the ball centre** | Four M20 at `C + t·u + 0.38e ± 0.11f`, t 0.60 and 0.75 | — | The user chose a rigid pauldron and rejected a hinged one (2026-10-20) |
| Pauldron shell | Arm | \|X\| 1.95..3.62, Y±0.95, Z13.30..15.50 | Half depth 0.82 at the inner rim, 0.95 at \|X\| 3.10; open inboard and below; wall 0.06 | 0.95 to the helmet | Front and rear faces can now be whole: the straight root needs no cut-outs |
| Arm travel | Arm, chest stops | Splay 15..30°, forward and back ±10°, twist ±5°, all within 15° of rest | Pauldron reaches in to \|X\| 1.63, Y±1.03, up to Z15.62 | 0.05 to the chest deck, side frame and both wings; 0.65 to the helmet | Was 15..35°, ±15°, ±15°, 20°. The full range would cut the chest's back plates away |

At rest the pauldron stands 0.37 m from the chest deck and 0.22 m from each wing.

## What a chest picture must show

- Hatch panel 1.20 × 1.70 (Z12.86..14.56), with the pectoral plates starting at |X| 0.62.
- A dark bay 0.2 to 0.4 m wide round each pauldron's inner end, between a front and a rear chest wing.
  The rear wing stays upright at Y−1.15 up to Z15.20.
- Collar as a separate ring, 0.06 m below the helmet edge.
- The gunmetal lower frame standing out to |X| 1.32 at the rear corners below Z12.0. It has to
  pass outside the rear waist bolts, so it can't follow the taper.
- Backpack joint unchanged.

## What the workshop and gantry must allow

These follow from the table; the workshop documents still show the older numbers.

- Prepared chest is **5.98 m wide** (was 5.48), 2.55 deep and 4.28 high. Loading opening at least
  6.30 m, world X9.85..16.15 (was 5.80).
- Shoulder centres in the gantry: world X10.55 and 15.45.
- Front deck edges in front of the chest (|X| up to 2.40) at Y+1.75 or further out, world Z24.25 or less: the chest is now 0.45 m deeper.
- The upper deck (robot Z15.00) must clear the pauldrons, which now stand 0.50 m above it.
- A rear standing place at (±1.60, −1.50) on that deck for the rear neck bolts: a **folding** floor over
  |X| 1.32..1.90, Y−1.80..−1.20 (world Z27.2..27.8), out only once the backpack is on and closed. It enters the
  core and backpack delivery opening (world X11.4..14.6), which has to be clear until then. The rear flank at the shoulder deck must reach world X16.5 (now 16.3).
- Fitted hands reach world X8.33 and 17.67, only **0.13 m** from the lift shafts (was 0.38). While an arm is
  still 1.13 m from its socket its hand overlaps the shaft by 0.16 m in X, and only the 0.65 m gap in depth
  separates them.
- Side docks beside the heavy module rig must move outboard: 0.01 m is left to the wider chest.
- Pauldron load 1.67 × 1.90 × 2.20 m (was 1.18 × 1.30 × 1.40).

## Open question: rear vent strips

The user chose vertical vent strips beside the backpack that continue down to the hip, broken only at
the waist (2026-10-20). The silhouette approved later is too narrow below Z12.60 to carry them straight down.

- **A. Stop at Z12.60 (recommended).** Matches the approved turnaround, whose back has no long strips.
- **B. Turn inward and follow the taper.** Keeps the run going, but it slips behind the backpack by about Z11.8, and on the
  way crosses the spine's lower limbs, the waist-bolt windows and the backpack latch roots. Those would need
  moving or gaps in the strip.

Only B changes anything else here.

## Not proven

Boxes and sampled surfaces only: no finished solids, strength, hoses in motion or walked checks.
Lifting the arms high enough for the robot to fit its own head is far outside this travel. That
is checked before the arm breakdown.
